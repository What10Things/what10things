"""Find and prepare independently credited archive shots for the popup renderer."""
import argparse
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request

CMA = "https://openaccess-api.clevelandart.org/api/artworks/"
COMMONS = "https://commons.wikimedia.org/w/api.php?"
CC0 = "https://creativecommons.org/publicdomain/zero/1.0/"
HOSTS = {"openaccess-api.clevelandart.org", "commons.wikimedia.org", "upload.wikimedia.org",
         "openaccess-cdn.clevelandart.org", "images.clevelandart.org", "www.clevelandart.org"}
CC_BY = "https://creativecommons.org/licenses/by/4.0/"
FPS = 12
MAX_BYTES = 48 * 1024 * 1024


class PlainText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def plain(value):
    parser = PlainText()
    parser.feed(str(value or ""))
    return " ".join(" ".join(parser.parts).split())


def trusted(url):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname not in HOSTS or parsed.username or parsed.port not in (None, 443):
        raise ValueError("Unrecognised archive endpoint")
    return url


class ArchiveRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req, fp, code, msg, headers, trusted(newurl))


def fetch(url, limit):
    request = Request(trusted(url), headers={"User-Agent": "What10ThingsArchive/1.0 (https://what10things.co.uk/contact.php)"})
    with build_opener(ArchiveRedirect()).open(request, timeout=35) as response:
        data = response.read(limit + 1)
        if len(data) > limit:
            raise ValueError("Archive response exceeds size limit")
        return data


def catalog(url):
    return json.loads(fetch(url, 2 * 1024 * 1024))


def commons(**params):
    params.update(action="query", format="json", formatversion=2)
    data = catalog(COMMONS + urlencode(params))
    if "error" in data:
        raise ValueError(data["error"].get("info", "Commons query failed"))
    return data["query"]


def cma_record(row):
    if row.get("share_license_status") != "CC0" or not (row.get("images") or {}).get("web", {}).get("url"):
        raise ValueError("Museum has not released this image under CC0")
    number = row["accession_number"]
    creator = ", ".join(plain(c.get("name") or c.get("description")) for c in row.get("creators", []) if c.get("name") or c.get("description"))
    image = trusted(row["images"]["web"]["url"])
    rendition = "https://www.clevelandart.org/_next/image?" + urlencode(dict(url=image, w=1080, q=75))
    details = (row.get("image_assets") or {}).get("primary_image") or {}
    return dict(provider="cleveland", id=number, title=plain(row["title"]), creator=creator or "Artist unrecorded",
                date=plain(row.get("creation_date")), collection="Cleveland Museum of Art",
                source_url="https://www.clevelandart.org/art/" + quote(number, safe=""),
                license_url=CC0, kind="still", original_url=rendition,
                description=plain(details.get("alt_text") or row.get("description") or row["title"]),
                credit_line=plain(row.get("creditline")))


def commons_record(row):
    info = row["imageinfo"][0]
    values = {k: plain(v.get("value")) for k, v in info["extmetadata"].items()}
    url = values.get("LicenseUrl", "").replace("http://", "https://")
    license_url = re.sub(r"/deed(?:\.[a-zA-Z_-]+)?/?$", "/", url).rstrip("/") + "/"
    match = {"CC0": CC0, "CC BY 4.0": CC_BY}.get(values.get("LicenseShortName", "").upper())
    if (license_url != match or values.get("Restrictions") or values.get("NonFree") or
            values.get("Permission") or values.get("PermissionOTRS") or values.get("LicenseReview") == "failed"):
        raise ValueError("No supported unqualified item-specific licence")
    if match == CC0 and values.get("AttributionRequired", "").lower() == "true":
        raise ValueError("Conflicting copyright metadata")
    if match == CC_BY and values.get("Credit", "").lower() != "own work":
        raise ValueError("CC BY imports require a clearly identified original creator's own work")
    mime = info["mime"]
    if mime not in {"image/jpeg", "image/png", "image/webp", "video/webm", "video/ogg", "video/mp4", "application/ogg"}:
        raise ValueError("Unsupported archive image or film format")
    if not values.get("Artist") or not values.get("ImageDescription"):
        raise ValueError("Missing creator or subject description")
    return dict(provider="commons", id=row["title"], title=row["title"].removeprefix("File:"),
                creator=values["Artist"], date=values.get("DateTimeOriginal", ""), collection="Wikimedia Commons",
                source_url="https://commons.wikimedia.org/?curid=" + str(int(row["pageid"])),
                license_url=license_url, kind="still" if mime.startswith("image/") else "film",
                original_url=trusted(info["url"]), description=values["ImageDescription"],
                credit_line=values.get("Attribution") or values.get("Credit", ""),
                notices=[values[k] for k in ("Copyright", "CopyrightNotice", "Disclaimer") if values.get(k)])


