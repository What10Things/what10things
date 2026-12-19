"""Reserve approved editions under the publisher's existing exclusive daily lock."""
import json
import re
from datetime import datetime
from zoneinfo import ZoneInfo

def reserve(root, episode, slug, now, hashes):
    day = episode['publication_date']
    if now.tzinfo is None or now.astimezone(ZoneInfo('Europe/London')).date().isoformat() != day or day < '2026-12-19':
        raise ValueError('Wrong London day')
    series = episode['series_id']
    slot = episode['release_slot']
    if not all(re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*', x) for x in (series,slug)):
        raise ValueError('Invalid release identity')
    if not re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d', slot):
        raise ValueError('Invalid time')
    due = datetime.fromisoformat(day+'T'+slot).replace(tzinfo=ZoneInfo('Europe/London'))
    if due.hour < 6 or now.timestamp() >= due.timestamp():
        raise ValueError('Missed slot or overnight dump')
    if len(set(hashes.values())) != 2 or set(hashes) != {'youtube','tiktok'} or not all(re.fullmatch('[a-f0-9]{64}',h) for h in hashes.values()):
        raise ValueError('Two distinct reviewed digests required')
    key = day+':'+series+':'+slug
    entry = dict(slug=slug,series=series,due=int(due.timestamp()),hashes=hashes,
                 editions={service:key+':'+service for service in hashes})
    if (root/slug/'buffer.json').exists() or (root/slug/'handoff.json').exists():
        raise ValueError('Reconcile prior handoff')
    for path in root.glob('*.json'):
        if not re.fullmatch(r'\d{4}-\d\d-\d\d(?:\..+)?\.json',path.name): continue
        old=json.loads(path.read_text())
        if old['slug']==slug or set(old.get('hashes',{}).values()) & set(hashes.values()):
            raise ValueError('Reconcile previous identity or media')
        if path.name.startswith(day):
            if 'due' not in old or old.get('series')==series or abs(old['due']-entry['due'])<900:
                raise ValueError('Unknown legacy time, series or slot conflict')
    with (root/(day+'.'+slot.replace(':','')+'.json')).open('x') as f:
        json.dump(entry,f,sort_keys=True)
    return entry
