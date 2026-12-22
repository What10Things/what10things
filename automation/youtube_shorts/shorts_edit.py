"""Create a complete-question-and-answer Shorts cut from an existing video.

No narration is sped up or cut in the middle of a sentence. The full opening
question/answer and final question/answer are always retained. An episode can
specify ``youtube_short.pair_indices`` (zero based) for an editorially chosen
cut. Without that field, whole middle pairs are admitted in source order when
they fit. This is a structural fallback, not a substitute for script editing.

The timing JSON is the ORIGINAL ``popup_books/voices.py`` output. Keep it with
the rendered MP4; synthesising the narration again is not a timing substitute.
Already-short portrait/square H.264/AAC videos are copied without re-encoding.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from typing import Any


class EditError(ValueError):
    """The input cannot safely produce the requested Short."""


def _number(value: Any) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise EditError("Timing values must be finite numbers") from exc
    if not math.isfinite(number):
        raise EditError("Timing values must be finite numbers")
    return number


def probe_media(path: Path) -> dict[str, Any]:
    value = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)
    ], text=True))
    video = next((s for s in value["streams"] if s.get("codec_type") == "video"), None)
    audio = next((s for s in value["streams"] if s.get("codec_type") == "audio"), None)
    if not video or not audio:
        raise EditError("A video stream and an audio stream are both required")
    if video["width"] > video["height"]:
        raise EditError("Shorts must be portrait or square; landscape input needs its own composition")
    if video["codec_name"] != "h264" or audio["codec_name"] != "aac":
        raise EditError("Expected the verified H.264/AAC publishing master")
    duration = max(_number(value["format"]["duration"]),
                   _number(video.get("duration", 0)), _number(audio.get("duration", 0)))
    if duration <= 0:
        raise EditError("Video duration must be positive")
    return {"duration": duration, "width": video["width"], "height": video["height"],
            "video_duration": _number(video.get("duration", duration)),
            "audio_duration": _number(audio.get("duration", duration)),
            "video_codec": video["codec_name"], "audio_codec": audio["codec_name"],
            "frame_rate": video["avg_frame_rate"] if video.get("avg_frame_rate") not in (None, "0/0", "0/1")
                          else video["r_frame_rate"]}


def plan_edit(episode: dict[str, Any], timing: dict[str, Any], source_duration: float,
              max_duration: float = 175.0, pair_indices: list[int] | None = None) -> dict[str, Any]:
    """Plan source-time ranges. Pair 0 is turns 0+1, pair 1 is turns 2+3, etc."""
    source_duration = _number(source_duration)
    max_duration = _number(max_duration)
    if not 0 < max_duration < 180:
        raise EditError("Use a positive duration budget below 180 seconds")
    dialogue = episode.get("dialogue")
    turns = timing.get("turns")
    if not isinstance(dialogue, list) or len(dialogue) < 4 or len(dialogue) % 2:
        raise EditError("Expected an even number of complete question-and-answer turns")
    if not isinstance(turns, list) or len(turns) != len(dialogue):
        raise EditError("Original turn timings must match the episode dialogue")
    previous_end = 0.0
    validated = []
    for index, (turn, words) in enumerate(zip(turns, dialogue)):
        if not isinstance(words, list) or not words or not all(isinstance(s, str) and s.strip() for s in words):
            raise EditError(f"Dialogue turn {index} is empty or malformed")
        if not isinstance(turn, (list, tuple)) or len(turn) != 2:
            raise EditError(f"Timing turn {index} is malformed")
        start, end = map(_number, turn)
        if start < previous_end or end <= start or end > source_duration + 0.05:
            raise EditError(f"Timing turn {index} is out of order or outside the source video")
        validated.append((start, end))
        previous_end = end
    if "duration" in timing and abs(_number(timing["duration"]) - source_duration) > 0.25:
        raise EditError("Timing duration does not match this video; use its original timing.json")
    # Normal books finish with a short breath/outro. A larger discrepancy is a
    # different video or missing dialogue, and must never be silently accepted.
    if source_duration - validated[-1][1] > 3:
        raise EditError("Final dialogue is too far from the end of this source video")
    count = len(validated) // 2
    pairs = []
    for index in range(count):
        start = 0.0 if index == 0 else validated[index * 2][0]
        end = validated[(index + 1) * 2][0] if index + 1 < count else source_duration
        pairs.append({"pair": index, "start": start, "end": end})
    configured = episode.get("youtube_short", {})
    if not isinstance(configured, dict):
        raise EditError("youtube_short must be an object")
    supplied = pair_indices if pair_indices is not None else configured.get("pair_indices")
    method = "editorial_pairs" if supplied is not None else "whole_pair_fallback"
    if supplied is not None:
        if (not isinstance(supplied, list) or not supplied
                or any(type(i) is not int for i in supplied)
                or supplied != sorted(set(supplied))
                or supplied[0] != 0 or supplied[-1] != count - 1
                or any(i < 0 or i >= count for i in supplied)):
            raise EditError("pair_indices must be unique, in source order, and include first and final pairs")
        selected = list(supplied)
    else:
        selected = [0, count - 1]
        for index in range(1, count - 1):
            trial = sorted(selected + [index])
            if sum(pairs[i]["end"] - pairs[i]["start"] for i in trial) <= max_duration - 0.08:
                selected = trial
    duration = sum(pairs[i]["end"] - pairs[i]["start"] for i in selected)
    if duration > max_duration - 0.08:
        raise EditError("Complete selected Q&A pairs exceed the duration budget; author a shorter editorial cut")
    segments: list[dict[str, Any]] = []
    for index in selected:
        pair = pairs[index]
        if segments and abs(segments[-1]["end"] - pair["start"]) < 0.000001:
            segments[-1]["end"] = pair["end"]
            segments[-1]["pairs"].append(index)
        else:
            segments.append({"start": pair["start"], "end": pair["end"], "pairs": [index]})
    return {"schema_version": 1, "method": method, "selected_pairs": selected,
            "source_duration": source_duration, "max_duration": max_duration,
            "planned_duration": duration, "segments": segments,
            "retained_dialogue": [dialogue[i] for pair in selected for i in (pair * 2, pair * 2 + 1)]}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def export_short(source: Path | str, output: Path | str, *, episode: dict[str, Any] | None = None,
                 timing: dict[str, Any] | None = None, max_duration: float = 175.0,
                 pair_indices: list[int] | None = None) -> dict[str, Any]:
    """Write the video and ``<output>.edit.json`` receipt, returning that receipt."""
    source, output = Path(source), Path(output)
    if source.resolve() == output.resolve():
        raise EditError("The Shorts output must not overwrite the TikTok master")
    if not 0 < max_duration < 180:
        raise EditError("Use a positive duration budget below 180 seconds")
    media = probe_media(source)
    source_digest = sha256(source)
    if media["duration"] <= max_duration:
        retained=None
        if episode and episode.get("publication_date") in ("2026-12-22","2026-12-23","2026-12-24"):
            turns=episode["dialogue"]
            retained=list(range(len(turns)//2))
            if not retained or len(turns)%2 or episode["youtube_short"]["pair_indices"]!=retained or pair_indices not in (None,retained):
                raise EditError("The unchanged trial Short must retain every complete pair")
        plan = {"schema_version": 1, "method": "unchanged_short", "selected_pairs": retained,
                "source_duration": media["duration"], "max_duration": max_duration,
                "planned_duration": media["duration"],
                "segments": [{"start": 0.0, "end": media["duration"], "pairs": None}]}
        if retained is not None:
            # The daily critique verifies the first retained question against the hook.
            plan["retained_dialogue"] = turns
    else:
        if episode is None or timing is None:
            raise EditError("Long videos require the source episode and original turn timings")
        expected_digest = timing.get("provenance", {}).get("source_sha256")
        if expected_digest and expected_digest != source_digest:
            raise EditError("Source video hash does not match the original timing evidence")
        plan = plan_edit(episode, timing, media["duration"], max_duration, pair_indices)
    output.parent.mkdir(parents=True, exist_ok=True)
    handle, temporary = tempfile.mkstemp(prefix=".shorts-", suffix=".mp4", dir=output.parent)
    os.close(handle)
    stage = Path(temporary)
    try:
        if plan["method"] == "unchanged_short":
            shutil.copyfile(source, stage)
        else:
            # Keep one video path. Splitting full-size decoded frames among trim
            # branches lets concat buffer entire later shots on a small runner.
            # Remove source-time gaps from PTS so fractional-frame edits remain
            # aligned to the same sample-accurate audio cuts across every join.
            selections, gaps, audio_filters, audio_labels = [], [], [], []
            previous_end = 0.0
            for index, segment in enumerate(plan["segments"]):
                start, end = segment["start"], segment["end"]
                selections.append(f"gte(t,{start:.9f})*lt(t,{end:.9f})")
                if start > previous_end:
                    gaps.append(f"{start - previous_end:.9f}*gte(T,{start:.9f})")
                previous_end = end
                audio_filters.append(f"[0:a:0]atrim=start={start:.9f}:end={end:.9f},"
                                     f"asetpts=PTS-STARTPTS[a{index}]")
                audio_labels.append(f"[a{index}]")
            offset = "+".join(gaps) or "0"
            video = f"[0:v:0]select='{'+'.join(selections)}',setpts='PTS-({offset})/TB'[vout]"
            audio = "".join(audio_labels) + f"concat=n={len(audio_labels)}:v=0:a=1[aout]"
            filters = [video, *audio_filters, audio]
            subprocess.run([
                "ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
                "-threads", "2", "-i", str(source),
                "-filter_complex_threads", "1", "-filter_complex", ";".join(filters),
                "-map", "[vout]", "-map", "[aout]", "-map_metadata", "0", "-c:v", "libx264",
                "-threads", "2", "-r:v", media["frame_rate"], "-vsync", "cfr", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-movflags", "+faststart", str(stage)
            ], check=True)
        rendered = probe_media(stage)
        if rendered["duration"] > max_duration:
            raise EditError("Encoded output exceeds the Shorts duration budget")
        if abs(rendered["video_duration"] - rendered["audio_duration"]) > 0.2:
            raise EditError("Encoded video and audio durations differ by more than 0.2 seconds")
        if abs(rendered["duration"] - plan["planned_duration"]) > 0.25:
            raise EditError("Encoded duration does not match the complete-pair edit")
        # Decode the finished file once to catch corrupt frames or audio before
        # its receipt becomes eligible for publication.
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-threads", "2", "-i", str(stage),
                        "-f", "null", "-"], check=True)
        receipt = {**plan, "source_sha256": source_digest, "output_sha256": sha256(stage),
                   "source_file": str(source), "output_file": str(output), "media": rendered}
        os.replace(stage, output)
        receipt_path = output.with_suffix(".edit.json")
        receipt_tmp = receipt_path.with_suffix(".json.tmp")
        receipt_tmp.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
        os.replace(receipt_tmp, receipt_path)
        return receipt
    finally:
        stage.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--episode", type=Path)
    parser.add_argument("--timing", type=Path)
    parser.add_argument("--max-duration", type=float, default=175.0)
    parser.add_argument("--pairs", help="Zero-based complete Q&A pair indices, e.g. 0,3,5")
    args = parser.parse_args()
    episode = json.loads(args.episode.read_text()) if args.episode else None
    timing = json.loads(args.timing.read_text()) if args.timing else None
    pairs = [int(value) for value in args.pairs.split(",")] if args.pairs else None
    print(json.dumps(export_short(args.input, args.output, episode=episode, timing=timing,
                                  max_duration=args.max_duration, pair_indices=pairs)))


if __name__ == "__main__":
    main()
