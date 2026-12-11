"""Validate the one-time regular edition and bind its score, source files and thumbnail."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from PIL import Image

HERE = Path(__file__).resolve().parent


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def verify(out):
    meta = json.loads((HERE / "packaging.json").read_text())
    film = out / "regular.mp4"
    probe = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                str(film),
            ]
        )
    )
    video, audio = probe["streams"]
    assert (
        video["codec_name"],
        video["width"],
        video["height"],
        video["display_aspect_ratio"],
    ) == ("h264", 1920, 1080, "16:9")
    assert audio["codec_name"] == "aac"
    durations = [float(s["duration"]) for s in [video, audio, probe["format"]]]
    assert all(480 <= s <= 600 for s in durations)
    assert max(durations) - min(durations) < 0.10
    assert Image.open(out / meta["thumbnail"]).size == (1280, 720)
    assert meta["type"] == "regularVideo" and meta["categoryId"] == "27"
    assert meta["bufferChannelId"] == "6b0b5a6c8541f09ecbda7e3a"
    credits = subprocess.check_output(
        ["node", "production/assets/bank/credits.mjs", *meta["visible_bank_ids"]],
        cwd=HERE.parents[1] / "popup_books",
        text=True,
    ).strip()
    caption = (HERE / meta["caption"]).read_text()
    assert credits in caption and "#Shorts" not in caption
    cues = json.loads((out / "regular-timing.json").read_text())
    aligned = json.loads((out / "aligned.json").read_text())
    assert all(
        c["line"] == a["line"] and c["start"] == a["start"]
        for c, a in zip(cues, aligned, strict=True)
    )
    chapters = []
    for chapter in meta["commission_pairs_in_order"]:
        group = [c for c in cues if c["chapter"] == chapter]
        assert set(c["role"] for c in group) == {0, 1}
        assert all(c["role"] <= d["role"] for c, d in zip(group, group[1:]))
        chapters.append(
            {
                "pair": chapter,
                "start_s": group[0]["start"],
                "last_word_end_s": group[-1]["start"] + group[-1]["duration"],
            }
        )
    receipt = {
        "sha256": sha256(film),
        "bytes": film.stat().st_size,
        "categoryId": meta["categoryId"],
        "video_seconds": durations[0],
        "audio_seconds": durations[1],
        "file_seconds": durations[2],
        "geometry": [video["width"], video["height"]],
        "fps": video["r_frame_rate"],
        "thumbnail_sha256": sha256(out / meta["thumbnail"]),
        "score": json.loads((out / "score-receipt.json").read_text()),
        "source_files": {
            p.name: sha256(p)
            for p in sorted(HERE.iterdir())
            if p.is_file() and p.name != "verified-regular.json"
        },
        "bank_credits": credits,
        "chapters": chapters,
        "cue_map_sha256": sha256(out / "regular-timing.json"),
        "caption_alignment_sha256": sha256(out / "aligned.json"),
        "cues": cues,
    }
    (out / "verified-regular.json").write_text(
        json.dumps(receipt, indent=2, ensure_ascii=False) + "\n"
    )
    print(film.name, receipt["sha256"], durations)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("score", type=Path)
    verify(ap.parse_args().score)
