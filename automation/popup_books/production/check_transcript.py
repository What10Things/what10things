#!/usr/bin/env python3
"""Compare a local, independent speech recognition pass with the intended voice cues."""
import argparse
from difflib import SequenceMatcher
import json
from pathlib import Path
import re
import subprocess
import sys

from review_video import file_hash


def tokens(text):
    return re.findall(r"[\w]+", text.casefold().replace("’", "").replace("'", ""))


def differences(cues, words):
    expected = [(token, cue[0], cue[0] + cue[1]) for cue in cues for token in tokens(cue[3])]
    observed = [(token, word.start, word.end) for word in words for token in tokens(word.word)]
    match = SequenceMatcher(a=[w[0] for w in expected], b=[w[0] for w in observed], autojunk=False)
    result = []
    for kind, a, b, c, d in match.get_opcodes():
        if kind == "equal":
            continue
        # Use ASR timestamps for heard audio; a missing phrase uses the synthesis cue bounds.
        changed = observed[c:d] or expected[a:b]
        result.append({"kind": kind, "start_s": round(changed[0][1], 3),
                       "end_s": round(changed[-1][2], 3),
                       "expected": " ".join(w[0] for w in expected[a:b]),
                       "heard": " ".join(w[0] for w in observed[c:d])})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--timing", required=True, type=Path, help="Voice timings for this exact edit")
    parser.add_argument("--model", required=True, type=Path, help="Existing local English CTranslate2 Whisper model")
    parser.add_argument("--out", required=True, type=Path, help="Output JSON path")
    args = parser.parse_args()
    if not (args.model / "model.bin").is_file():
        parser.error("A prepared local Whisper model directory is required.")
    import numpy as np
    from faster_whisper import WhisperModel
    timing = json.loads(args.timing.read_text())
    # Use the same FFmpeg decoder as release QA. No audio leaves the worker.
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(args.video),
                          "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "pipe:1"], capture_output=True, check=True).stdout
    samples = np.frombuffer(raw, dtype="<f4")
    if abs(len(samples) / 16000 - timing["duration"]) > .6:
        parser.error("Voice timing and decoded audio durations differ.")
    model = WhisperModel(str(args.model), device="cpu", compute_type="int8",
                         local_files_only=True, cpu_threads=2)
    segments, _ = model.transcribe(samples, language="en", beam_size=3,
                                   word_timestamps=True, condition_on_previous_text=False)
    words = [word for segment in segments for word in segment.words]
    mismatches = differences(timing["cues"], words)
    report = {"schema": 1, "sha256": file_hash(args.video), "model_sha256": file_hash(args.model / "model.bin"),
              "transcript": "".join(w.word for w in words).strip(),
              "differences": mismatches,
              "interpretation": "Review candidate differences against the recording. Recognition can mishear clear speech. Text agreement cannot establish expressive delivery."}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(mismatches)} candidate differences · {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
