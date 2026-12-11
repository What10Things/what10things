"""Render frame-accurate native spreads and caption pages from the assembled speech score."""

import argparse
import json
import math
import subprocess
import textwrap
import wave
from pathlib import Path

from PIL import ImageDraw
from spread import DARK, GOLD, LIGHT, TEAL, RUST, font, plate, tx, thumbnail

FPS = 20


def caption_pages(line):
    # Keep common short phrases and proper names together whenever possible.
    phrases = [
        "Quarter Quell",
        "Suzanne Collins",
        "David Hume",
        "Francis Lawrence",
        "Maysilee Donner",
        "Haymitch Abernathy",
        "Mckenna Grace",
        "President Snow",
        "Ralph Fiennes",
        "Plutarch Heavensbee",
        "Jesse Plemons",
        "Elle Fanning",
        "Effie Trinket",
        "Joseph Zada",
        "twenty-four",
        "Sunrise on the Reaping",
    ]
    for phrase in phrases:
        line = line.replace(phrase, phrase.replace(" ", "~"))
    chunks = textwrap.wrap(
        line, width=64, break_long_words=False, break_on_hyphens=False
    )
    if len(chunks) > 1 and len(chunks[-1].split()) < 3:
        prev = chunks[-2].split()
        if len(prev) >= 5:
            chunks[-2] = " ".join(prev[:-3])
            chunks[-1] = " ".join(prev[-3:]) + " " + chunks[-1]
    return [s.replace("~", " ") for s in chunks]


def paint(ch, idx, line, caption, t, role):
    im = plate(ch, idx, line, t)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(
        (72, 904, 1848, 1034), radius=13, fill="#122d2b", outline="#698478", width=2
    )
    d.rounded_rectangle(
        (98, 925, 108, 1014), radius=4, fill=GOLD if role == 0 else "#72b9ad"
    )
    tx(d, 140, 973, caption, 44, LIGHT, "sans")
    return im


def render(out):
    cues = json.loads((out / "aligned.json").read_text())
    with wave.open(str(out / "regular.wav"), "rb") as r:
        duration = r.getnframes() / r.getframerate()
    thumbnail().save(out / "thumbnail.png")
    frames = out / "frames"
    frames.mkdir(exist_ok=True)
    events = {}
    chapter = 0
    for c in cues:
        if chapter != c["chapter"]:
            chapter = c["chapter"]
            idx = 0
        else:
            idx += 1
        line = c["line"]
        pages = caption_pages(line)
        lengths = [len(x.split()) for x in pages]
        total = sum(lengths)
        local = 0
        page_times = []
        for s, l in zip(pages, lengths):
            page_times.append((c["word_starts"][local], s))
            local += l
        triggers = {
            (1, 2): "Open",
            (1, 10): "Now",
            (2, 3): "slide",
            (3, 4): "become",
            (4, 4): "Join",
            (5, 3): "close-up.",
            (5, 5): "back",
            (7, 7): "arrow",
            (9, 3): "open.",
        }
        trigger = triggers.get((chapter, idx))
        moving = trigger is not None
        if moving:
            word_idx = line.split().index(trigger)
            action_time = c["word_starts"][word_idx]
            if (chapter, idx) in {(1, 2), (4, 4)}:
                action_time += 0.03
        else:
            action_time = 0
        changes = {round(at, 5) for at, _ in page_times}
        if moving:
            changes.update(
                action_time + i / FPS
                for i in range(12)
                if action_time + i / FPS < c["duration"]
            )
        for at in sorted(changes):
            page = next(s for p, s in reversed(page_times) if p <= at + 0.00001)
            frame = max(0, round((c["start"] + at) * FPS))
            t = max(0, min(1, (at - action_time) / 0.50)) if moving else 1
            events[frame] = (chapter, idx, line, page, t, c["role"])
    first = min(events)
    events[0] = events.pop(first)
    ticks = sorted(events)
    concat = out / "frames.ffconcat"
    with concat.open("w") as f:
        f.write("ffconcat version 1.0\n")
        for i, start in enumerate(ticks):
            im = paint(*events[start])
            p = frames / f"{i:05d}.jpg"
            im.save(p, quality=94, subsampling=0)
            n = ticks[i + 1] if i + 1 < len(ticks) else math.ceil(duration * FPS)
            f.write(
                f"file '{p.resolve()}'\noption framerate {FPS}\nduration {(n-start)/FPS:.5f}\n"
            )
        f.write(f"file '{p.resolve()}'\noption framerate {FPS}\n")
    # Preserve the actual soundtrack duration. No time stretching, music, or added tail.
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat),
            "-i",
            str(out / "regular.wav"),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-vf",
            f"fps={FPS},format=yuv420p",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            "-threads",
            "5",
            "-af",
            "loudnorm=I=-16:TP=-2:LRA=9",
            "-ar",
            "48000",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
            "-movflags",
            "+faststart",
            "-t",
            str(duration),
            str(out / "regular.mp4"),
        ],
        check=True,
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("score", type=Path)
    render(ap.parse_args().score)
