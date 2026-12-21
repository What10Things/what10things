"""Bind both released encodes to a reviewed preview and the committed renderer inputs."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
from urllib.request import Request, urlopen

REPO = Path(__file__).resolve().parents[3]
BOOK = REPO / "automation/popup_books"
PREVIEW_WORKFLOW = ".github/workflows/production-preview.yml"
LEGACY = {
    "amoc-ocean-current": "e2a801421d74bcbcd386200bece60176e3b509d6",
    "london-christmas-lights": "8f068326c6891856fbc3eb972f3c8b19f2cfa30c",
    "michael-caine-two-names": "eba72b478157b37817ae001906b3ad8cee50d38d",
    "planet-x2": "aa82b56dbf460c726484060812c79b27525a2b61",
    "spurs-sliding-pitch": "9483420a4a00064b04db4141f38ed7f0e90d04a5",
}
FILES = (
    "episode.mp4", "short.mp4", "short.edit.json", "probe.json", "timing.json",
    "quality/master/review.json", "quality/master/contact-sheet.jpg",
    "quality/short/review.json", "quality/short/contact-sheet.jpg",
    "quality/master/caption.txt", "quality/short/caption.txt",
)


def read(path):
    return json.loads(Path(path).read_text())


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def check_slug(slug):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]+", slug):
        raise ValueError("Expected a production episode slug")


def input_hash(repo, slug):
    """Hash git modes, object IDs and names for the exact input files on this checkout."""
    check_slug(slug)
    prefix = b"automation/popup_books/"
    episode = prefix + b"episodes/" + slug.encode() + b"/"
    entries = subprocess.check_output([
        "git", "-C", str(repo), "ls-tree", "-rz", "--full-tree", "HEAD", "--",
        "automation/popup_books", "automation/youtube_shorts/shorts_edit.py", PREVIEW_WORKFLOW,
    ]).split(b"\0")
    digest = hashlib.sha256()
    found = False
    for entry in entries:
        if not entry:
            continue
        name = entry.split(b"\t", 1)[1]
        if name.startswith(prefix + b"episodes/") and not name.startswith(episode):
            continue
        if name in (episode + b"approval.json", prefix + b"request.txt", prefix + b"publish-run.txt"):
            continue
        if name == episode + b"episode.json":
            found = True
        digest.update(entry + b"\0")
    if not found:
        raise ValueError("Preview requires a committed episode.json")
    return digest.hexdigest()


def output(**values):
    with Path(os.environ["GITHUB_OUTPUT"]).open("a") as handle:
        for key, value in values.items():
            print(f"{key}={value}", file=handle)


def approval(slug):
    return read(BOOK / "episodes" / slug / "approval.json")


def gate(slug):
    check_slug(slug)
    if slug in LEGACY:
        tree = subprocess.check_output(
            ["git", "-C", str(REPO), "rev-parse", f"HEAD:automation/popup_books/episodes/{slug}"], text=True).strip()
        if tree == LEGACY[slug]:
            output(slug=slug, mode="legacy")
            return
    decision = approval(slug)
    run, attempt = decision.get("run_id"), decision.get("run_attempt")
    ref = decision.get("head_sha", "")
    if (type(run) is not int or run <= 0 or type(attempt) is not int or attempt <= 0
            or not re.fullmatch(r"[0-9a-f]{40}", ref) or decision.get("decision") != "release"):
        raise ValueError("Review must identify an accepted preview commit, run and attempt")
    repository = os.environ["GITHUB_REPOSITORY"]
    request = Request(f"https://api.github.com/repos/{repository}/actions/runs/{run}/attempts/{attempt}",
                      headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                               "Accept": "application/vnd.github+json"})
    with urlopen(request, timeout=60) as response:
        record = json.load(response)
    required = {"id": run, "run_attempt": attempt, "event": "push", "status": "completed",
                "conclusion": "success", "head_sha": ref, "head_branch": "production-review/" + slug,
                "path": PREVIEW_WORKFLOW}
    if (any(record.get(key) != expected for key, expected in required.items())
            or (record.get("head_repository") or {}).get("full_name", "").lower() != repository.lower()):
        raise ValueError("Approval does not identify a successful preview from this repository and episode")
    output(slug=slug, mode="reviewed", run=run, ref=ref, artifact=f"video-review-{run}-{attempt}")


def create_manifest(slug, destination):
    destination.mkdir(parents=True, exist_ok=True)
    digests = {}
    for name in FILES:
        src, dest = BOOK / name, destination / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        digests[name] = sha256(dest)
    manifest = {"slug": slug, "head_sha": os.environ["GITHUB_SHA"], "run_id": int(os.environ["GITHUB_RUN_ID"]),
                "run_attempt": int(os.environ["GITHUB_RUN_ATTEMPT"]), "inputs_sha256": input_hash(REPO, slug),
                "files": digests}
    (destination / "preview.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(manifest, indent=2))


def verify_observations(review, observations, digest, edition):
    if review.get("technical_pass") is not True or review.get("sha256") != digest or review.get("edition") != edition:
        raise ValueError(f"{edition} QA did not pass for the approved encode")
    warnings = [item for item in review["findings"] if item["level"] == "review"]
    disposition = observations.get("warning_disposition")
    if warnings and (not isinstance(disposition, str) or not disposition.strip()):
        raise ValueError(f"Review the timecoded {edition} warnings and record the disposition")
    duration = review["streams"]["duration_s"]
    pins = []
    for field in ("hook", "explanation", "payoff"):
        pin = observations.get(field, {})
        at = pin.get("at_s")
        if (type(at) not in (int, float) or not math.isfinite(at) or not 0 <= at < duration
                or not isinstance(pin.get("observed"), str) or not pin["observed"].strip()):
            raise ValueError(f"{edition} requires a timed observation for {field}")
        pins.append(at)
    if pins[0] > 6 or not pins[0] < pins[1] < pins[2]:
        raise ValueError(f"Inspect the opening six seconds, then the explanation and the payoff in {edition}")
    for field in ("sound", "captions"):
        if not isinstance(observations.get(field), str) or not observations[field].strip():
            raise ValueError(f"{edition} requires an observation on {field}")


def verify_bundle(slug, main, preview_checkout, folder, decision):
    manifest = read(folder / "preview.json")
    for key in ("head_sha", "run_id", "run_attempt"):
        if manifest.get(key) != decision.get(key):
            raise ValueError("Review identifies different preview provenance")
    expected = input_hash(main, slug)
    if (manifest.get("slug") != slug or manifest.get("inputs_sha256") != expected
            or input_hash(preview_checkout, slug) != expected):
        raise ValueError("Episode, renderer, or review tooling changed. Render and review the revised episode.")
    for name in FILES:
        if manifest["files"].get(name) != sha256(folder / name):
            raise ValueError(f"Preview artifact failed integrity check for {name}")
    for key, file, edition in (("master", "episode.mp4", "tiktok"), ("short", "short.mp4", "shorts")):
        digest = decision.get(key + "_sha256")
        if digest != manifest["files"][file]:
            raise ValueError(f"Approved {key} digest differs from the encoded preview")
        verify_observations(read(folder / f"quality/{key}/review.json"), decision["observations"][key], digest, edition)
    episode=read(main / "automation/popup_books/episodes" / slug / "episode.json")
    if episode.get("publication_date") in ("2026-12-22","2026-12-23","2026-12-24"):
        from december_trial import trial_limits
        lo,hi=trial_limits(episode)
        for key in ("master","short"):
            report=read(folder / f"quality/{key}/review.json")
            if not all(lo<=report["streams"][field]<=hi for field in ("duration_s","video_duration_s","audio_duration_s")):
                raise ValueError("Trial runtime mismatch")
            evidence=decision["observations"][key]["follow_cue"]
            trial_limits(dict(publication_date=episode["publication_date"],follow_cue=evidence))
            if evidence!=episode["follow_cue"]:
                raise ValueError("Review the actual spoken and visible trial cue on both encodes")
    edit = read(folder / "short.edit.json")
    if edit["source_sha256"] != decision["master_sha256"] or edit["output_sha256"] != decision["short_sha256"]:
        raise ValueError("The approved short did not originate from the approved master")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("gate", "bundle", "verify"))
    parser.add_argument("slug")
    parser.add_argument("--folder", type=Path)
    parser.add_argument("--preview-checkout", type=Path)
    args = parser.parse_args()
    check_slug(args.slug)
    if args.operation == "gate":
        gate(args.slug)
    elif args.operation == "bundle":
        create_manifest(args.slug, args.folder)
    else:
        verify_bundle(args.slug, REPO, args.preview_checkout, args.folder, approval(args.slug))


if __name__ == "__main__":
    main()
