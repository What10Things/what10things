#!/usr/bin/env bash
set -euo pipefail
episode="${1:?expected episode slug}"
[[ "$episode" =~ ^[a-z0-9][a-z0-9-]+$ && -f "episodes/$episode/episode.json" ]]
if [[ "${GITHUB_REF_NAME:-}" == production-review/* ]]; then
  [[ -f "episodes/$episode/direction.json" ]] || { echo 'A preview needs a cue-linked direction.json'; exit 1; }
  python3 - "$episode" <<'PYCODE'
import json, sys
from pathlib import Path
episode = json.loads((Path('episodes') / sys.argv[1] / 'episode.json').read_text())
if episode.get('sound_design', {}).get('version') != 1 or not episode.get('youtube_short', {}).get('pair_indices'):
    raise SystemExit('Author the sound cues and choose the complete Shorts pairs before preview')
PYCODE
fi
# Only a historical replay may enter the old synthesizer. Every production
# preview and every new episode consumes the producer's verified ElevenLabs audio.
case "$episode" in
  amoc-ocean-current|champions-league-eight-opponents|ensemble-freeze-forecast|geminids-radiant|\
london-christmas-lights|michael-caine-two-names|north-london-derby-goal-line|offside-from-a-throw-in|\
planet-x2|premier-league-table-tiebreak|rain-radar-virga|spurs-sliding-pitch|sunrise-on-the-reaping)
    historical=true ;;
  *) historical=false ;;
esac
if [[ "$historical" == true && "${GITHUB_REF_NAME:-}" != production-review/* && ! -f "episodes/$episode/narration/manifest.json" ]]; then
  bash production/legacy_voices.sh "$episode"
else
  if [[ ! -s production/narration-cast.json || ! -s "episodes/$episode/narration/manifest.json" ]]; then
    echo 'ElevenLabs narration held: the auditioned cast or saved episode takes are missing.' >&2
    exit 1
  fi
  state="${XDG_DATA_HOME:-$HOME/.local/share}/what10things-popups"
  mkdir -p "$state"
  if [[ ! -x "$state/venv/bin/python" ]]; then python3 -m venv "$state/venv"; fi
  if ! "$state/venv/bin/python" -c 'import numpy' 2>/dev/null; then
    "$state/venv/bin/python" -m pip install --disable-pip-version-check -q 'numpy>=1.24,<3'
  fi
  "$state/venv/bin/python" production/elevenlabs_takes.py "episodes/$episode/episode.json"
fi
npm ci --no-fund --no-audit
python3 production/archive_media.py prepare "episodes/$episode" --output "$PWD/.archive-$episode"
node book.mjs "$episode"
ffmpeg -nostdin -v error -xerror -i episode.mp4 -f null -
ffprobe -v error -show_entries stream=codec_name,duration,width,height -of json episode.mp4 > probe.json
python3 - "$episode" <<'PY'
import json, sys
from pathlib import Path
size = (1080, 1920) if (Path('episodes') / sys.argv[1] / 'direction.json').is_file() else (720, 1280)
from production.december_trial import verify_cue
low, high = verify_cue(json.loads((Path("episodes")/sys.argv[1]/"episode.json").read_text()),json.load(open("timing.json")))
streams=json.load(open("probe.json"))["streams"]
assert any(s["codec_name"]=="h264" and (s["width"],s["height"])==size and low <= float(s["duration"]) <= high for s in streams)
assert any(s["codec_name"]=="aac" and low <= float(s["duration"]) <= high for s in streams)
print(json.dumps(streams))
PY
sha256sum episode.mp4

python3 production/review_video.py episode.mp4 --edition tiktok --episode "episodes/$episode/episode.json" --timing timing.json --out quality/master
