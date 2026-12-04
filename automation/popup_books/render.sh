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
state="${XDG_DATA_HOME:-$HOME/.local/share}/what10things-popups"
mkdir -p "$state/models"
if [[ ! -x "$state/venv/bin/python" ]]; then python3 -m venv "$state/venv"; fi
"$state/venv/bin/python" -m pip install --disable-pip-version-check -q 'piper-tts==1.8.0'
download() {
  local name="$1" suffix="$2" hash="$3" target="$state/models/$1.onnx$2"
  if [[ -f "$target" ]] && echo "$hash  $target" | sha256sum -c --status; then return; fi
  local stage
  stage=$(mktemp "$state/models/download.XXXXXX")
  curl --fail --silent --show-error --location --retry 3 --max-time 240 "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_GB/$name/medium/en_GB-$name-medium.onnx$suffix?download=true" -o "$stage"
  echo "$hash  $stage" | sha256sum -c --status
  mv "$stage" "$target"
}
download northern_english_male '' 41199d55776c142c151e018cf77bea80ca5f01b7b834f81cd781df5b751bf2fb
download northern_english_male .json 0159d481609238e47e31114496d004b86d7b49d1f95a81adfb6e5ff758d99013
download alba '' 1f9da809b6da1ef4190bb5dd6cce4f4af803274539e9cf9e0693085150bac3d7
download alba .json ed4b1f015a8aae5eb26d4bdeed7b712c660f5698a0dd954aa6df9c8be60b900b
npm ci --no-fund --no-audit
"$state/venv/bin/python" voices.py "episodes/$episode/episode.json" "$state/models"
python3 production/archive_media.py prepare "episodes/$episode" --output "$PWD/.archive-$episode"
node book.mjs "$episode"
ffmpeg -nostdin -v error -xerror -i episode.mp4 -f null -
ffprobe -v error -show_entries stream=codec_name,duration,width,height -of json episode.mp4 > probe.json
python3 - "$episode" <<'PY'
import json, sys
from pathlib import Path
size = (1080, 1920) if (Path('episodes') / sys.argv[1] / 'direction.json').is_file() else (720, 1280)
streams=json.load(open("probe.json"))["streams"]
assert any(s["codec_name"]=="h264" and (s["width"],s["height"])==size and 240 <= float(s["duration"]) <= 300 for s in streams)
assert any(s["codec_name"]=="aac" and 240 <= float(s["duration"]) <= 300 for s in streams)
print(json.dumps(streams))
PY
sha256sum episode.mp4

python3 production/review_video.py episode.mp4 --edition tiktok --timing timing.json --out quality/master
