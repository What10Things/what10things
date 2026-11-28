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
    return " ".join(re.findall(r"[a-z0-9]+", plain))


def identities(plan):
    return {key(s) for s in [plan["slug"], plan["subject"], *plan.get("aliases", [])] if s}


def candidates(spool):
    today = datetime.now(ZoneInfo("Europe/London")).date().isoformat()
    batch = BATCHES / (today + ".json")
    if not batch.exists():
        return {}
    entries = json.loads(batch.read_text())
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
        if ids & used or not item.get("trends") or len(item.get("scenes", [])) != 10:
            continue
        if not all(s.get("kind") in ("year","metric","paper") and s.get("value") and
                   s["value"].casefold() in (s["answer"] + " " + s["title"]).casefold()
                   for s in item["scenes"]):
            continue
        selected[item["slug"]] = item
        used.update(ids)
    return selected
