"""Prepare content-addressed portrait covers; never change a YouTube video.

The authored cover catalog covers the authorised archive. New daily episodes
use their own cover metadata and artwork from the exact production commit.
Successful receipts are durable, so later runs need no render or asset upload.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
from urllib.error import HTTPError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from buffer_client import save_json
from github_state import RemoteStateError

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GENERATOR = ROOT / "automation/popup_books/cover.mjs"
MOTIFS = HERE / "cover_motifs.mjs"
REPOSITORY = "What10Things/what10things"
API = "https://api.github.com/repos/" + REPOSITORY
UPLOADS = "https://uploads.github.com/repos/" + REPOSITORY
MAX_PNG_BYTES = 16 * 1024 * 1024
FONTS = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/open-sans/OpenSans-Bold.ttf",
)


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _json_bytes(value) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def _load(path: Path, default=None):
    return json.loads(path.read_text()) if path.exists() else default


def _folder(state: Path, source_key: str) -> Path:
    return state / "items" / _digest(source_key.encode())[:24]


def _png_dimensions(data: bytes) -> tuple[int, int]:
    if (len(data) < 45 or len(data) > MAX_PNG_BYTES or data[:8] != b"\x89PNG\r\n\x1a\n"
            or data[8:16] != b"\x00\x00\x00\rIHDR" or data[-12:] != b"\x00\x00\x00\x00IEND\xaeB`\x82"):
        raise ValueError("Cover is not a bounded, complete PNG")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1080, 1920):
        raise ValueError("Cover must be 1080 by 1920 pixels")
    return width, height


def _asset_identity(slug: str, digest: str) -> tuple[str, str, str]:
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,100}", slug) or not re.fullmatch(r"[a-f0-9]{64}", digest):
        raise ValueError("Invalid cover asset identity")
    tag = "youtube-shorts-covers-" + digest[:2]
    name = slug + "-" + digest[:16] + ".png"
    return tag, name, "https://github.com/" + REPOSITORY + "/releases/download/" + tag + "/" + name


class _NoAuthRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError("Authenticated cover hosting request unexpectedly redirected")


class _PublicRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urlsplit(newurl).scheme != "https":
            raise ValueError("Public cover download must remain on HTTPS")
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if redirected is not None:
            redirected.remove_header("Authorization")
        return redirected


class CoverHost:
    """Immutable release assets: discover before write, never replace or delete."""
    def __init__(self, token: str):
        if not token:
            raise ValueError("GH_MEDIA_TOKEN is required to host prepared covers")
        self.token = token

    def _request(self, method: str, url: str, payload=None, content_type="application/json"):
        parsed = urlsplit(url)
        allowed = (parsed.scheme == "https" and not parsed.username and not parsed.password
                   and parsed.netloc in {"api.github.com", "uploads.github.com"}
                   and parsed.path.startswith("/repos/" + REPOSITORY + "/releases"))
        if not allowed:
            raise ValueError("Cover hosting must stay within this GitHub repository's releases")
        request = Request(url, method=method, data=payload, headers={
            "Authorization": "Bearer " + self.token, "Accept": "application/vnd.github+json",
            "Content-Type": content_type, "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "What10Things-Covers/1.0",
        })
        with build_opener(_NoAuthRedirect()).open(request, timeout=90) as response:
            return json.load(response)

    def _release(self, tag: str):
        url = API + "/releases/tags/" + tag
        try:
            release = self._request("GET", url)
        except HTTPError as exc:
            if exc.code != 404:
                raise
            try:
                release = self._request("POST", API + "/releases", _json_bytes({
                    "tag_name": tag, "name": "What10Things Shorts covers " + tag[-2:],
                    "body": "Content-addressed portrait cover artwork for authorised What10Things videos.",
                    "draft": False, "prerelease": False, "make_latest": "false",
                }))
            except HTTPError as race:
                if race.code != 422:
                    raise
                release = self._request("GET", url)
        if (release.get("tag_name") != tag or release.get("draft") is not False
                or type(release.get("id")) is not int or release["id"] <= 0):
            raise ValueError("Cover release identity or public visibility could not be verified")
        return release

    def _assets(self, release_id: int, name: str):
        found = []
        for page in range(1, 21):
            rows = self._request("GET", API + f"/releases/{release_id}/assets?per_page=100&page={page}")
            if not isinstance(rows, list):
                raise ValueError("GitHub returned an incomplete cover asset listing")
            found.extend(row for row in rows if row.get("name") == name)
            if len(rows) < 100:
                if len(found) > 1:
                    raise ValueError("Several immutable cover assets have the same name")
                return found[0] if found else None
        raise ValueError("Cover release exceeded the bounded asset listing")

    def _verify_public(self, url: str, digest: str, size: int):
        # The canonical URL is constructed locally; no authenticated API header
        # is attached to this request or to its HTTPS CDN redirect.
        request = Request(url, headers={"User-Agent": "What10Things-Covers/1.0"})
        with build_opener(_PublicRedirect()).open(request, timeout=90) as response:
            data = response.read(size + 1)
        if len(data) != size or _digest(data) != digest:
            raise ValueError("Public cover bytes differ from the generated PNG")
        _png_dimensions(data)

    def host(self, png: Path, slug: str) -> dict:
        data = png.read_bytes()
        _png_dimensions(data)
        digest = _digest(data)
        tag, name, url = _asset_identity(slug, digest)
        release = self._release(tag)
        asset = self._assets(release["id"], name)
        if asset is None:
            try:
                asset = self._request("POST", UPLOADS + f"/releases/{release['id']}/assets?name=" + quote(name), data, "image/png")
            except HTTPError as race:
                if race.code != 422:
                    raise
                asset = self._assets(release["id"], name)
        if (not asset or asset.get("name") != name or asset.get("state") != "uploaded"
                or asset.get("size") != len(data) or asset.get("browser_download_url") != url):
            raise ValueError("Immutable cover asset is missing, incomplete, or has different bytes")
        if asset.get("digest") and asset["digest"] != "sha256:" + digest:
            raise ValueError("GitHub's cover asset digest does not match")
        self._verify_public(url, digest, len(data))
        return {"asset_url": url, "sha256": digest, "bytes": len(data), "public_sha256_verified": True}


def _choose_font() -> Path:
    candidates = [os.environ["W10_COVER_FONT"]] if os.environ.get("W10_COVER_FONT") else FONTS
    for candidate in candidates:
        path = Path(candidate)
        if path.is_file():
            return path.resolve()
    raise ValueError("A local bold font is required for the authored cover layout")


def _source(item: dict, authored: dict, previous: dict, github) -> tuple[dict, dict | None, dict, bytes | None]:
    """Return minimal episode/spec plus immutable art provenance and bytes."""
    slug = authored.get("slug") or item.get("slug")
    if not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,100}", slug):
        raise ValueError("Cover catalog needs a safe episode slug")
    if "episode" in item:
        original = item["episode"]
        short = dict(original.get("youtube_short") or {})
        override = _load(HERE / "overrides" / (slug + "-edit.json"), {})
        short.update(override.get("youtube_short") or {})
        episode = {"title": original["title"], "youtube_short": short}
    else:
        if not authored:
            raise ValueError("Archived videos require an authored cover catalog entry")
        episode = {"title": authored.get("title") or item["title"]}
    spec = {key: authored[key] for key in ("headline_lines", "label", "motif") if key in authored}
    spec = spec or (episode.get("youtube_short") or {}).get("cover")
    if spec and spec.get("motif"):
        data = MOTIFS.read_bytes()
        return episode, spec, {"path": "automation/youtube_shorts/cover_motifs.mjs", "sha256": _digest(data)}, data
    path = authored.get("art_path") or "automation/popup_books/episodes/" + slug + "/art.mjs"
    ref = authored.get("art_ref") or item.get("head_sha")
    if not re.fullmatch(r"automation/popup_books/episodes/[a-z0-9][a-z0-9-]*/art\.mjs", path):
        raise ValueError("Cover art must come from a verified episode's art.mjs")
    if not isinstance(ref, str) or not re.fullmatch(r"[a-f0-9]{40}", ref):
        raise ValueError("Native cover art requires its exact source commit")
    prior = (previous.get("source_refs") or {}).get("art") or {}
    if prior.get("path") == path and prior.get("ref") == ref and re.fullmatch(r"[a-f0-9]{64}", prior.get("sha256", "")):
        # A Git commit pins these bytes. Reuse the previously verified digest to
        # avoid downloading old artwork on every ephemeral scheduled runner.
        return episode, spec, {"path": path, "ref": ref, "sha256": prior["sha256"]}, None
    data = github.file(path, ref)
    return episode, spec, {"path": path, "ref": ref, "sha256": _digest(data)}, data


def _prepare(item: dict, authored: dict, state: Path, github, host: CoverHost, font: Path, shared: dict) -> dict:
    source_key = item["source_key"]
    folder = _folder(state, source_key)
    receipt_path = folder / "cover.json"
    previous = _load(receipt_path, {})
    episode, spec, art, art_bytes = _source(item, authored, previous, github)
    slug = authored.get("slug") or item["slug"]
    inputs = {"version": 1, "source_key": source_key, "episode": episode, "spec": spec,
              "art_sha256": art["sha256"], **shared}
    input_hash = _digest(_json_bytes(inputs))
    if (previous.get("source_key") == source_key and previous.get("status") == "prepared"
            and previous.get("input_hash") == input_hash and previous.get("public_sha256_verified") is True
            and previous.get("width") == 1080 and previous.get("height") == 1920
            and previous.get("asset_url") == _asset_identity(slug, previous.get("sha256", ""))[2]):
        return previous
    source_dir, output_dir = folder / "cover-source", folder / "cover-rendered"
    source_dir.mkdir(parents=True, exist_ok=True)
    (source_dir / "episode.json").write_bytes(_json_bytes(episode))
    if art_bytes is None:
        art_bytes = github.file(art["path"], art["ref"])
    if _digest(art_bytes) != art["sha256"]:
        raise ValueError("Pinned cover artwork bytes changed")
    art_file = source_dir / "art.mjs"
    art_file.write_bytes(art_bytes)
    command = [os.environ.get("CODEX_PRIMARY_RUNTIME_NODE") or "node", str(GENERATOR),
               "--episode-dir", str(source_dir), "--output-dir", str(output_dir), "--art-module", str(art_file)]
    if spec is not None:
        spec_path = source_dir / "cover-spec.json"
        spec_path.write_bytes(_json_bytes(spec))
        command.extend(["--spec", str(spec_path)])
    # The art module is trusted repository code, but rendering needs no account
    # credentials. Use an allowlist instead of copying the publisher environment.
    environment = {key: os.environ[key] for key in ("PATH", "CODEX_PRIMARY_RUNTIME_NODE_MODULES", "LANG", "LC_ALL") if key in os.environ}
    environment["W10_COVER_FONT"] = str(font)
    result = subprocess.run(command, env=environment, capture_output=True, text=True, timeout=90)
    if result.returncode:
        raise ValueError("Cover renderer failed: " + result.stderr.strip()[-700:])
    rendered = json.loads(result.stdout)
    png = output_dir / "cover.png"
    data = png.read_bytes()
    _png_dimensions(data)
    if (rendered.get("font", {}).get("sha256") != shared["font_sha256"]
            or rendered.get("source", {}).get("art_sha256") != art["sha256"]
            or rendered.get("files", {}).get("png", {}).get("sha256") != _digest(data)):
        raise ValueError("Cover renderer receipt does not match its inputs and PNG")
    hosted = host.host(png, slug)
    references = {"art": art, **shared}
    for key in ("run_id", "head_sha", "source_tiktok_post_id", "media_url"):
        if item.get(key) is not None:
            references[key] = item[key]
    receipt = {"schema_version": 1, "source_key": source_key, "slug": slug, "status": "prepared",
               "uploaded_to_youtube": False, **hosted, "width": 1080, "height": 1920,
               "headline_lines": rendered["headline_lines"], "label": rendered["label"],
               "input_hash": input_hash, "source_refs": references,
               "prepared_at": datetime.now(timezone.utc).isoformat()}
    save_json(receipt_path, receipt)
    print(json.dumps({"source_key": source_key, "cover_status": "prepared", "asset_url": receipt["asset_url"]}), flush=True)
    return receipt


def prepare_covers(state, github) -> dict:
    """Prepare all authorised archive and discovered production covers.

    Call after production discovery updates state/catalog.json. Ordinary
    per-cover issues are returned; failure of durable state storage aborts.
    """
    state = Path(state)
    authored = _load(HERE / "cover_catalog.json", {})
    authored = authored.get("covers", authored)
    if not isinstance(authored, dict):
        raise ValueError("The authored cover catalog must map source keys to specs")
    manifest = _load(HERE / "backfill.json", {})
    productions = _load(state / "catalog.json", {}).get("episodes", {})
    items = list(manifest.get("videos", [])) + list(productions.values())
    result = {"prepared": [], "issues": []}
    font = _choose_font()
    lock = GENERATOR.parent / "package-lock.json"
    shared = {"generator_sha256": _digest(GENERATOR.read_bytes()), "font_sha256": _digest(font.read_bytes()),
              "runtime_lock_sha256": _digest(lock.read_bytes()) if lock.exists() else None}
    host = CoverHost(getattr(github, "token", None) or os.environ.get("GH_MEDIA_TOKEN", ""))
    seen = set()
    for item in items:
        key = item["source_key"]
        if key in seen:
            continue
        seen.add(key)
        try:
            result["prepared"].append(_prepare(item, authored.get(key, {}), state, github, host, font, shared))
        except RemoteStateError:
            raise
        except Exception as exc:
            issue = {"source_key": key, "error": "Cover preparation failed: " + str(exc)}
            result["issues"].append(issue)
            print(json.dumps(issue), flush=True)
    return result
