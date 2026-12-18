"""Prepare and schedule Shorts without changing the TikTok publishing path.

Run on a free standard GitHub runner with durable remote publishing receipts.
Fresh daily episodes get the 19:00 London slot; a finite, explicitly authorised
backfill uses 13:00. No more than two uploads per day or eight pending posts.
"""
from __future__ import annotations

from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
from urllib.error import HTTPError
from urllib.parse import quote, urlsplit
from urllib.request import Request, HTTPRedirectHandler, build_opener
import zipfile

from buffer_client import (BufferClient, CapacityUnavailable, YOUTUBE_CHANNEL_ID, LONDON,
                           QUEUE_STATUSES, choose_slot, queued_count, save_json)
from shorts_edit import export_short, probe_media, sha256

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent / "popup_books"))
from production.archive_media import archive_credits
REPOSITORY = "What10Things/what10things"
API = "https://api.github.com/repos/" + REPOSITORY
START_DATE = "2026-12-01"
MAX_PENDING = 8
BACKFILL_PENDING = 6
EXTRA_SHORT = "popup:2026-12-17:how-leaves-breathe"


class SafeRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urlsplit(newurl).scheme != "https":
            raise ValueError("Downloads must remain on HTTPS")
        redirected = super().redirect_request(req, fp, code, msg, headers, newurl)
        if urlsplit(req.full_url).netloc != urlsplit(newurl).netloc:
            redirected.remove_header("Authorization")
        return redirected