def lookup(provider, ident):
    if provider == "cleveland":
        # The museum item page exposes the same per-item licence plus its image description.
        page = fetch("https://www.clevelandart.org/art/" + quote(ident, safe=""), 2 * 1024 * 1024).decode()
        data = re.search(r'<script id="__NEXT_DATA__" type="application/json">([^<]+)</script>', page)
        if not data:
            raise ValueError("Museum source page lacks item metadata")
        row = json.loads(data[1])["props"]["pageProps"]["artworkData"]
        if row["accession_number"] != ident:
            raise ValueError("Museum returned a different artwork")
        return cma_record(row)
    if provider == "commons" and ident.startswith("File:"):
        return commons_record(commons(titles=ident, prop="imageinfo", iiprop="url|mime|extmetadata",
                                     iiextmetadatalanguage="en")["pages"][0])
    raise ValueError("Expected a Cleveland accession or a Commons File: title")


def search(provider, query):
    if provider == "cleveland":
        rows = catalog(CMA + "?" + urlencode(dict(q=query, cc0="", has_image=1, limit=10)))["data"]
        return [dict(id=r["accession_number"], title=r["title"], date=r.get("creation_date")) for r in rows]
    rows = commons(list="search", srnamespace=6, srsearch=query, srlimit=10, srprop="")["search"]
    return [dict(id=r["title"], source_url="https://commons.wikimedia.org/?curid=" + str(r["pageid"])) for r in rows]


def inspected(provider, ident):
    bank = Path(__file__).resolve().parent / "archive_bank"
    for path in sorted(bank.glob("*/record.json")):
        entry = json.loads(path.read_text())
        asset = entry["asset"]
        if (asset["provider"], asset["id"]) != (provider, ident):
            continue
        content = path.with_name("source.jpg").read_bytes()
        if (entry["rights_value"] != "CC0" or asset["license_url"] != CC0 or
                hashlib.sha256(content).hexdigest() != asset["sha256"]):
            raise ValueError("Invalid pinned archive bank record")
        return asset, content
    record = lookup(provider, ident)
    content = fetch(record["original_url"], MAX_BYTES)
    return dict(record, sha256=hashlib.sha256(content).hexdigest()), content


def check_shot(shot, episode, asset):
    if shot["asset"] != asset:
        raise ValueError("Source, credit, rights, context or file changed since inspection")
    quote_text = shot.get("catalog_excerpt", "").strip().casefold()
    if len(quote_text) < 5 or not any(quote_text in asset[k].casefold() for k in ("description", "title")):
        raise ValueError("Catalog excerpt must match the verified source description or title")
    if shot.get("role") not in {"documentary", "illustration"}:
        raise ValueError("State whether this is documentary evidence or an illustration")
    if shot["role"] == "documentary" and not asset["date"]:
        raise ValueError("Documentary shots need a dated catalog record")
    if type(shot.get("turn")) is not int or not 0 <= shot["turn"] < len(episode["dialogue"]):
        raise ValueError("Invalid dialogue turn")
    if shot.get("cue") not in episode["dialogue"][shot["turn"]]:
        raise ValueError("The shot must identify an exact spoken line in its turn")
    if not isinstance(shot.get("context"), str) or not 5 <= len(shot["context"].strip()) <= 60:
        raise ValueError("Supply a short, accurate on-screen subject or context")
    for key, value, lo, hi in [("seconds", shot["seconds"], 3, 8), ("source_in", shot.get("source_in", 0), 0, 3600)]:
        if type(value) not in (int, float) or not math.isfinite(value) or not lo <= value <= hi:
            raise ValueError(f"Invalid {key}")
    if asset["kind"] == "still" and shot.get("source_in", 0):
        raise ValueError("A still cannot have a source timecode")


