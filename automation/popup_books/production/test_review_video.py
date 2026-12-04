import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("review_video.py")


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg required")
class ReviewVideoTests(unittest.TestCase):
    def review(self, folder, video_filter, audio_filter, edition="preview"):
        path = folder / "test.mp4"
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "lavfi",
                        "-i", video_filter, "-f", "lavfi", "-i", audio_filter, "-t", "7",
                        "-pix_fmt", "yuv420p", "-c:v", "libx264", "-threads", "1",
                        "-c:a", "aac", str(path)], check=True)
        process = subprocess.run([sys.executable, str(SCRIPT), str(path), "--edition", edition,
                                  "--out", str(folder)], capture_output=True)
        return process.returncode, json.loads((folder / "review.json").read_text())

    def test_moving_with_audio(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            code, report = self.review(folder, "testsrc2=s=180x320:r=12", "sine=frequency=400")
            self.assertEqual(code, 0, report["findings"])
            self.assertTrue((folder / "contact-sheet.jpg").is_file())
            self.assertEqual(len(report["samples"]), 9)
            self.assertIsNotNone(report["audio"]["integrated_lufs"])
            self.assertIsNotNone(report["audio"]["true_peak_dbtp"])
            self.assertFalse(any(item["code"] == "held_art" for item in report["findings"]))

    def test_black_silent_and_short(self):
        with tempfile.TemporaryDirectory() as temp:
            _, report = self.review(Path(temp), "color=c=black:s=180x320:r=12",
                                    "anullsrc=r=44100:cl=mono", edition="shorts")
            self.assertFalse(report["technical_pass"])
            failures = {item["code"] for item in report["findings"] if item["level"] == "error"}
            self.assertLessEqual({"runtime", "black_interval", "quiet_interval"}, failures)
            hold = next(item for item in report["findings"] if item["code"] == "held_art")
            self.assertEqual(hold["end_s"], 7)

    def test_missing_file_records_failure(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            result = subprocess.run([sys.executable, str(SCRIPT), str(folder / "missing.mp4"),
                                     "--edition", "preview", "--out", str(folder)], capture_output=True)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(json.loads((folder / "review.json").read_text())["technical_pass"])


if __name__ == "__main__":
    unittest.main()
