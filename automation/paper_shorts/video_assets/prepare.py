"""Prepare local editing assets for one video job. Run with --help for inputs."""
import argparse
import math
import os
from pathlib import Path
import subprocess
import tempfile


def prepare(args):
    source = args.source.resolve(strict=True)
    output = args.output.resolve()
    suffix = ".srt" if args.operation == "transcribe" else ".mp4"
    if output.suffix.lower() != suffix or source == output:
        raise ValueError(f"Choose a distinct {suffix} output file")
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        target = Path(temp) / ("result" + suffix)
        command = ["ffmpeg", "-nostdin", "-v", "error"]
        if args.operation == "transcribe":
            model = args.model.resolve(strict=True)
            speech = Path(temp) / "speech.wav"
            subprocess.run(command + ["-i", str(source), "-vn", "-ar", "16000", "-ac", "1",
                                      "-c:a", "pcm_s16le", str(speech)], check=True)
            subprocess.run(["whisper-cli", "-m", str(model), "-f", str(speech), "-l", "en",
                            "-t", "2", "-osrt", "-of", str(target.with_suffix(""))], check=True)
        else:
            if not all(map(math.isfinite, (args.start, args.duration))) or args.start < 0 or args.duration <= 0:
                raise ValueError("Provide a nonnegative start and a positive duration in seconds")
            filters = ("scale=720:1280:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                       "pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1")
            subprocess.run(command + ["-ss", str(args.start), "-i", str(source), "-t", str(args.duration),
                                      "-vf", filters, "-map", "0:v:0", "-map", "0:a:0", "-c:v", "libx264",
                                      "-threads", "2", "-pix_fmt", "yuv420p", "-c:a", "aac",
                                      "-movflags", "+faststart", str(target)], check=True)
            frames = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(target)], text=True)
            if int(frames.strip()) < 1:
                raise ValueError("Excerpt contains no frames")
        if not target.stat().st_size:
            raise ValueError("Empty media output")
        os.replace(target, output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="operation", required=True)
    clip = commands.add_parser("excerpt", help="render a vertical excerpt from a local video with sound")
    clip.add_argument("--start", required=True, type=float)
    clip.add_argument("--duration", required=True, type=float)
    captions = commands.add_parser("transcribe", help="create English subtitles using local whisper.cpp")
    captions.add_argument("--model", required=True, type=Path)
    for command in (clip, captions):
        command.add_argument("source", type=Path)
        command.add_argument("output", type=Path)
    prepare(parser.parse_args())
