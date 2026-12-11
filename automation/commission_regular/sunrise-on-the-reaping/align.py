"""Locate caption starts and intra-line demonstrations in the actual waveform."""

import argparse
from difflib import SequenceMatcher
import json
from pathlib import Path
import re

import subprocess
import numpy as np
from faster_whisper import WhisperModel


def normal(word):
    return re.sub(r"[^a-z0-9]", "", word.lower())


def align(out, model_dir):
    model = WhisperModel(
        str(model_dir),
        local_files_only=True,
        device="cpu",
        compute_type="int8",
        cpu_threads=2,
    )
    cues = json.loads((out / "regular-timing.json").read_text())
    pcm = subprocess.check_output(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-i",
            str(out / "regular.wav"),
            "-ar",
            "16000",
            "-ac",
            "1",
            "-f",
            "f32le",
            "-",
        ]
    )
    segments, _ = model.transcribe(
        np.frombuffer(pcm, dtype="<f4"),
        language="en",
        beam_size=3,
        word_timestamps=True,
        condition_on_previous_text=False,
    )
    words = [w for seg in segments for w in seg.words]
    for c in cues:
        expected = c["line"].split()
        local = [
            w
            for w in words
            if c["start"] - 0.12
            <= (w.start + w.end) / 2
            < c["start"] + c["duration"] + 0.12
        ]
        matcher = SequenceMatcher(
            None,
            [normal(w) for w in expected],
            [normal(w.word) for w in local],
            autojunk=False,
        )
        anchors = {0: 0, len(expected): c["duration"]}
        for a, b, n in matcher.get_matching_blocks():
            for j in range(n):
                if a + j:
                    anchors[a + j] = min(
                        c["duration"], max(0, local[b + j].start - c["start"])
                    )
        # Fill words the independent recogniser paraphrased between measured neighbours.
        ordered = sorted(anchors)
        times = []
        for left, right in zip(ordered, ordered[1:]):
            start, end = anchors[left], anchors[right]
            for i in range(left, right):
                times.append(start + (end - start) * (i - left) / (right - left))
        c["word_starts"] = times
        c["matched_alignment_words"] = len(anchors) - 2
    (out / "aligned.json").write_text(json.dumps(cues, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("score", type=Path)
    ap.add_argument("whisper_model", type=Path)
    args = ap.parse_args()
    align(args.score, args.whisper_model)
