"""Publish the finished book once, preserving a receipt across reruns."""
from datetime import datetime, time
from zoneinfo import ZoneInfo
import fcntl
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'paper_shorts'))
from release import refresh, save, submit
from production.archive_media import archive_credits

def episode_plan(episode, slug):
    credits = [archive_credits(episode), episode.get('bank_credits', {}).get('tiktok', '')]
    return dict(slug=slug, subject=' '.join(episode['title']), hook=episode['dialogue'][0][0],
                media_credits='\n'.join(filter(None, credits)), search_phrase=episode['trend']['query'],
                hashtags=episode.get('hashtags', []),
                scenes=[{'answer': ' '.join(lines)} for lines in episode['dialogue'][1::2]])

def main():
    slug = os.environ['BOOK_SLUG']
    channel = os.environ['BUFFER_TIKTOK_CHANNEL_ID']
    if channel != '6b0b52da8541f09ecbda429f':
        raise ValueError('Expected What10Things TikTok channel')
    tmp = Path(os.environ['RUNNER_TEMP'])
    source = tmp / 'popup-post-media' / 'episode.mp4'
    state = Path(os.environ.get('XDG_DATA_HOME') or Path.home() / '.local/share')
    folder = state / 'what10things-popups' / 'published' / slug
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / 'posting.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        receipt = folder / 'buffer.json'
        if receipt.exists():
            refresh(folder)
            result = json.loads(receipt.read_text())
        else:
            streams = json.loads(subprocess.check_output([
                'ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(source)
            ]))['streams']
            for codec in ['h264', 'aac']:
                if not any(s['codec_name'] == codec and 240 <= float(s['duration']) <= 300 for s in streams):
                    raise ValueError(f'Missing 240–300 second {codec} stream')
            episode = json.loads((tmp / 'popup-subject.json').read_text())
            plan = episode_plan(episode, slug)
            london = ZoneInfo('Europe/London')
            now = datetime.now(london)
            day = now.date().isoformat()
            if episode.get('publication_date') != day:
                raise ValueError('Only today’s London episode can be submitted')
            slot = folder.parent / (day + '.json')
            with (folder.parent / 'daily.lock').open('a') as daily_lock:
                fcntl.flock(daily_lock, fcntl.LOCK_EX)
                if 'release_slot' in episode or 'series_id' in episode:
                    # Slot-specific releases never enter legacy date handling.
                    import hashlib
                    from release_slots import reserve
                    sys.path.insert(0, '/opt/mainbuyer-automation/brain/w10_delivery')
                    from runner import release as deliver_reviewed_pair
                    import inspect
                    if 'due_epoch' not in inspect.signature(deliver_reviewed_pair).parameters:
                        raise ValueError('Installed delivery does not support explicit slots')
                    root = Path(__file__).resolve().parents[2]
                    directory = root / 'automation' / 'popup_books' / 'episodes' / slug
                    approval = json.loads((directory / 'approval.json').read_text())
                    if approval.get('decision') != 'release' or json.loads((directory / 'episode.json').read_text()) != episode:
                        raise ValueError('Release inputs do not match reviewed episode')
                    hashes = {}
                    for service, name, key in [('tiktok','episode.mp4','master_sha256'),('youtube','short.mp4','short_sha256')]:
                        hashes[service] = hashlib.sha256((source.parent / name).read_bytes()).hexdigest()
                        if hashes[service] != approval[key]:
                            raise ValueError('Wrong reviewed edition')
                    reservation = reserve(folder.parent, episode, slug, now, hashes)
                    shutil.copyfile(source, folder / 'episode.mp4')
                    deliver_reviewed_pair(root, source.parent, episode, slug, plan, due_epoch=reservation['due'])
                    return
                if any(folder.parent.glob(day + '.[0-9][0-9][0-9][0-9].json')):
                    raise ValueError('Reconcile explicit reservations before legacy release')
                shutil.copyfile(source, folder / 'episode.mp4')
                hour = 18
                # One authorised second film. Keep the primary reservation intact.
                if day == '2026-12-17' and slug == 'how-leaves-breathe':
                    if not slot.exists() or json.loads(slot.read_text()) != {'slug': 'darts-impossible-169'}:
                        raise ValueError('Missing primary TikTok slot')
                    first = json.loads((folder.parent / 'darts-impossible-169' / 'buffer.json').read_text())
                    if not (first.get('post_id') and first.get('channel') == channel
                            and first.get('status') in {'queued', 'sent'}
                            and first.get('remote_status') in {'scheduled', 'sending', 'sent'}
                            and (first.get('due_at') or '').startswith(day + 'T18:00:')):
                        raise ValueError('Reconcile the first TikTok before the second reservation')
                    slot = folder.parent / (day + '.leaf.json')
                    hour = 20
                    if now.hour >= hour:
                        raise ValueError('The one-time second slot has closed')
                if slot.exists() and json.loads(slot.read_text())['slug'] != slug:
                    raise ValueError('Another episode already holds today’s TikTok slot')
                save(slot, {'slug': slug})
                due = datetime.combine(now.date(), time(hour), london)
                if day >= '2026-12-19':
                    sys.path.insert(0, '/opt/mainbuyer-automation/brain/w10_delivery')
                    from runner import release as deliver_reviewed_pair
                    deliver_reviewed_pair(Path(__file__).resolve().parents[2], source.parent, episode, slug, plan)
                    return
                result = submit(folder, plan, channel, immediate=now >= due,
                                due_at=due.isoformat() if now < due else None)
        print(json.dumps(result))
        if result.get('status') not in {'queued', 'sent'} or not result.get('post_id'):
            raise ValueError('Reconcile the Buffer receipt before another submission')

if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--preview-caption':
        from release import caption
        directory = Path(sys.argv[2])
        print(caption(episode_plan(json.loads((directory / 'episode.json').read_text()), directory.name)))
    else:
        main()
