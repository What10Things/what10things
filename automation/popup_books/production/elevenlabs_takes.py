"""Mix provider audio already purchased by the producer. This program is offline."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess

import numpy as np

try:
    from .directed_audio import RATE, finish_mix, pause_seconds, validate_design
except ImportError:  # Direct invocation by render.sh.
    from directed_audio import RATE, finish_mix, pause_seconds, validate_design


def request_key(text, model, voice, settings):
    request = {"text": text, "model": model, "voice": voice, "settings": settings}
    encoded = json.dumps(request, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def mix(episode_path, cast_path, output_dir):
    folder = episode_path.parent / "narration"
    manifest_path = folder / "manifest.json"
    if not manifest_path.is_file() or not cast_path.is_file():
        raise ValueError("ElevenLabs narration held: supply the auditioned cast and the episode's saved provider takes")
    cast = json.loads(cast_path.read_text())
    manifest = json.loads(manifest_path.read_text())
    episode = json.loads(episode_path.read_text())
    design = validate_design(episode)
    if (cast.get("provider") != "ElevenLabs" or not cast.get("model")
            or not isinstance(cast.get("settings"), dict)
            or not isinstance(cast.get("audition_evidence"), str) or not cast["audition_evidence"].strip()):
        raise ValueError("Expected a versioned ElevenLabs cast with the first listening audition recorded")
    voices = [cast["voices"][speaker] for speaker in ("questioner", "explainer")]
    if not all(isinstance(v, str) and v.strip() for v in voices) or voices[0] == voices[1]:
        raise ValueError("Expected two distinct ElevenLabs voice IDs")
    if manifest.get("provider") != "ElevenLabs" or len(manifest["turns"]) != len(episode["dialogue"]):
        raise ValueError("Every dialogue turn needs its ElevenLabs generation")
    position = round(.04 * RATE)
    chunks = [np.zeros(position, dtype=np.float32)]
    turns, cues, receipts = [], [], []
    for index, (lines, turn) in enumerate(zip(episode["dialogue"], manifest["turns"])):
        voice = voices[index % 2]
        spoken = " ".join(lines)
        original = turn.get("source_text", spoken)
        trim = turn.get("keep_prefix_s")
        if original != spoken or trim is not None:
            if (type(trim) not in (int, float) or not math.isfinite(trim) or trim <= 0
                    or not original.startswith(spoken + " ") or not spoken.endswith((".", "!", "?"))):
                raise ValueError("Editorial cut must retain a complete prefix of the receipt-bound turn")
        key = request_key(original, cast["model"], voice, cast["settings"])
        if (turn.get("request_key") != key or turn.get("voice_id") != voice or turn.get("model_id") != cast["model"]
                or not isinstance(turn.get("generation_id"), str) or not turn["generation_id"].strip()):
            raise ValueError(f"Turn {index} differs from the script, cast, settings or provider receipt")
        digest = turn["audio_sha256"]
        if not isinstance(digest, str) or not re.fullmatch("[a-f0-9]{64}", digest):
            raise ValueError(f"Invalid audio digest in turn {index}")
        audio = (folder / "takes" / digest).read_bytes()
        if hashlib.sha256(audio).hexdigest() != digest:
            raise ValueError(f"Provider audio changed for turn {index}")
        pcm = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-protocol_whitelist", "pipe",
                              "-i", "pipe:0", "-map", "0:a:0", "-f", "s16le", "-ar", str(RATE),
                              "-ac", "1", "pipe:1"], input=audio, stdout=subprocess.PIPE, check=True).stdout
        samples = np.frombuffer(pcm, dtype="<i2").astype(np.float32)
        if trim is not None:
            stop = round(trim * RATE)
            if stop >= len(samples) or stop < RATE // 50 or np.max(np.abs(samples[stop-RATE//50:stop])) > 500:
                raise ValueError("Expected a measured pause inside the source take")
            samples = samples[:stop]
        # Some provider MP3s have trailing near-zero PCM before our reply gap.
        # Only remove a measured, explicitly requested tail on intact interior
        # takes. Check every removed sample and leave 30 ms of quiet intact.
        if "quiet_tail_ms" in turn:
            ms = turn["quiet_tail_ms"]
            if (type(ms) is not int or not 1 <= ms <= 100 or trim is not None
                    or index == len(manifest["turns"]) - 1
                    or len(samples) <= round(RATE * (ms + 30) / 1000)
                    or np.max(np.abs(samples[-round(RATE * (ms + 30) / 1000):])) > 25):
                raise ValueError("Expected verified quiet tail before reply")
            samples = samples[:-round(RATE * ms / 1000)]
        if not samples.size or np.max(np.abs(samples)) <= 65:
            raise ValueError(f"Empty or silent provider audio for turn {index}")
        spans = turn["phrases"]
        if len(spans) != len(lines):
            raise ValueError(f"Missing measured phrase boundaries for turn {index}")
        previous_end = 0
        for line, span in zip(lines, spans):
            start, end = span["start_s"], span["end_s"]
            if (span["text"] != line or not all(type(t) in (int, float) and math.isfinite(t) for t in (start, end))
                    or not 0 <= previous_end <= start < end or round(end * RATE) > len(samples)):
                raise ValueError(f"Phrase or measured boundary differs from turn {index}: {line}")
            cues.append([position / RATE + start, end - start, index % 2, line])
            previous_end = end
        turns.append([position / RATE, (position + len(samples)) / RATE])
        standard = pause_seconds(lines[-1], True)
        pause = turn.get("reply_pause_s", standard)
        if (type(pause) not in (int, float) or not .14 <= pause <= standard
                or (index == len(manifest["turns"]) - 1 and pause != standard)):
            raise ValueError("Invalid reply pause")
        gap = np.zeros(round(pause * RATE), dtype=np.float32)
        chunks.extend((samples, gap))
        position += len(samples) + len(gap)
        receipts.append({k: turn[k] for k in ("generation_id", "request_key", "audio_sha256", "voice_id", "model_id")})
    metadata = {"provider": "ElevenLabs", "model": cast["model"], "voices": voices,
                "settings": cast["settings"], "audition_evidence": cast["audition_evidence"], "takes": receipts}
    finish_mix(episode, design, chunks, turns, cues, metadata, output_dir)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episode", type=Path)
    parser.add_argument("--cast", type=Path, default=Path(__file__).with_name("narration-cast.json"))
    parser.add_argument("--out", type=Path, default=Path.cwd())
    args = parser.parse_args()
    mix(args.episode, args.cast, args.out)
