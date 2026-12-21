#!/usr/bin/env python3
"""Inspect an encoded episode on CPU and collect evidence for editorial review."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def run(args, **kwargs):
    result = subprocess.run(args, capture_output=True, text=True, **kwargs)
    if result.returncode:
        raise RuntimeError(f"{args[0]} failed: {result.stderr.strip()[-1600:]}")
    return result


def number(value, default=None):
    try:
        parsed = float(value)
        return parsed if math.isfinite(parsed) else default
    except (TypeError, ValueError):
        return default


def file_hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def issue(report, level, code, message, start=None, end=None):
    item = {"level": level, "code": code, "message": message}
    if start is not None:
        item.update(start_s=round(start, 3), end_s=round(end, 3))
    report["findings"].append(item)


def streams(report, path, edition, limits=(240,300)):
    info = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format",
                           "-of", "json", str(path)]).stdout)
    tracks = info["streams"]
    video = next((s for s in tracks if s["codec_type"] == "video"
                  and not s.get("disposition", {}).get("attached_pic")), None)
    audio = next((s for s in tracks if s["codec_type"] == "audio"), None)
    if not video or not audio:
        issue(report, "error", "missing_track", "A video track and an audio track are required.")
        return None
    total = number(info["format"].get("duration"))
    durations = [number(s.get("duration")) for s in (video, audio)]
    if not total or not all(durations):
        issue(report, "error", "unknown_duration", "An encoded MP4 track has no measured duration.")
        return None
    width, height = video["width"], video["height"]
    report["streams"] = {"video_codec": video["codec_name"], "audio_codec": audio["codec_name"],
                         "width": width, "height": height, "frame_rate": video["avg_frame_rate"],
                         "duration_s": total, "video_duration_s": durations[0],
                         "audio_duration_s": durations[1]}
    if video["codec_name"] != "h264" or audio["codec_name"] != "aac":
        issue(report, "error", "codec", "Expected H.264 video and AAC audio.")
    if abs(width / height - 9 / 16) > .005:
        issue(report, "error", "canvas", "Expected a 9:16 portrait picture.")
    if edition != "preview" and (width < 720 or height < 1280):
        issue(report, "error", "resolution", "The release canvas is smaller than 720 x 1280.")
    if edition == "tiktok" and not all(limits[0] <= d <= limits[1] for d in [total, *durations]):
        issue(report, "error", "runtime", f"TikTok must measure {limits[0]} through {limits[1]} seconds.")
    if edition == "shorts" and not all(61 <= d < 180 for d in [total, *durations]):
        issue(report, "error", "runtime", "Shorts must measure at least 61 and under 180 seconds.")
    if abs(durations[0] - durations[1]) > .5:
        issue(report, "error", "track_length", "Picture and sound lengths differ by over half a second.")
    return video["index"], audio["index"], min(durations)


def intervals(log, prefix, duration):
    """FFmpeg does not emit a freeze_end when a hold reaches EOF."""
    matches = re.finditer(re.escape(prefix) + r"(start|end)\s*[:=]\s*([-+.\d]+)", log)
    start = None
    for hit in matches:
        value = min(duration, max(0., float(hit[2])))
        if hit[1] == "start":
            start = value
        elif start is not None:
            yield start, max(start, value)
            start = None
    if start is not None:
        yield start, duration


def scan(report, path, video_idx, audio_idx, duration):
    # Scan the image above subtitles for holds so changing text does not hide a still.
    # Black detection covers the whole image. Downsampling keeps ARM CPU use bounded.
    vf = ("fps=6,scale=216:-2,blackdetect=d=0.8:pix_th=0.05:pic_th=0.98,"
          "crop=iw:trunc(ih*0.74/2)*2:0:0,freezedetect=n=-54dB:d=6")
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-xerror", "-threads", "2",
           "-i", str(path), "-map", f"0:{video_idx}", "-map", f"0:{audio_idx}",
           "-filter_threads", "1", "-vf", vf, "-af",
           "silencedetect=n=-50dB:d=2,ebur128=peak=true:framelog=verbose",
           "-threads", "1", "-f", "null", "-"]
    log = run(cmd).stderr
    labels = [
        ("black_", "black_interval", "Near-black picture. Check the transition and any intentional fade."),
        ("silence_", "quiet_interval", "Sound stays below -50 dB. Check the audible pause in context."),
        ("lavfi.freezedetect.freeze_", "held_art", "The upper picture is nearly still for six seconds or more. Check what the viewer is learning during this hold."),
    ]
    for prefix, code, message in labels:
        for start, end in intervals(log, prefix, duration):
            catastrophic = code in {"black_interval", "quiet_interval"} and end - start >= .95 * duration
            issue(report, "error" if catastrophic else "review", code, message, start, end)
    loudness = re.findall(r"Integrated loudness:\s+I:\s*([-\d.]+) LUFS", log)
    peak = re.findall(r"True peak:\s+Peak:\s*([-\d.]+) dBFS", log)
    report["audio"] = {"integrated_lufs": number(loudness[-1]) if loudness else None,
                       "true_peak_dbtp": number(peak[-1]) if peak else None}
    integrated, peak = report["audio"].values()
    if integrated is not None and (integrated < -24 or integrated > -11):
        issue(report, "review", "mix_level", "The measured programme level is far from the renderer’s -16 LUFS mix target. Listen on a phone.")
    if peak is not None and peak > -0.2:
        issue(report, "review", "peak_headroom", "The decoded audio has little true-peak headroom. Check the loudest effects and consonants.")


def pacing(report, duration, timing):
    cues = timing.get("cues", [])
    if not cues:
        return
    words = sum(len(c[3].split()) for c in cues)
    rate = 60 * words / duration
    report["pacing"] = {"script_words": words, "programme_words_per_minute": round(rate, 1)}
    if rate > 180 and duration >= 60:
        issue(report, "review", "narration_density",
              "The script averages over 180 words per programme minute, including pauses. Check that viewers can read captions and see each explanation.")


def samples(duration, timing):
    last = max(0., duration - .5)
    positions = [0, 1, 3, duration * .22, duration * .5, duration * .66,
                 max(0, duration - 10), max(0, duration - 4), last]
    labels = ["Frame one", "Opening", "First clue", "Develop", "Midpoint", "Evidence",
              "Payoff", "Resolution", "Last frame sample"]
    cues = timing.get("cues", [])
    turns = timing.get("turns", [])
    if len(turns) >= 4:
        # Sample inside the second speaker’s first answer and the final spoken answer.
        positions[2] = max(positions[1], turns[1][0] + .4)
        positions[6] = turns[-1][0] + min(1., (turns[-1][1] - turns[-1][0]) / 2)
        positions[7] = (turns[-1][0] + turns[-1][1]) / 2
    if cues:
        positions[7] = cues[-1][0] + cues[-1][1] / 2
    result = []
    for label, when in zip(labels, positions):
        t = min(last, max(0., when))
        cue = next((c for c in cues if c[0] <= t < c[0] + c[1]), None)
        result.append({"label": label, "seek_s": round(t, 3),
                       "spoken_cue": cue[3] if cue is not None else None})
    return result


def make_sheet(path, destination, frames, video_idx):
    with tempfile.TemporaryDirectory() as temp:
        for i, frame in enumerate(frames):
            label = f"{frame['label']}   {frame['seek_s']:.2f}s"
            vf = ("scale=240:426:force_original_aspect_ratio=decrease,"
                  "pad=240:456:(ow-iw)/2:0:color=0x14202a,"
                  f"drawtext=text='{label}':fontsize=13:fontcolor=white:x=8:y=434")
            run(["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-threads", "2",
                 "-ss", str(frame["seek_s"]), "-i", str(path), "-map", f"0:{video_idx}",
                 "-filter_threads", "1", "-vf", vf, "-frames:v", "1", "-threads", "1",
                 "-y", str(Path(temp) / f"frame-{i}.png")])
        run(["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-i", str(Path(temp) / "frame-%d.png"),
             "-filter_threads", "1", "-vf", "tile=3x3:padding=5:margin=5:color=0x263844",
             "-frames:v", "1", "-threads", "1", "-q:v", "2", "-y", str(destination)])


REVIEW = [
    "Watch and listen to the first five seconds on a phone. Write the specific puzzle and name what visibly changes when the line is spoken.",
    "Check at least one middle demonstration against its spoken cue and source. Does the viewer see the action, scale or obstacle being explained?",
    "Play the ending with sound. Describe the evidence that resolves the opening question before the invitation to comment.",
    "Inspect captions, contrast and interface clearance at final size, voice continuity, pacing, music or effects masking, and each timed finding. Record the exact time and fix before signing off.",
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episode",type=Path)
    parser.add_argument("video", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--edition", choices=["preview", "tiktok", "shorts"], required=True)
    parser.add_argument("--timing", type=Path, help="Optional timing.json for this exact edition.")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    sheet = args.out / "contact-sheet.jpg"
    sheet.unlink(missing_ok=True)
    report = {"schema": 1, "edition": args.edition, "file": args.video.name,
              "findings": [], "editorial_review": REVIEW}
    status = 0
    try:
        report["sha256"] = file_hash(args.video)
        limits=(240,300)
        if args.episode:
            from december_trial import trial_limits
            limits=trial_limits(json.loads(args.episode.read_text()))
        tracks = streams(report, args.video, args.edition, limits)
        if tracks:
            video, audio, duration = tracks
            timing = json.loads(args.timing.read_text()) if args.timing else {}
            if timing and abs(float(timing["duration"]) - duration) > .6:
                raise ValueError("Timing data must belong to this encoded edition.")
            scan(report, args.video, video, audio, duration)
            pacing(report, duration, timing)
            report["samples"] = samples(duration, timing)
            make_sheet(args.video, sheet, report["samples"], video)
            report["contact_sheet"] = sheet.name
        status = int(any(item["level"] == "error" for item in report["findings"]))
    except (OSError, ValueError, IndexError, KeyError, TypeError, RuntimeError) as exc:
        issue(report, "error", "inspection_failed", str(exc))
        status = 2
    report["technical_pass"] = status == 0
    (args.out / "review.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(f"{args.edition}: technical_pass={report['technical_pass']} · {len(report['findings'])} findings · {args.out / 'review.json'}")
    return status


if __name__ == "__main__":
    sys.exit(main())
