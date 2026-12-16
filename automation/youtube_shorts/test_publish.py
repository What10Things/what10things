"""Regression coverage for producer artifact cache provenance."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish


class ArchiveReceiptTests(unittest.TestCase):
    def test_only_confirmed_historic_failure_is_a_warning(self):
        original = dict(source_key="backfill:6b0b57e25e276ead9fdc923a",
                        post_id="6b15fc6dae5ec0475a7e32dc", status="delivery_failed")
        self.assertTrue(publish.acknowledged_archive_failure(original))
        for changes in (dict(post_id="another"), dict(source_key="popup:today"),
                        dict(status="confirm_remote"), dict(error="refresh failed")):
            self.assertFalse(publish.acknowledged_archive_failure({**original, **changes}))


class ArtifactGitHub:
    def __init__(self, run_id, files, *, interrupt=False):
        self.run_id = run_id
        self.files = files
        self.interrupt = interrupt
        self.requests = 0
        self.downloads = 0

    def request(self, url):
        self.requests += 1
        expected = publish.API + f"/actions/runs/{self.run_id}/artifacts?per_page=100"
        if url != expected:
            raise AssertionError(f"Unexpected request: {url}")
        return {"artifacts": [{"id": 500 + self.run_id,
                "name": f"what10things-popup-book-{self.run_id}", "expired": False,
                "archive_download_url": publish.API + f"/actions/artifacts/{500 + self.run_id}/zip"}]}

    def download(self, url, target, *, authenticated=False):
        self.downloads += 1
        if not authenticated:
            raise AssertionError("The verified artifact must be authenticated")
        if self.interrupt:
            raise RuntimeError("Interrupted before extraction")
        with zipfile.ZipFile(target, "w") as archive:
            for filename, data in self.files.items():
                archive.writestr(filename, data)


class ArtifactCacheTests(unittest.TestCase):
    def item(self, run_id, head_sha):
        return {"run_id": run_id, "head_sha": head_sha, "slug": "cache-test"}

    def test_new_run_replaces_old_master_and_drops_old_timing(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            old = ArtifactGitHub(1, {"episode.mp4": b"old master", "timing.json": b'{"duration": 10}'})
            publish.extract_artifact(old, self.item(1, "a" * 40), folder)
            new = ArtifactGitHub(2, {"nested/episode.mp4": b"new master"})
            result = publish.extract_artifact(new, self.item(2, "b" * 40), folder)
            self.assertEqual(result.read_bytes(), b"new master")
            self.assertFalse((folder / "timing.json").exists())
            provenance = json.loads((folder / "source.json").read_text())
            self.assertEqual((provenance["run_id"], provenance["head_sha"]), (2, "b" * 40))
            self.assertIsNone(provenance["timing_sha256"])
            self.assertEqual(new.downloads, 1)

    def test_matching_valid_cache_avoids_download_but_tampered_timing_does_not(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            item = self.item(1, "a" * 40)
            github = ArtifactGitHub(1, {"episode.mp4": b"master", "timing.json": b'{"duration": 10}'})
            publish.extract_artifact(github, item, folder)
            publish.extract_artifact(github, item, folder)
            self.assertEqual((github.requests, github.downloads), (1, 1))
            (folder / "timing.json").write_text('{"duration": 20}')
            publish.extract_artifact(github, item, folder)
            self.assertEqual(github.downloads, 2)
            self.assertEqual((folder / "timing.json").read_bytes(), b'{"duration": 10}')

    def test_interrupted_replacement_cannot_reuse_stale_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary)
            old = ArtifactGitHub(1, {"episode.mp4": b"old master", "timing.json": b'{"duration": 10}'})
            publish.extract_artifact(old, self.item(1, "a" * 40), folder)
            item = self.item(2, "b" * 40)
            with self.assertRaises(RuntimeError):
                publish.extract_artifact(ArtifactGitHub(2, {}, interrupt=True), item, folder)
            self.assertFalse((folder / "source.json").exists())
            self.assertFalse((folder / "timing.json").exists())
            self.assertTrue((folder / "master.mp4").exists())
            retry = ArtifactGitHub(2, {"episode.mp4": b"new master", "timing.json": b'{"duration": 11}'})
            publish.extract_artifact(retry, item, folder)
            self.assertEqual(retry.downloads, 1)
            self.assertEqual((folder / "master.mp4").read_bytes(), b"new master")
            self.assertEqual(json.loads((folder / "source.json").read_text())["run_id"], 2)


if __name__ == "__main__":
    unittest.main()