class GitHub:
    def __init__(self):
        self.token = os.environ["GH_MEDIA_TOKEN"]
        self.opener = build_opener(SafeRedirect())

    def request(self, url, *, raw=False):
        if not url.startswith(API + "/"):
            raise ValueError("GitHub request must stay in the What10Things repository")
        headers = {"Authorization": "Bearer " + self.token,
                   "Accept": "application/vnd.github.raw+json" if raw else "application/vnd.github+json",
                   "User-Agent": "What10Things-YouTubeShorts/1.0"}
        with self.opener.open(Request(url, headers=headers), timeout=90) as response:
            data = response.read()
        return data if raw else json.loads(data)

    def file(self, path, ref):
        if not re.fullmatch(r"[a-f0-9]{40}", ref):
            raise ValueError("Source files require the exact production commit")
        return self.request(API + "/contents/" + quote(path, safe="/") + "?ref=" + ref, raw=True)

    def download(self, url, target, *, authenticated=False):
        if urlsplit(url).scheme != "https":
            raise ValueError("Only HTTPS media downloads are accepted")
        if authenticated and not url.startswith(API + "/actions/artifacts/"):
            raise ValueError("Authenticated downloads must be verified repository artifacts")
        headers = {"User-Agent": "What10Things-YouTubeShorts/1.0"}
        if authenticated:
            headers["Authorization"] = "Bearer " + self.token
        target = Path(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        part = target.with_suffix(target.suffix + ".download")
        try:
            with self.opener.open(Request(url, headers=headers), timeout=180) as response, part.open("wb") as stream:
                total = 0
                for block in iter(lambda: response.read(1024 * 1024), b""):
                    total += len(block)
                    if total > 1024 * 1024 * 1024:
                        raise ValueError("Video artifact exceeded the one-gigabyte download budget")
                    stream.write(block)
            os.replace(part, target)
        finally:
            part.unlink(missing_ok=True)


def record_folder(state, source_key):
    return state / "items" / hashlib.sha256(source_key.encode()).hexdigest()[:24]


def load_json(path, default=None):
    return json.loads(Path(path).read_text()) if Path(path).exists() else default


def seed_existing(state, entries):
    for entry in entries:
        if not entry.get("existing_post_id"):
            continue
        path = record_folder(state, entry["source_key"]) / "buffer.json"
        if not path.exists():
            save_json(path, {"source_key": entry["source_key"], "channel_id": YOUTUBE_CHANNEL_ID,
                             "post_id": entry["existing_post_id"], "status": "queued"})


def discover_productions(github, state):
    """Remember verified producer runs so later queue fills need no rerender."""
    catalog_path = state / "catalog.json"
    catalog = load_json(catalog_path, {"runs": {}, "episodes": {}})
    for page in range(1, 21):
        listing = github.request(API + "/actions/workflows/popup-books.yml/runs"
                                 f"?status=success&branch=main&per_page=100&page={page}")
        runs = listing.get("workflow_runs", [])
        stop = False
        for run in runs:
            if run.get("created_at", "")[:10] < START_DATE:
                stop = True
                continue
            run_key = str(run["id"])
            if run_key in catalog["runs"]:
                continue
            if (run.get("event") != "push" or run.get("head_branch") != "main"
                    or run.get("conclusion") != "success"
                    or run.get("path") != ".github/workflows/popup-books.yml"
                    or (run.get("head_repository") or {}).get("full_name") != REPOSITORY):
                continue
            ref = run["head_sha"]
            slug = github.file("automation/popup_books/request.txt", ref).decode().strip()
            if not re.fullmatch(r"[a-z0-9][a-z0-9-]+", slug):
                raise ValueError("Invalid production episode slug")
            episode = json.loads(github.file(f"automation/popup_books/episodes/{slug}/episode.json", ref))
            day = episode.get("publication_date")
            if not isinstance(day, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day) or day < START_DATE:
                catalog["runs"][run_key] = "before-shorts-start"
                continue
            key = f"popup:{day}:{slug}"
            # A newer successful render is preferred until this episode is prepared.
            previous = catalog["episodes"].get(key)
            prepared = (record_folder(state, key) / "ready.json").exists()
            submitted = load_json(record_folder(state, key) / "buffer.json", {}).get("post_id")
            if previous is None or (int(run["id"]) > int(previous["run_id"]) and not prepared and not submitted):
                catalog["episodes"][key] = {"source_key": key, "slug": slug, "run_id": run["id"],
                                              "head_sha": ref, "publication_date": day,
                                              "episode": episode, "run_url": run["html_url"]}
            catalog["runs"][run_key] = key
        save_json(catalog_path, catalog)
        if stop or len(runs) < 100:
            break
    else:
        raise RuntimeError("Production discovery exceeded its bounded history window")
    return sorted(catalog["episodes"].values(), key=lambda item: (item["publication_date"], item["slug"]))


def extract_artifact(github, item, folder, approval=None):
    source = folder / "master.mp4"
    timing_path = folder / "timing.json"
    provenance_path = folder / "source.json"
    identity = {"run_id": int(item["run_id"]), "head_sha": item["head_sha"]}
    files = {"episode.mp4": source, "timing.json": timing_path}
    if approval:
        files.update({"short.mp4": folder / "episode.mp4", "short.edit.json": folder / "episode.edit.json"})
        identity["approved_short_sha256"] = approval["short_sha256"]
    try:
        provenance = load_json(provenance_path, {})
    except (json.JSONDecodeError, UnicodeDecodeError):
        provenance = {}
    historical_timing = (HERE / "overrides" / (item["slug"] + "-timing.json")).exists()
    if (isinstance(provenance, dict) and source.exists()
            and all(provenance.get(key) == value for key, value in identity.items())
            and provenance.get("master_sha256") == sha256(source)
            and (not approval or (files["short.mp4"].exists() and files["short.edit.json"].exists()
                                  and sha256(files["short.mp4"]) == approval["short_sha256"]
                                  and sha256(files["short.edit.json"]) == provenance.get("edit_sha256")))):
        expected_timing = provenance.get("timing_sha256")
        if timing_path.exists():
            if expected_timing and expected_timing == sha256(timing_path):
                return source
        elif expected_timing is None and historical_timing:
            return source
    # Invalidate the previous extraction before any request or replacement.
    # A killed download/extraction therefore cannot leave a reusable mixed cache.
    provenance_path.unlink(missing_ok=True)
    timing_path.unlink(missing_ok=True)
    result = github.request(API + f"/actions/runs/{item['run_id']}/artifacts?per_page=100")
    expected = f"what10things-popup-book-{item['run_id']}"
    artifact = next((a for a in result.get("artifacts", []) if a.get("name") == expected and not a.get("expired")), None)
    if not artifact:
        raise RuntimeError("The verified production artifact is missing or expired")
    archive = folder / "production.zip"
    github.download(artifact["archive_download_url"], archive, authenticated=True)
    try:
        with zipfile.ZipFile(archive) as zipped:
            for filename, destination in files.items():
                matches = [name for name in zipped.namelist() if name.rsplit("/", 1)[-1] == filename]
                if not matches:
                    if approval or filename == "episode.mp4":
                        raise ValueError(f"Production artifact is missing {filename}")
                    continue
                if len(matches) != 1:
                    raise ValueError("Production artifact contains ambiguous file names")
                info = zipped.getinfo(matches[0])
                if info.file_size > 1024 * 1024 * 1024:
                    raise ValueError("Uncompressed artifact is too large")
                stage = destination.with_suffix(destination.suffix + ".tmp")
                with zipped.open(info) as stream, stage.open("wb") as output:
                    shutil.copyfileobj(stream, output)
                os.replace(stage, destination)
        if approval:
            if sha256(source) != approval["master_sha256"] or sha256(files["short.mp4"]) != approval["short_sha256"]:
                raise ValueError("Publishing artifact differs from the reviewed video")
            identity["edit_sha256"] = sha256(files["short.edit.json"])
        # This atomic marker is written last, only after all required files
        # have been extracted successfully from the selected producer artifact.
        save_json(provenance_path, {"schema_version": 1, **identity,
                                   "artifact_id": artifact["id"],
                                   "master_sha256": sha256(source),
                                   "timing_sha256": sha256(timing_path) if timing_path.exists() else None})
    finally:
        archive.unlink(missing_ok=True)
    return source


def short_description(episode, selected_pairs=None):
    settings = episode.get("youtube_short", {})
    title = settings.get("title") or " ".join(episode["title"])
    hook = episode["dialogue"][0][0]
    description = settings.get("description") or f"{title} — {hook}"
    if not isinstance(description, str) or not description.strip():
        raise ValueError("Write a short, accurate YouTube description")
    subjects = settings.get("hashtags", episode.get("hashtags", []))
    if not isinstance(subjects, list) or any(not isinstance(tag, str) for tag in subjects):
        raise ValueError("YouTube hashtags must be a list of relevant topic strings")
    hashtags = []
    for tag in subjects:
        clean = re.sub(r"[^\w]", "", tag.lstrip("#"))
        if clean and clean.lower() not in {"shorts", "what10things"} and "#" + clean not in hashtags:
            hashtags.append("#" + clean)
        if len(hashtags) == 3:
            break
    hashtags += ["#What10Things", "#Shorts"]
    result = description.strip() + "\n\n" + " ".join(hashtags)
    credits = archive_credits(episode, selected_pairs)
    if credits:
        result += "\n\n" + credits
    if len(result) > 5000:
        raise ValueError("YouTube description exceeds 5,000 characters")
    return result


def prepare_production(github, state, item):
    print(f"Preparing new Short: {item['slug']} from run {item['run_id']}", flush=True)
    folder = record_folder(state, item["source_key"])
    folder.mkdir(parents=True, exist_ok=True)
    ready = folder / "ready.json"
    if ready.exists():
        return load_json(ready)
    try:
        approval = json.loads(github.file(f"automation/popup_books/episodes/{item['slug']}/approval.json", item["head_sha"]))
        if not isinstance(approval, dict) or approval.get("decision") != "release":
            raise ValueError("A staged episode needs an accepted release decision")
    except HTTPError as exc:
        # Only the original five episodes predate reviewed Shorts encodes.
        old_slugs = {"amoc-ocean-current", "london-christmas-lights", "michael-caine-two-names",
                     "planet-x2", "spurs-sliding-pitch"}
        if exc.code != 404 or item["slug"] not in old_slugs:
            raise
        approval = None
    source = extract_artifact(github, item, folder, approval)
    print(f"Verified source artifact for {item['slug']}; preparing complete dialogue pairs", flush=True)
    episode = dict(item["episode"])
    timing = load_json(folder / "timing.json")
    pair_indices = None
    override = load_json(HERE / "overrides" / (item["slug"] + "-edit.json"))
    if override:
        # Overrides only apply to the original render, never to a future re-edit.
        provenance = override.get("provenance", {})
        expected_run = override.get("source_run_id", override.get("run_id", provenance.get("run_id")))
        if expected_run is None or int(expected_run) != int(item["run_id"]):
            raise ValueError("Editorial override does not identify this source production")
        pair_indices = override.get("pair_indices", override.get("selected_pairs"))
        episode["youtube_short"] = {**episode.get("youtube_short", {}), **override.get("youtube_short", {})}
        if timing is None:
            timing = load_json(HERE / "overrides" / (item["slug"] + "-timing.json"))
    if timing is None:
        raise ValueError("Original turn timings are required for a Shorts edition")
    if approval:
        edit = load_json(folder / "episode.edit.json")
        if (edit["source_sha256"] != approval["master_sha256"] or edit["output_sha256"] != approval["short_sha256"]
                or edit["selected_pairs"] != episode["youtube_short"]["pair_indices"]):
            raise ValueError("The Shorts receipt differs from the approved episode and selected pairs")
        edit["media"] = probe_media(folder / "episode.mp4")
        if not 61 <= edit["media"]["duration"] < 180:
            raise ValueError("Approved Shorts edition must be at least 61 and under 180 seconds")
    else:
        edit = export_short(source, folder / "episode.mp4", episode=episode, timing=timing,
                            pair_indices=pair_indices, max_duration=175)
    print(f"Short validated: {edit['media']['duration']:.3f} seconds; hosting verified media", flush=True)
    sys.path.insert(0, str(HERE.parent / "paper_shorts"))
    from release import host
    hosted_path = folder / "host.json"
    hosted = load_json(hosted_path)
    if approval and hosted and not hosted["url"].endswith(f"-{approval['short_sha256'][:16]}.mp4"):
        hosted = None
    if not hosted:
        hosted = {"url": host(folder, item["slug"] + "-youtube-short")}
        save_json(hosted_path, hosted)
    title = episode.get("youtube_short", {}).get("title") or " ".join(episode["title"])
    if not 1 <= len(title) <= 100:
        raise ValueError("Author a YouTube title no longer than 100 characters")
    result = {"source_key": item["source_key"], "media_url": hosted["url"], "title": title,
              "description": short_description(episode, edit["selected_pairs"]), "duration_seconds": edit["media"]["duration"],
              "width": edit["media"]["width"], "height": edit["media"]["height"],
              "source_run": item["run_id"], "selected_pairs": edit["selected_pairs"]}
    save_json(ready, result)
    return result


def prepare_backfill(github, state, item):
    print(f"Checking archived Short: {item['title']}", flush=True)
    folder = record_folder(state, item["source_key"])
    folder.mkdir(parents=True, exist_ok=True)
    ready = folder / "ready.json"
    if ready.exists():
        return load_json(ready)
    if not item["media_url"].startswith("https://github.com/What10Things/what10things/releases/download/"):
        raise ValueError("Backfill media must be from the verified project archive")
    source = folder / "original.mp4"
    if not source.exists():
        github.download(item["media_url"], source)
    expected = re.search(r"-([a-f0-9]{16})\.mp4$", item["media_url"])
    if expected and not sha256(source).startswith(expected.group(1)):
        raise ValueError("Backfill bytes do not match their content-addressed archive filename")
    media = probe_media(source)
    if not 0 < media["duration"] <= 180:
        raise ValueError("Backfill needs a separately edited Shorts version")
    result = {"source_key": item["source_key"], "media_url": item["media_url"], "title": item["title"],
              "description": item["description"], "duration_seconds": media["duration"],
              "width": media["width"], "height": media["height"]}
    save_json(ready, result)
    return result


def acknowledged_archive_failure(issue):
    # Buffer confirmed the 12 December 13:00 daily-limit failure. Keep
    # refreshing the original receipt. Never forgive a different error.
    return issue == {"source_key": "backfill:6b0b57e25e276ead9fdc923a",
                     "post_id": "6b15fc6dae5ec0475a7e32dc", "status": "delivery_failed"}


def refresh_existing(client, state):
    errors = []
    for path in (state / "items").glob("*/buffer.json"):
        record = load_json(path)
        if record.get("post_id") and record.get("status") != "sent":
            try:
                record = client.refresh_receipt(path)
            except Exception as exc:
                from github_state import RemoteStateError
                if isinstance(exc, RemoteStateError):
                    raise
                errors.append({"source_key": record.get("source_key"), "post_id": record.get("post_id"),
                               "error": "Existing post could not be checked: " + str(exc)})
                continue
        if record.get("status") in {"delivery_failed", "draft", "needs_approval", "confirm_remote"}:
            errors.append({"source_key": record.get("source_key"), "status": record.get("status"),
                           "post_id": record.get("post_id")})
    return errors


def publish_item(client, state, ready, hour):
    path = record_folder(state, ready["source_key"]) / "buffer.json"
    posts = client.posts()
    if ready["source_key"] == EXTRA_SHORT:
        first = "popup:2026-12-17:darts-impossible-169"
        previous = load_json(record_folder(state, first) / "buffer.json")
        if not (previous and previous.get("source_key") == first and previous.get("channel_id") == YOUTUBE_CHANNEL_ID
                    and previous.get("status") in {"queued", "sent"} and previous.get("post_id")
                    and (previous.get("due_at") or "").startswith("2026-12-17T19:00:")
                    and any(p.get("id") == previous["post_id"] and p.get("status") in {"scheduled", "sending", "sent"}
                            and (p.get("dueAt") or "").startswith("2026-12-17T19:00:")
                            for p in posts)):
            raise ValueError("Reconcile the first Short before the second reservation")
        due_at = choose_slot(posts, hour=21, horizon_days=1)
        if datetime.fromisoformat(due_at).astimezone(LONDON).date().isoformat() != "2026-12-17":
            raise CapacityUnavailable("One-time slot has closed")
    else:
        due_at = choose_slot(posts, hour=hour)
    args = {key: ready[key] for key in ("source_key", "media_url", "title", "description", "duration_seconds", "width", "height")}
    result = client.schedule_short(path, due_at=due_at, queue_target=MAX_PENDING, **args)
    print(json.dumps({"source_key": ready["source_key"], "status": result["status"],
                      "post_id": result.get("post_id"), "due_at": result.get("due_at"),
                      "duration_seconds": ready["duration_seconds"]}))
    return result


def run(state, client, github):
    manifest = load_json(HERE / "backfill.json")
    seed_existing(state, manifest["videos"])
    refresh_existing(client, state)
    issues = []
    unresolved_archive = []
    covers = {"prepared": [], "issues": []}
    def checkpoint():
        records = [load_json(path) for path in (state / "items").glob("*/buffer.json")]
        summary = {"checked_at": datetime.now(timezone.utc).isoformat(), "channel_id": YOUTUBE_CHANNEL_ID,
                   "records": records, "issues": issues, "acknowledged_archive": unresolved_archive,
                   "covers_prepared": len(covers["prepared"]),
                   "covers_applied_to_youtube": False}
        save_json(state / "summary.json", summary)
        return summary
    # Existing receipts are never silently replaced, even if a user deletes a post.
    for item in discover_productions(github, state):
        # Reviewed pairs from this release date have exactly one owner on Mainbuyer2.
        # Never turn a missing ARM receipt into a second submission here.
        if item.get("publication_date", "") >= "2026-12-19":
            print("Mainbuyer2 delivery owns", item["source_key"], flush=True)
            continue
        receipt = load_json(record_folder(state, item["source_key"]) / "buffer.json")
        if receipt and receipt.get("post_id"):
            continue
        # Never roll a missed one-off into the next day or let it block
        # subsequent productions. Keep pending intents visible for reconciliation.
        if item["source_key"] == EXTRA_SHORT and datetime.now(LONDON).date().isoformat() > "2026-12-17":
            if receipt and receipt.get("status") == "confirm_remote":
                issues.append({"source_key": EXTRA_SHORT, "error": "Check unresolved one-time booking"})
            continue
        if queued_count(client.posts()) >= MAX_PENDING:
            print("::warning::No Short booked. Pending queue target reached.", flush=True)
            break
        try:
            publish_item(client, state, prepare_production(github, state, item), 19)
        except CapacityUnavailable as exc:
            print(f"::warning::Short not booked for {item['source_key']}. {exc}", flush=True)
            break
        except Exception as exc:
            from github_state import RemoteStateError
            if isinstance(exc, RemoteStateError):
                raise
            issues.append({"source_key": item["source_key"], "error": str(exc)})
            print(json.dumps(issues[-1]), flush=True)
            checkpoint()
    for item in manifest["videos"]:
        receipt = load_json(record_folder(state, item["source_key"]) / "buffer.json")
        if receipt and receipt.get("post_id"):
            continue
        posts = client.posts()
        backfill_ids = {load_json(record_folder(state, video["source_key"]) / "buffer.json", {}).get("post_id")
                        for video in manifest["videos"]}
        waiting = sum(p.get("id") in backfill_ids and p.get("status") in QUEUE_STATUSES for p in posts)
        if waiting >= BACKFILL_PENDING or queued_count(posts) >= MAX_PENDING - 1:
            break
        try:
            publish_item(client, state, prepare_backfill(github, state, item), 13)
        except CapacityUnavailable:
            break
        except Exception as exc:
            from github_state import RemoteStateError
            if isinstance(exc, RemoteStateError):
                raise
            issues.append({"source_key": item["source_key"], "error": str(exc)})
            print(json.dumps(issues[-1]), flush=True)
            checkpoint()
    for issue in refresh_existing(client, state):
        if acknowledged_archive_failure(issue):
            unresolved_archive.append(issue)
            print("::warning::12 December Leomie Anderson backlog delivery failed at the channel limit. Original receipt retained. No retry.")
        else:
            issues.append(issue)
    from covers import prepare_covers
    covers = prepare_covers(state, github)
    issues.extend(covers["issues"])
    summary = checkpoint()
    print(json.dumps(summary))
    if issues:
        raise RuntimeError("One or more Shorts need reconciliation; see the workflow summary")


def main():
    # An already queued pre-migration job checks out main on the former ARM
    # runner. It must retire without publishing or using that machine's stale
    # local receipts when the hosted publisher is running independently.
    if os.environ.get("GITHUB_ACTIONS") == "true" and os.environ.get("YOUTUBE_STATE_BACKEND") != "github":
        print("Retired publisher workflow revision; durable hosted workflow owns the queue.", flush=True)
        return
    data_home = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    state = data_home / "what10things-youtube-shorts"
    state.mkdir(parents=True, exist_ok=True)
    with (state / "publisher.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if os.environ.get("YOUTUBE_STATE_BACKEND") == "github":
            from github_state import GitHubState
            from buffer_client import set_save_hook
            remote = GitHubState(state)
            remote.restore()
            set_save_hook(remote.save_hook)
            print("Restored durable publishing receipts from GitHub.", flush=True)
        client = BufferClient()
        client.channel()
        run(state, client, GitHub())


if __name__ == "__main__":
    main()
