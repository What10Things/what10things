import unittest

import numpy as np

from directed_audio import DELIVERY_LENGTH, RATE, effect_samples, mix_foley, pause_seconds, validate_design


class ActionSoundTests(unittest.TestCase):
    def setUp(self):
        self.line = "The wheels turn."
        self.cue = {"line": self.line, "effect": "rail", "offset_seconds": .15, "action": "Wheel begins to turn"}
        self.episode = {"dialogue": [["Watch this."], [self.line]], "sound_design": {"version": 1, "cues": [self.cue]}}

    def test_foley_stays_inside_spoken_line_and_is_repeatable(self):
        design = validate_design(self.episode)
        timestamps = [[0, 1, 0, "Watch this."], [1.1, .34, 1, self.line]]
        first = np.zeros(RATE * 3)
        receipt = mix_foley(first, design, None, timestamps)
        self.assertAlmostEqual(receipt[0]["at"], 1.25, places=4)
        self.assertAlmostEqual(receipt[0]["duration"], .19, places=4)
        self.assertFalse(first[:round(1.25 * RATE)].any())
        self.assertFalse(first[round(1.44 * RATE):].any())
        self.assertGreater(np.max(np.abs(first)), 200)
        second = np.zeros_like(first)
        mix_foley(second, design, None, timestamps)
        np.testing.assert_array_equal(first, second)

    def test_delivery_uses_known_native_synthesis_profiles(self):
        self.assertNotIn("delivery", validate_design(self.episode))
        self.episode["sound_design"]["delivery"] = "measured"
        self.assertEqual(validate_design(self.episode)["delivery"], "measured")
        self.assertGreater(DELIVERY_LENGTH["measured"], DELIVERY_LENGTH["conversational"])
        self.episode["sound_design"]["delivery"] = "stretched"
        with self.assertRaisesRegex(ValueError, "delivery"):
            validate_design(self.episode)

    def test_question_and_release_spacing(self):
        self.assertGreater(pause_seconds("Is that it?", False), pause_seconds("Look,", False))
        self.assertGreater(pause_seconds("It splits.", True), pause_seconds("It splits.", False))

    def test_ambiguous_and_mistimed_actions_fail(self):
        self.episode["dialogue"][0].append(self.line)
        with self.assertRaisesRegex(ValueError, "exactly one"):
            validate_design(self.episode)
        self.episode["dialogue"][0].pop()
        with self.assertRaisesRegex(ValueError, "outside spoken line"):
            mix_foley(np.zeros(RATE), validate_design(self.episode), None, [[0, .1, 0, self.line]])

    def test_no_foley_is_a_valid_editorial_choice(self):
        self.episode["sound_design"]["cues"] = []
        target = np.zeros(RATE)
        self.assertEqual(mix_foley(target, validate_design(self.episode), None, []), [])
        self.assertFalse(target.any())

    def test_effects_have_headroom(self):
        for effect in ("click", "thud", "chime", "splash", "rustle", "rail", "cadence"):
            samples = effect_samples(effect, np.random.default_rng(43))
            self.assertLessEqual(np.max(np.abs(samples)), 1351)


if __name__ == "__main__":
    unittest.main()
