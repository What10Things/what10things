"""Carry editorial observations from an exact video cut into the next production brief."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DAILY = "what10things-books"
ROLES = {"research", "script", "director", "set-design", "animation", "performance", "sound", "edit", "captions", "packaging"}
DISPOSITIONS = {"keep", "improve", "block"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def words(obj, keys):
    for key in keys:
        require(isinstance(obj.get(key), str) and obj[key].strip(), f"Missing text for {key}")


def slug(value):
    require(isinstance(value, str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", value), f"Invalid identifier {value!r}")
    return value


def digest(value):
    require(isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value), "Expected an encoded file SHA-256")
    return value


def keyed(items, key="id"):
    require(isinstance(items, list), "Expected a list")
    result = {}
    for item in items:
        ident = slug(item[key])
        require(ident not in result, f"Repeated {key} {ident}")
        result[ident] = item
    return result


def timestamp(value, duration):
    require(type(value) in (int, float) and math.isfinite(value) and 0 <= value < duration,
            f"Time {value!r} is outside the cut")


def review_path(root, series, episode, edition, sha):
    return root / "reviews" / slug(series) / slug(episode) / f"{slug(edition)}-{digest(sha)}.json"


def brief(root, series):
    data = read(root / "briefs" / f"{slug(series)}.json")
    require(data["series"] == series, "Wrong series in brief")
    for rule in keyed(data["instructions"]).values():
        require(rule["role"] in ROLES and rule["mode"] in {"keep", "trial", "standard"}, "Invalid role instruction")
        words(rule, ("instruction", "test"))
        source = rule["source"]
        review = read(review_path(root, series, source["episode"], source["edition"], source["sha256"]))
        require(all(review[k] == source[k] for k in ("episode", "edition", "sha256")) and review["series"] == series,
                "Instruction points to a different cut")
        require(source["finding"] in keyed(review["findings"]), "Instruction cites an unknown finding")
    return data


def prepare(root, series, path):
    current = brief(root, series)
    if path.exists():
        require(read(path) == current, "Brief already exists and differs. Reconcile the episode before replacing it.")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        json.dump(current, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def check(root, series, episode, edition, sha, duration, prior):
    record = read(review_path(root, series, episode, edition, sha))
    require((record["series"], record["episode"], record["edition"], record["sha256"]) ==
            (series, episode, edition, sha), "Critique belongs to another edition or encode")
    require(type(duration) in (int, float) and math.isfinite(duration) and duration > 0, "Invalid media duration")
    words(record, ("review_method", "brief_decision"))
    gaps = record["limitations"]
    require(isinstance(gaps, list) and all(isinstance(v, str) and v.strip() for v in gaps), "Invalid review limitations")
    findings = keyed(record["findings"])
    require(findings, "A screened cut needs an observation")
    types = set()
    for item in findings.values():
        level = item["disposition"]
        require(level in DISPOSITIONS and item["role"] in ROLES, "Unknown finding disposition or role")
        timestamp(item["at_s"], duration)
        words(item, ("observed", "viewer_effect", "action"))
        types.add(level)
    if "keep" not in types:
        words(record, ("no_strength_reason",))
    if not types.intersection({"improve", "block"}):
        words(record, ("no_weakness_reason",))
    require(prior["series"] == series, "Wrong feedback series")
    checks = keyed(record["follow_up"])
    require(set(checks) == set(keyed(prior["instructions"])), "Account for each instruction in the incoming brief")
    for item in checks.values():
        require(item["result"] in {"met", "missed", "not-applicable", "unverified"}, "Unknown follow-up result")
        words(item, ("evidence",))
        if item["result"] in {"met", "missed"}:
            timestamp(item["at_s"], duration)
    require(record["decision"] in {"release", "revise"}, "Unknown decision")
    require(record["decision"] == "release" and "block" not in types, "Cut requires revision before posting")


def daily(root, episode, preview, folder):
    manifest = read(folder / "preview.json")
    require(manifest["slug"] == episode, "Wrong preview episode")
    snapshot = preview / "automation/popup_books/episodes" / slug(episode) / "critique-brief.json"
    archived_root = preview / "automation/video_critique"
    if (archived_root / "briefs" / f"{DAILY}.json").exists():
        prior = brief(archived_root, DAILY)
        require(read(snapshot) == prior, "Episode did not carry its preview branch's role instructions")
    else:
        # The existing forecast approval predates role briefs. A new preview must carry one.
        require(episode == "ensemble-freeze-forecast" and manifest["head_sha"] == "b7f768ef2e183f054732f5caaaa782b46ed05528",
                "New production previews must include the series brief")
        prior = {"series": DAILY, "instructions": []}
    brief(root, DAILY)
    for edition, quality, filename in (("tiktok", "master", "episode.mp4"), ("shorts", "short", "short.mp4")):
        qa = read(folder / "quality" / quality / "review.json")
        sha = manifest["files"][filename]
        require(qa["sha256"] == sha and qa["edition"] == edition and qa["technical_pass"] is True,
                "Critique requires the verified quality report for this edition")
        check(root, DAILY, episode, edition, sha, qa["streams"]["duration_s"], prior)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    start = subs.add_parser("start", help="Snapshot the role instructions before drafting")
    start.add_argument("series")
    start.add_argument("output", type=Path)
    one = subs.add_parser("check", help="Check a critique against an encoded file and its original brief")
    for name in ("series", "episode", "edition"):
        one.add_argument(name)
    one.add_argument("media", type=Path)
    one.add_argument("snapshot", type=Path)
    pair = subs.add_parser("daily", help="Run after production release_review.py verify")
    pair.add_argument("episode")
    pair.add_argument("preview_checkout", type=Path)
    pair.add_argument("bundle", type=Path)
    args = parser.parse_args()
    if args.command == "start":
        prepare(HERE, args.series, args.output)
        for rule in read(args.output)["instructions"]:
            print(f'{rule["role"]} [{rule["id"]}]: {rule["instruction"]} Check: {rule["test"]}')
    elif args.command == "daily":
        daily(HERE, args.episode, args.preview_checkout, args.bundle)
    else:
        import subprocess
        hasher = hashlib.sha256()
        with args.media.open("rb") as media:
            for chunk in iter(lambda: media.read(1024 * 1024), b""):
                hasher.update(chunk)
        duration = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                                  "-of", "csv=p=0", str(args.media)], text=True))
        check(HERE, args.series, args.episode, args.edition, hasher.hexdigest(), duration, read(args.snapshot))
    print("Critique checks passed")


if __name__ == "__main__":
    main()
