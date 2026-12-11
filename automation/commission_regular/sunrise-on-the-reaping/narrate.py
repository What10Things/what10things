"""Compose the regular score using actual master line intervals and cached long-only speech."""

import argparse
import hashlib
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "popup_books"))
from production.directed_audio import (
    DELIVERY_LENGTH,
    RATE,
    VOICE_NAMES,
    pause_seconds,
    speech,
)

SHARED = (1, 2, 3, 4, 6, 8, 10)


def read_wav(path):
    with wave.open(str(path), "rb") as f:
        assert (
            f.getframerate() == RATE and f.getnchannels() == 1 and f.getsampwidth() == 2
        )
        return np.frombuffer(f.readframes(f.getnframes()), dtype="<i2")


def write_wav(path, samples):
    with wave.open(str(path), "wb") as f:
        f.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        f.writeframes(np.rint(samples).astype("<i2").tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("models", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--master", type=Path)
    ap.add_argument("--encoded-master", type=Path)
    ap.add_argument("--expected-sha256")
    ap.add_argument("--delivery", default="measured")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    extra = json.loads((HERE / "extra-dialogue.json").read_text())
    for name, digest in zip(
        VOICE_NAMES,
        (
            "41199d55776c142c151e018cf77bea80ca5f01b7b834f81cd781df5b751bf2fb",
            "1f9da809b6da1ef4190bb5dd6cce4f4af803274539e9cf9e0693085150bac3d7",
        ),
    ):
        if (
            hashlib.sha256((args.models / (name + ".onnx")).read_bytes()).hexdigest()
            != digest
        ):
            raise ValueError(f"Unrecognised Piper model for {name}")
    voices = {}

    def take(role, line):
        key = hashlib.sha256(
            json.dumps([VOICE_NAMES[role], args.delivery, line]).encode()
        ).hexdigest()
        path = args.out / (key + ".wav")
        if not path.exists():
            from piper import PiperVoice
            from piper.config import SynthesisConfig
            import onnxruntime as ort

            ort.disable_telemetry_events()
            if role not in voices:
                opts = ort.SessionOptions()
                opts.intra_op_num_threads = 2
                opts.inter_op_num_threads = 1
                ort.set_seed(43)
                model = args.models / (VOICE_NAMES[role] + ".onnx")
                voice = PiperVoice.load(model)
                voice.session = ort.InferenceSession(
                    str(model), sess_options=opts, providers=["CPUExecutionProvider"]
                )
                voices[role] = voice
            config = SynthesisConfig(
                length_scale=DELIVERY_LENGTH[args.delivery], volume=0.84
            )
            write_wav(path, speech(voices[role], config, line))
        return read_wav(path)

    extras = {}
    for key, turns in extra.items():
        number = int(key)
        groups = [(1, turns)] if number == 1 else enumerate(turns)
        extras[number] = [
            (role, line, take(role, line)) for role, group in groups for line in group
        ]
    print(
        "Long-only speech:",
        round(sum(len(s) / RATE for lines in extras.values() for _, _, s in lines), 2),
        flush=True,
    )
    if not args.master:
        return
    timing = json.loads((args.master / "timing.json").read_text())
    assert timing["sound_design"]["voices"] == list(VOICE_NAMES)
    assert timing["sound_design"]["delivery"] == args.delivery
    if args.encoded_master:
        actual = hashlib.sha256(args.encoded_master.read_bytes()).hexdigest()
        if actual != args.expected_sha256:
            raise ValueError("Master digest does not match the reviewed checkpoint")
        start = float(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-select_streams",
                    "a:0",
                    "-show_entries",
                    "stream=start_time",
                    "-of",
                    "csv=p=0",
                    str(args.encoded_master),
                ]
            )
        )
        if abs(start) > 0.001:
            raise ValueError(
                "Non-zero audio offset requires explicit review before reuse"
            )
        decoded = subprocess.check_output(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-i",
                str(args.encoded_master),
                "-map",
                "0:a:0",
                "-af",
                "aresample=22050:first_pts=0",
                "-ac",
                "1",
                "-f",
                "s16le",
                "-",
            ]
        )
        raw = np.frombuffer(decoded, dtype="<i2")
        if abs(len(raw) / RATE - timing["duration"]) > 0.12:
            raise ValueError("Decoded master and timing file disagree")
    else:
        raw = read_wav(args.master / "mix.wav")
    script = json.loads(
        (
            HERE.parents[1] / "popup_books" / "episodes" / HERE.name / "episode.json"
        ).read_text()
    )
    seq = []
    for number in range(1, 11):
        if number in SHARED:
            pair = SHARED.index(number)
            for turn in (pair * 2, pair * 2 + 1):
                start, end = timing["turns"][turn]
                cues = [c for c in timing["cues"] if start - 0.00001 <= c[0] < end]
                assert [c[3] for c in cues] == script["dialogue"][turn]
                for t, d, role, line in cues:
                    seq.append(
                        (
                            number,
                            role,
                            line,
                            raw[round(t * RATE) : round((t + d) * RATE)],
                            "master",
                        )
                    )
        for role, line, samples in extras.get(number, []):
            seq.append((number, role, line, samples, "regular"))

    # Match the supplemental voices to the same-role mastered dialogue.
    # Per-line 75th-percentile absolute amplitudes exclude punctuation gaps.
    def level(samples):
        return max(1.0, float(np.percentile(np.abs(samples.astype(np.float32)), 75)))

    gain = {}
    for role in (0, 1):
        shared = [level(s) for _, r, _, s, o in seq if r == role and o == "master"]
        extra_levels = [
            level(s) for _, r, _, s, o in seq if r == role and o == "regular"
        ]
        gain[role] = float(
            np.clip(np.median(shared) / np.median(extra_levels), 0.5, 2.0)
        )
    chunks = [np.zeros(round(0.04 * RATE), dtype="<i2")]
    pos = len(chunks[0])
    cues = []
    for i, (number, role, line, samples, origin) in enumerate(seq):
        cues.append(
            dict(
                start=pos / RATE,
                duration=len(samples) / RATE,
                chapter=number,
                role=role,
                line=line,
                origin=origin,
            )
        )
        turn_end = i + 1 == len(seq) or seq[i + 1][1] != role
        gap = np.zeros(round(pause_seconds(line, turn_end) * RATE), dtype="<i2")
        chunks.extend(
            [
                samples.astype(np.float32) * (gain[role] if origin == "regular" else 1),
                gap,
            ]
        )
        pos += len(samples) + len(gap)
    chunks.append(np.zeros(round(0.35 * RATE), dtype="<i2"))
    full = np.concatenate(chunks)
    attenuation = min(1.0, 32000 / np.max(np.abs(full)))
    write_wav(args.out / "regular.wav", full * attenuation)
    (args.out / "score-receipt.json").write_text(
        json.dumps(
            {
                "parent_master_sha256": args.expected_sha256,
                "regular_voice_gain": gain,
                "headroom_gain": float(attenuation),
                "voices": VOICE_NAMES,
                "provider": "Piper",
                "delivery": args.delivery,
                "shared_cues": sum(c["origin"] == "master" for c in cues),
                "regular_only_cues": sum(c["origin"] == "regular" for c in cues),
            },
            indent=2,
        )
    )
    (args.out / "regular-timing.json").write_text(
        json.dumps(cues, ensure_ascii=False, indent=2)
    )
    print("Regular duration", sum(map(len, chunks)) / RATE)


if __name__ == "__main__":
    main()
