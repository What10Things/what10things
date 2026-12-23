"""Exercise the paid-audio handoff with local test signals and no generation calls."""
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
import wave

import numpy as np

from elevenlabs_takes import RATE, mix, request_key


class NarrationHandoffTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.take_dir = self.root / "narration" / "takes"
        self.take_dir.mkdir(parents=True)
        self.spec = self.root / "episode.json"
        self.cast = self.root / "cast.json"
        self.manifest = self.root / "narration" / "manifest.json"
        lines = [["Look up.", "Where did it go?"], ["Follow the trail."]]
        self.spec.write_text(json.dumps({"dialogue": lines, "sound_design": {"version": 1,
            "cues": [{"line": lines[1][0], "effect": "click", "action": "Trail appears"}]}}))
        self.cast.write_text(json.dumps({"provider": "ElevenLabs", "model": "fixture", "settings": {},
            "voices": {"questioner": "voice-a", "explainer": "voice-b"}, "audition_evidence": "test fixture"}))
        self.turns = []
        for index, phrases in enumerate(lines):
            buffer = io.BytesIO()
            with wave.open(buffer, "wb") as out:
                out.setparams((1, 2, RATE, 0, "NONE", ""))
                signal = np.sin(2 * np.pi * (100 + index * 100) * np.arange(RATE) / RATE)
                out.writeframes((signal * 400).astype("<i2").tobytes())
            data = buffer.getvalue()
            digest = hashlib.sha256(data).hexdigest()
            (self.take_dir / digest).write_bytes(data)
            voice = ("voice-a", "voice-b")[index]
            self.turns.append({"audio_sha256": digest, "model_id": "fixture", "voice_id": voice,
                               "generation_id": f"fixture-{index}",
                               "request_key": request_key(" ".join(phrases), "fixture", voice, {}),
                               "phrases": [{"text": text, "start_s": k * .5, "end_s": k * .5 + .45}
                                           for k, text in enumerate(phrases)]})
        self.write_manifest()

    def write_manifest(self):
        self.manifest.write_text(json.dumps({"provider": "ElevenLabs", "turns": self.turns}))

    def test_measured_cues_and_reproducible_mix(self):
        mix(self.spec, self.cast, self.root)
        timing = json.loads((self.root / "timing.json").read_text())
        self.assertEqual(timing["sound_design"]["takes"][1]["voice_id"], "voice-b")
        self.assertAlmostEqual(timing["cues"][1][0], .54, places=4)
        self.assertAlmostEqual(timing["sound_design"]["effects"][0]["at"], timing["cues"][2][0], places=4)
        first = (self.root / "mix.wav").read_bytes()
        mix(self.spec, self.cast, self.root)
        self.assertEqual(first, (self.root / "mix.wav").read_bytes())

    def test_reply_pause_preserves_both_recordings_and_tail(self):
        self.turns[0]["reply_pause_s"] = .16
        self.write_manifest()
        mix(self.spec, self.cast, self.root)
        t = json.loads((self.root / "timing.json").read_text())
        self.assertAlmostEqual(t["turns"][1][0], 1.20, places=4)
        self.assertAlmostEqual(t["duration"], 2.79, places=4)
        for index, value in [(0, 0), (0, True), (0, .25), (1, .16)]:
            self.turns[index]["reply_pause_s"] = value
            self.write_manifest()
            with self.assertRaisesRegex(ValueError, "reply pause"):
                mix(self.spec, self.cast, self.root)
            self.turns[index].pop("reply_pause_s")

    def test_quiet_tail_must_be_silent_and_leave_cues_intact(self):
        for index, ms in [(0, 20), (0, True), (0, 101), (1, 1)]:
            self.turns[index]["quiet_tail_ms"] = ms
            self.write_manifest()
            with self.assertRaisesRegex(ValueError, "quiet tail"):
                mix(self.spec, self.cast, self.root)
            self.turns[index].pop("quiet_tail_ms")
        turn = self.turns[0]
        data = (self.take_dir / turn["audio_sha256"]).read_bytes()
        data = data[:-RATE//3] + bytes(RATE//3)
        turn["audio_sha256"] = hashlib.sha256(data).hexdigest()
        (self.take_dir / turn["audio_sha256"]).write_bytes(data)
        turn["quiet_tail_ms"] = 40
        self.write_manifest()
        mix(self.spec, self.cast, self.root)
        clock = json.loads((self.root / "timing.json").read_text())
        self.assertAlmostEqual(clock["turns"][0][1], 1, places=4)
        turn["quiet_tail_ms"] = 90
        self.write_manifest()
        with self.assertRaisesRegex(ValueError, "boundary"):
            mix(self.spec, self.cast, self.root)

    def test_changed_script_and_changed_audio_hold(self):
        key = self.turns[0]["request_key"]
        self.turns[0]["request_key"] = "stale"
        self.write_manifest()
        with self.assertRaisesRegex(ValueError, "differs from the script"):
            mix(self.spec, self.cast, self.root)
        self.turns[0]["request_key"] = key
        self.write_manifest()
        (self.take_dir / self.turns[0]["audio_sha256"]).write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "audio changed"):
            mix(self.spec, self.cast, self.root)

    def test_invalid_alignment_and_missing_cast_hold(self):
        self.turns[0]["phrases"][1]["start_s"] = .1
        self.write_manifest()
        with self.assertRaisesRegex(ValueError, "boundary"):
            mix(self.spec, self.cast, self.root)
        self.cast.unlink()
        with self.assertRaisesRegex(ValueError, "narration held"):
            mix(self.spec, self.cast, self.root)
