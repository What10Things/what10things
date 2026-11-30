"""Publish the finished book once, preserving a receipt across reruns."""
import fcntl
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'paper_shorts'))
from release import refresh, submit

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
                if not any(s['codec_name'] == codec and float(s['duration']) >= 61 for s in streams):
                    raise ValueError(f'Missing 61-second {codec} stream')
            episode = json.loads((tmp / 'popup-subject.json').read_text())
            subject = ' '.join(episode['title'])
            plan = dict(slug=slug, subject=subject, hook=episode['dialogue'][0][0],
                        search_phrase=episode['trend']['query'], hashtags=episode.get('hashtags', []),
                        scenes=[{'answer': ' '.join(lines)} for lines in episode['dialogue'][1::2]])
            shutil.copyfile(source, folder / 'episode.mp4')
            result = submit(folder, plan, channel, immediate=os.environ.get('POST_NOW') == 'true')
        print(json.dumps(result))
        if result.get('status') not in {'queued', 'sent'} or not result.get('post_id'):
            raise ValueError('Reconcile the Buffer receipt before another submission')

if __name__ == '__main__':
    main()
