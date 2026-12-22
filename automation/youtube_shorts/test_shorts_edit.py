"""Exercise the edit on real encoded media, checking pictures AND sound."""
from array import array
import importlib.util
import math
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

MODULE = Path(__file__).with_name("shorts_edit.py")
spec = importlib.util.spec_from_file_location("shorts_edit", MODULE)
edit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(edit)


class ShortsEditTest(unittest.TestCase):
    def test_whole_pair_content_survives_and_original_is_untouched(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source, output = root / "source.mp4", root / "short.mp4"
            command = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
            for colour, frequency in [("red", 440), ("green", 550), ("yellow", 660), ("blue", 880)]:
                command += ["-f", "lavfi", "-i", f"color=c={colour}:s=90x160:r=10:d=2",
                            "-f", "lavfi", "-i", f"sine=frequency={frequency}:sample_rate=48000:duration=2"]
            command += ["-filter_complex_threads", "1", "-filter_complex",
                        "[0:v][1:a][2:v][3:a][4:v][5:a][6:v][7:a]concat=n=4:v=1:a=1[v][a]",
                        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-threads", "1",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", str(source)]
            subprocess.run(command, check=True)
            original_hash = edit.sha256(source)
            dialogue = [[f"Complete sentence {i}."] for i in range(8)]
            episode = {"dialogue": dialogue, "youtube_short": {"pair_indices": [0, 3]}}
            timing = {"turns": [[i, i + .8] for i in range(8)], "duration": 8.0}
            receipt = edit.export_short(source, output, episode=episode, timing=timing, max_duration=4.5)
            self.assertEqual(receipt["selected_pairs"], [0, 3])
            self.assertEqual(receipt["retained_dialogue"], [dialogue[i] for i in [0, 1, 6, 7]])
            self.assertEqual(edit.sha256(source), original_hash)
            self.assertAlmostEqual(receipt["media"]["duration"], 4.0, delta=.1)
            with self.assertRaises(edit.EditError):
                edit.export_short(source, root / "wrong-source.mp4", episode=episode,
                                  timing={**timing, "provenance": {"source_sha256": "0" * 64}},
                                  max_duration=4.5)
            # The retained picture begins red and ends blue, with matching
            # 440 Hz and 880 Hz sound. This catches bad concat order and AV cuts.
            for when, component, frequency in [(0.5, 0, 440), (2.5, 2, 880)]:
                frame = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", str(when),
                    "-i", str(output), "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
                channels = [sum(frame[i::3]) / len(frame[i::3]) for i in range(3)]
                self.assertGreater(channels[component], 220)
                self.assertLess(max(v for i, v in enumerate(channels) if i != component), 20)
                pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", str(when), "-i", str(output),
                    "-t", "0.25", "-vn", "-ac", "1", "-ar", "48000", "-f", "s16le", "-"])
                samples = struct.unpack("<" + "h" * (len(pcm) // 2), pcm)
                positive_crossings = sum(a <= 0 < b for a, b in zip(samples, samples[1:]))
                self.assertAlmostEqual(positive_crossings / (len(samples) / 48000), frequency, delta=12)
            copied = root / "already-short.mp4"
            self.assertEqual(edit.export_short(source, copied, max_duration=9)["method"], "unchanged_short")
            self.assertEqual(edit.sha256(copied), original_hash)
            trial = {"publication_date": "2026-12-22", "dialogue": [["Q"],["A"],["Q2"],["A2"]],
                     "youtube_short": {"pair_indices": [0,1]}}
            receipt = edit.export_short(source, copied, episode=trial, max_duration=9)
            self.assertEqual(receipt["retained_dialogue"], trial["dialogue"])
            self.assertEqual(receipt["selected_pairs"], [0,1])
            self.assertEqual(receipt["output_sha256"], original_hash)
            with self.assertRaises(edit.EditError):
                edit.export_short(source, copied, episode=trial, max_duration=9, pair_indices=[0])
            trial["publication_date"] = "2026-12-25"
            self.assertNotIn("retained_dialogue", edit.export_short(source, copied, episode=trial, max_duration=9))

    def test_fractional_joins_preserve_frame_rate_and_spoken_time(self):
        # The gaps span fractional 24fps frames. Audio must join on its own
        # sample clock, and the output must keep the source's frame rate.
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source, output = root / "source.mp4", root / "short.mp4"
            subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y",
                "-f", "lavfi", "-i", "testsrc2=s=90x160:r=24:d=8.4",
                "-f", "lavfi", "-i", "aevalsrc=0.35*sin(2*PI*(180*t+21*t*t)):s=48000:d=8.4",
                "-c:v", "libx264", "-threads", "1", "-c:a", "aac", str(source)], check=True)
            episode = {"dialogue": [[f"Line {i}"] for i in range(14)], "youtube_short": {"pair_indices": [0, 2, 4, 6]}}
            timing = {"turns": [[i * .6, i * .6 + .53] for i in range(14)], "duration": 8.4}
            receipt = edit.export_short(source, output, episode=episode, timing=timing, max_duration=5)
            self.assertEqual(receipt["media"]["frame_rate"], "24/1")
            def pcm(filename):
                raw = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", str(filename), "-vn",
                                              "-ac", "1", "-ar", "48000", "-f", "s16le", "-"])
                values = array("h")
                values.frombytes(raw)
                return values
            before, after = pcm(source), pcm(output)
            edit_start = 0
            for interval in receipt["segments"]:
                # Compare both ends of every retained section against the decoded
                # source chirp. A missing syllable or inserted silence shifts phase.
                length = interval["end"] - interval["start"]
                for inside in (.06, length - .14):
                    a = round(48000 * (interval["start"] + inside))
                    b = round(48000 * (edit_start + inside))
                    ref, got = before[a:a+2048], after[b:b+2048]
                    correlation = sum(x*y for x,y in zip(ref,got)) / math.sqrt(
                        sum(x*x for x in ref) * sum(y*y for y in got))
                    self.assertGreater(correlation, .99)
                edit_start += length

    def test_rejects_wrong_timing_and_removed_conclusion(self):
        episode = {"dialogue": [[f"Turn {i}."] for i in range(8)]}
        timing = {"turns": [[i, i + .8] for i in range(8)], "duration": 8}
        with self.assertRaises(edit.EditError):
            edit.plan_edit(episode, timing, 8, 4.5, [0, 1])
        with self.assertRaises(edit.EditError):
            edit.plan_edit(episode, timing, 15, 4.5, [0, 3])
        with self.assertRaises(edit.EditError):
            edit.plan_edit(episode, timing, 8, 3.5)


if __name__ == "__main__":
    unittest.main()
