"""Release must bind both inspected media files and the episode/rendering source."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

import release_review as release


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name) / "main"
        self.root.mkdir()
        git(self.root, "init", "-q")
        git(self.root, "config", "user.name", "Test")
        git(self.root, "config", "user.email", "test@example.invalid")
        self.slug = "test-episode"
        self.ep = self.root / "automation/popup_books/episodes" / self.slug
        self.ep.mkdir(parents=True)
        (self.ep / "episode.json").write_text("{}")
        (self.ep / "art.mjs").write_text("export const initial = 1")
        git(self.root, "add", ".")
        git(self.root, "commit", "-qm", "Preview")
        self.preview = Path(self.scratch.name) / "preview"
        git(self.root, "clone", "-q", ".", str(self.preview))
        self.folder = Path(self.scratch.name) / "bundle"
        self.folder.mkdir()
        for name in release.FILES:
            dest = self.folder / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(name.encode())
        master = release.sha256(self.folder / "episode.mp4")
        short = release.sha256(self.folder / "short.mp4")
        (self.folder / "short.edit.json").write_text(json.dumps({"source_sha256": master, "output_sha256": short}))
        obs = {k: {"at_s": t, "observed": k} for k, t in (("hook", 1), ("explanation", 16), ("payoff", 62))}
        obs.update(sound="heard the wheel stop", captions="clear at phone size")
        self.approval = {"run_id": 1, "run_attempt": 2, "head_sha": git(self.root, "rev-parse", "HEAD"),
                         "master_sha256": master, "short_sha256": short,
                         "observations": {"master": dict(obs), "short": dict(obs)}}
        for key, digest, edition in (("master", master, "tiktok"), ("short", short, "shorts")):
            report = {"technical_pass": True, "sha256": digest, "edition": edition,
                      "findings": [], "streams": {"duration_s": 70}}
            (self.folder / f"quality/{key}/review.json").write_text(json.dumps(report))
        self.manifest()

    def manifest(self):
        manifest = {k: self.approval[k] for k in ("run_id", "run_attempt", "head_sha")}
        manifest.update(slug=self.slug, inputs_sha256=release.input_hash(self.preview, self.slug),
                        files={name: release.sha256(self.folder / name) for name in release.FILES})
        (self.folder / "preview.json").write_text(json.dumps(manifest))

    def verify(self):
        release.verify_bundle(self.slug, self.root, self.preview, self.folder, self.approval)

    def test_approval_and_pointer_can_change_but_art_requires_preview(self):
        (self.ep / "approval.json").write_text(json.dumps(self.approval))
        (self.ep.parents[1] / "request.txt").write_text(self.slug)
        git(self.root, "add", ".")
        git(self.root, "commit", "-qm", "Release")
        self.verify()
        (self.ep / "art.mjs").write_text("export const changed = 2")
        git(self.root, "commit", "-qam", "Changed drawing")
        with self.assertRaisesRegex(ValueError, "changed"):
            self.verify()

    def test_modified_short_and_stale_attempt_rejected(self):
        self.verify()
        self.approval["run_attempt"] = 3
        with self.assertRaisesRegex(ValueError, "provenance"):
            self.verify()
        self.approval["run_attempt"] = 2
        (self.folder / "short.mp4").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "integrity"):
            self.verify()

    def test_unreviewed_warning_and_out_of_bounds_scene_rejected(self):
        path = self.folder / "quality/short/review.json"
        report = json.loads(path.read_text())
        report["findings"] = [{"level": "review", "code": "freeze"}]
        path.write_text(json.dumps(report))
        self.manifest()
        with self.assertRaisesRegex(ValueError, "warnings"):
            self.verify()
        self.approval["observations"]["short"]["warning_disposition"] = "At 15s the model holds while the gap is measured."
        self.verify()
        self.approval["observations"]["short"]["payoff"] = {"at_s": 71, "observed": "past end"}
        with self.assertRaisesRegex(ValueError, "payoff"):
            self.verify()


if __name__ == "__main__":
    unittest.main()
