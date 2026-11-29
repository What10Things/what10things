"""Read today's researched batch and compare canonical subjects with release history."""
import json
import re
import unicodedata
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

BATCHES = Path(__file__).with_name("daily")
HISTORY = {
    "tidal locking of the moon", "lunar-field-notes", "canal locks", "wasp-39-b",
    "unbelievable places in the world", "uk wildfire warnings", "teamwork challenge", "weather report",
}


def key(value):
    plain = unicodedata.normalize("NFKD", value.casefold())
    plain = "".join(char for char in plain if not unicodedata.combining(char))
    words = re.findall(r"[a-z0-9]+", plain)
    return " ".join(words)


def content_words(value):
    common = {"a", "an", "of", "the", "in", "do", "does", "we", "is", "how", "why", "what", "things", "about"}
    return {word.removesuffix("s") if len(word) > 4 and not word.endswith("ss") else word
            for word in value.split() if word not in common}


def repeated(ids, used):
    if ids & used:
        return True
    for current in map(content_words, ids):
        for prior in map(content_words, used):
            shared = len(current & prior)
            if shared >= 2 and shared / max(len(current), len(prior)) >= 0.8:
                return True
    return False


def identities(plan):
    return {key(s) for s in [plan["slug"], plan["subject"], *plan.get("aliases", [])] if s}


def candidates(spool):
    today = datetime.now(ZoneInfo("Europe/London")).date().isoformat()
    batch = BATCHES / (today + ".json")
    generated = spool.parent / "autonomous" / batch.name
    entries = []
    for path in (generated, batch):
        if path.exists():
            entries.extend(json.loads(path.read_text()))
    used = {key(s) for s in HISTORY}
    for previous in sorted(BATCHES.glob("*.json")):
        if previous.stem < today:
            for item in json.loads(previous.read_text()):
                used.update(identities(item))
    for path in spool.glob("*/script.json"):
        if (path.parent / "checks.json").exists():
            used.update(identities(json.loads(path.read_text())))
    selected = {}
    for item in entries:
        ids = identities(item)
        if repeated(ids, used) or not item.get("trends") or len(item.get("scenes", [])) != 10:
            continue
        if not all(s.get("kind") in ("year","metric","paper") and s.get("value") and
                   s["value"].casefold() in (s["answer"] + " " + s["title"]).casefold()
                   for s in item["scenes"]):
            continue
        selected[item["slug"]] = item
        used.update(ids)
    return selected