def frame_files(content, shot, folder):
    """Decode locally, with no source audio, filters from the network or arbitrary URLs."""
    source = folder / "original"
    source.write_bytes(content)
    probe = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-protocol_whitelist", "file", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "json", str(source)], timeout=25))["streams"]
    if not probe:
        raise ValueError("Source has no video or image")
    w, h = probe[0]["width"], probe[0]["height"]
    if max(w, h) < 600 or w * h > 40_000_000:
        raise ValueError("Source dimensions outside supported production range")
    film = shot["asset"]["kind"] == "film"
    count = math.ceil(shot["seconds"] * FPS) if film else 1
    scale = "scale=960:960:force_original_aspect_ratio=decrease"
    filters = f"fps={FPS},{scale}" if film else scale
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "file",
                    "-ss", str(shot.get("source_in", 0)), "-i", str(source), "-map", "0:v:0", "-an",
                    "-vf", filters, "-frames:v", str(count), "-threads", "1", "-q:v", "3",
                    str(folder / "%03d.jpg")], check=True, timeout=100)
    source.unlink()
    if len(list(folder.glob("*.jpg"))) != count:
        raise ValueError("Film ends before the selected shot")
    return count


def prepare(episode_dir, output):
    episode = json.loads((episode_dir / "episode.json").read_text())
    shots = episode.get("archive_shots", [])
    if not shots:
        return
    if not isinstance(shots, list) or len(shots) > 10:
        raise ValueError("Expected up to ten short archive shots")
    output.mkdir(parents=True, exist_ok=True)
    seen = set()
    frames = []
    with tempfile.TemporaryDirectory(dir=output) as stage:
        stage = Path(stage)
        for shot in shots:
            pin = shot["asset"]
            if pin["sha256"] in seen:
                raise ValueError("Use a distinct archive item for each cutaway")
            seen.add(pin["sha256"])
            record, content = inspected(pin["provider"], pin["id"])
            check_shot(shot, episode, record)
            folder = stage / str(len(frames))
            folder.mkdir()
            count = frame_files(content, shot, folder)
            # Move each immutable rendition into the cache before publishing its manifest.
            digest = hashlib.sha256(b"".join(p.read_bytes() for p in sorted(folder.glob("*.jpg")))).hexdigest()
            final = output / digest
            if not final.exists():
                folder.rename(final)
            frames.append(dict(shot=shot, dir=digest, count=count, fps=FPS))
        receipt = dict(verified_at=datetime.now(timezone.utc).isoformat(), shots=frames)
        temp = stage / "receipt.json"
        temp.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
        temp.replace(output / "receipt.json")


def archive_credits(episode, pair_indices=None):
    """Credit only shots in the selected cut. Pass actual retained pairs for YouTube."""
    selected = set(pair_indices) if pair_indices is not None else None
    lines = []
    for shot in episode.get("archive_shots", []):
        if selected is not None and shot["turn"] // 2 not in selected:
            continue
        a = shot["asset"]
        credit = [a["title"], a["creator"], a["collection"], a["date"]]
        if a["credit_line"].lower() != "own work":
            credit.append(a["credit_line"])
        credit.extend(a.get("notices", []))
        label = "CC0 1.0" if a["license_url"] == CC0 else "CC BY 4.0"
        changes = "Excerpted, silent, resized and framed." if a["kind"] == "film" else "Resized and framed."
        credit.extend([a["source_url"], label + " " + a["license_url"], changes])
        lines.append(" · ".join(x for x in credit if x))
    return "\n".join(lines)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cmds = cli.add_subparsers(dest="cmd", required=True)
    for cmd in ["search", "inspect"]:
        p = cmds.add_parser(cmd)
        p.add_argument("provider", choices=["cleveland", "commons"])
        p.add_argument("term", help="Search term or exact item identifier")
    p = cmds.add_parser("prepare")
    p.add_argument("episode_dir", type=Path)
    p.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    if args.cmd == "prepare":
        prepare(args.episode_dir, args.output)
    else:
        data = search(args.provider, args.term) if args.cmd == "search" else inspected(args.provider, args.term)[0]
        print(json.dumps(data, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
