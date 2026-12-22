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
    channel = os.environ.get('BUFFER_TIKTOK_CHANNEL_ID')
    episode = json.loads((Path(os.environ['RUNNER_TEMP']) / 'popup-subject.json').read_text())
    only_short = list(episode.get('due_epoch') or {}) == ['youtube']
    if not only_short and channel != '6b0b52da8541f09ecbda429f':
        raise ValueError('Expected What10Things TikTok channel')
    tmp = Path(os.environ['RUNNER_TEMP'])
    source = tmp / 'popup-post-media' / 'episode.mp4'
    state = Path(os.environ.get('XDG_DATA_HOME') or Path.home() / '.local/share')
    folder = state / 'what10things-popups' / 'published' / slug
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / 'posting.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        receipt = folder / 'buffer.json'
        if only_short:
            sys.path.insert(0, '/opt/mainbuyer-automation/brain/w10_delivery')
            from runner import release, release_one
            release(Path(__file__).resolve().parents[2], source.parent, episode, slug, {})
            return
        if receipt.exists():
            refresh(folder)
            result = json.loads(receipt.read_text())
        else:
            streams = json.loads(subprocess.check_output([
                'ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(source)
            ]))['streams']
            from production.december_trial import trial_limits
            low,high=trial_limits(episode)
            for codec in ['h264', 'aac']:
                if not any(s['codec_name'] == codec and low <= float(s['duration']) <= high for s in streams):
                    raise ValueError(f'Missing {low}–{high} second {codec} stream')
            episode = json.loads((tmp / 'popup-subject.json').read_text())
            plan = episode_plan(episode, slug)
            shutil.copyfile(source, folder / 'episode.mp4')
            london = ZoneInfo('Europe/London')
            now = datetime.now(london)
            day = now.date().isoformat()
            if 'due_epoch' in episode:
                sys.path.insert(0, '/opt/mainbuyer-automation/brain/w10_delivery')
                from runner import publication_day
                day = publication_day(episode, slug, now)
            elif episode.get('publication_date') != day:
                raise ValueError('Only today’s London episode can be submitted')
            slot = folder.parent / (day + '.json')
            with (folder.parent / 'daily.lock').open('a') as daily_lock:
                fcntl.flock(daily_lock, fcntl.LOCK_EX)
                if 'due_epoch' in episode:
                    slots = episode['due_epoch']
                    if not isinstance(slots, dict) or not slots or set(slots) - {'tiktok','youtube'}:
                        raise ValueError('Invalid platform selection')
                    sys.path.insert(0, '/opt/mainbuyer-automation/brain/w10_delivery')
                    from runner import release, release_one, slot as check_slot
                    for service in slots:
                        check_slot(service, day, slots)
                    if 'tiktok' in slots:
                        if slot.exists() and json.loads(slot.read_text())['slug'] == slug:
                            raise ValueError('Reconcile legacy reservation')
                        destination = folder.parent / (day + '.tiktok.' + str(slots['tiktok']) + '.json')
                        if destination.exists() and json.loads(destination.read_text())['slug'] != slug:
                            raise ValueError('TikTok slot reserved')
                        save(destination, {'slug': slug})
                    release(Path(__file__).resolve().parents[2], source.parent, episode, slug, plan)
                    return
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
        episode = json.loads((directory / 'episode.json').read_text())
        plan = episode_plan(episode, directory.name)
        if (episode.get('publication_date') in ('2026-12-22','2026-12-23','2026-12-24')
                and directory.name.startswith('darts-')):
            import re
            body = episode['trial_darts_description'].strip()
            if not re.fullmatch(r'Darts — Why [^?]+\?\s*🎯\s*.+\?\s*', body, re.S) or '#' in body:
                raise ValueError('Invalid trial darts copy')
            text = body + ' #Darts #WorldDartsChampionship #PDC #DartsTok #What10Things'
            if plan.get('media_credits'):
                text += '\n\n' + plan['media_credits']
            if len(text)>2200 or text.count('#')!=5:
                raise ValueError('Check complete trial caption and credits')
            print(text)
        else:
            print(caption(plan))
    else:
        main()
