from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest

from test_publish import ArtifactGitHub
import publish


class ReviewedShortTests(unittest.TestCase):
    def test_new_work_uses_reviewed_short_and_recovers_cache_safely(self):
        files = {"episode.mp4": b"full", "timing.json": b"{}", "short.mp4": b"cut",
                 "short.edit.json": b'{"selected_pairs":[0,2]}'}
        decision = {"master_sha256": sha256(b"full").hexdigest(), "short_sha256": sha256(b"cut").hexdigest()}
        item = {"run_id": 7, "head_sha": "a" * 40, "slug": "pitch"}
        git = ArtifactGitHub(7, files)
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            publish.extract_artifact(git, item, folder, decision)
            self.assertEqual((folder / "episode.mp4").read_bytes(), b"cut")
            self.assertEqual((folder / "master.mp4").read_bytes(), b"full")
            self.assertEqual(json.loads((folder / "episode.edit.json").read_text()), {"selected_pairs": [0, 2]})
            publish.extract_artifact(git, item, folder, decision)
            self.assertEqual(git.downloads, 1)
            (folder / "episode.mp4").write_bytes(b"other")
            publish.extract_artifact(git, item, folder, decision)
            self.assertEqual(git.downloads, 2)
            self.assertEqual((folder / "episode.mp4").read_bytes(), b"cut")
            (folder / "episode.edit.json").write_text("{}")
            git.files = {**files, "short.mp4": b"other"}
            with self.assertRaisesRegex(ValueError, "differs"):
                publish.extract_artifact(git, item, folder, decision)
            self.assertFalse((folder / "source.json").exists())


if __name__ == "__main__":
    unittest.main()
