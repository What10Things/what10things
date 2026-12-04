from types import SimpleNamespace
import unittest

from check_transcript import differences


class TranscriptTests(unittest.TestCase):
    def test_timecoded_word_and_normalised_apostrophe(self):
        cues = [[0.1, 2, 0, "It’s the middle."]]
        heard = [SimpleNamespace(word=word, start=t, end=t + .2) for t, word in
                 ((.1, " It's"), (.4, " the"), (.8, " metal."))]
        self.assertEqual(differences(cues, heard),
                         [{"kind": "replace", "start_s": .8, "end_s": 1.,
                           "expected": "middle", "heard": "metal"}])

    def test_missing_speech_uses_cue_bounds(self):
        self.assertEqual(differences([[2., 1.5, 0, "Look up"]], []),
                         [{"kind": "delete", "start_s": 2., "end_s": 3.5,
                           "expected": "look up", "heard": ""}])


if __name__ == "__main__":
    unittest.main()
