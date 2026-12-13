"""Release and learning regressions for newly commissioned episodes."""
import json
from pathlib import Path
import tempfile
import unittest

import critique


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data))


class FeedbackTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        self.root, self.preview, self.bundle = base / "current", base / "preview", base / "bundle"
        self.slug = "new-episode"
        self.series = critique.DAILY
        self.snapshot = self.preview / "automation/popup_books/episodes" / self.slug / "critique-brief.json"
        self.prior_root = self.preview / "automation/video_critique"
        source = dict(episode="previous", edition="shorts", sha256="d" * 64, finding="show-scale")
        previous = dict(series=self.series, episode="previous", edition="shorts", sha256="d" * 64,
                        findings=[{"id": "show-scale"}])
        rule = dict(id="show-scale", role="set-design", mode="trial", instruction="Enlarge the ruler.",
                    test="Read the scale on a phone.", source=source)
        self.brief = dict(series=self.series, instructions=[rule])
        for root in (self.root, self.prior_root):
            write(critique.review_path(root, self.series, "previous", "shorts", "d" * 64), previous)
            write(root / "briefs" / (self.series + ".json"), self.brief)
        critique.prepare(self.prior_root, self.series, self.snapshot)
        self.reports = {}
        files = {}
        for edition, name, key, sha, duration in (("tiktok", "episode.mp4", "master", "a" * 64, 250),
                                                  ("shorts", "short.mp4", "short", "b" * 64, 120)):
            files[name] = sha
            write(self.bundle / "quality" / key / "review.json",
                  dict(sha256=sha, edition=edition, technical_pass=True, streams={"duration_s": duration}))
            report = dict(series=self.series, episode=self.slug, edition=edition, sha256=sha, decision="release",
                          review_method="Screened both sides of the splice.", limitations=[],
                          findings=[dict(id="ruler-visible", disposition="keep", role="set-design", at_s=15,
                                         observed="The markings on the ruler fill the frame.",
                                         viewer_effect="The difference can be read.", action="Keep the close-up.")],
                          no_weakness_reason="Reviewed the beginning, join and reveal without finding another defect.",
                          brief_decision="Retain the legibility check.",
                          follow_up=[dict(id="show-scale", result="met", evidence="Both marks are legible.", at_s=15)])
            path = critique.review_path(self.root, self.series, self.slug, edition, sha)
            write(path, report)
            self.reports[edition] = path
        write(self.bundle / "preview.json", dict(slug=self.slug, head_sha="e" * 40, files=files))

    def verify(self):
        critique.daily(self.root, self.slug, self.preview, self.bundle)

    def test_role_brief_can_advance_after_the_cut(self):
        self.verify()
        write(self.root / "briefs" / (self.series + ".json"), dict(series=self.series, instructions=[]))
        self.verify()

    def test_missing_short_or_wrong_encode_is_rejected(self):
        path = self.reports["shorts"]
        data = critique.read(path)
        path.unlink()
        with self.assertRaises(FileNotFoundError):
            self.verify()
        data["sha256"] = "a" * 64
        write(path, data)
        with self.assertRaisesRegex(ValueError, "another edition or encode"):
            self.verify()

    def test_material_weakness_and_out_of_bounds_time(self):
        path = self.reports["shorts"]
        data = critique.read(path)
        issue = dict(data["findings"][0], id="wrong-scale", disposition="block")
        data["findings"].append(issue)
        write(path, data)
        with self.assertRaisesRegex(ValueError, "revision"):
            self.verify()
        issue.update(disposition="improve", at_s=120)
        write(path, data)
        with self.assertRaisesRegex(ValueError, "outside"):
            self.verify()

    def test_next_cut_has_to_address_its_actual_brief(self):
        path = self.reports["tiktok"]
        data = critique.read(path)
        data["follow_up"] = []
        write(path, data)
        with self.assertRaisesRegex(ValueError, "incoming brief"):
            self.verify()
        write(self.snapshot, dict(series=self.series, instructions=[]))
        with self.assertRaisesRegex(ValueError, "carry its preview"):
            self.verify()

    def test_researched_opening_must_survive_short_edit_and_screening(self):
        rule = dict(self.brief["instructions"][0], id="carry-hook-through-payoff")
        self.brief["instructions"].append(rule)
        for root in (self.root, self.prior_root):
            write(root / "briefs" / (self.series + ".json"), self.brief)
        write(self.snapshot, self.brief)
        line = "Where did that shooting star come from?"
        hook = dict(chosen=True, line=line, picture="A meteor crosses a still sky.",
                    payoff="Classify a fourth trail.",
                    research_basis=dict(source="Dated sample in research.json", observation="Captions name the event.",
                                        application="Show a moving meteor and name it in the first question."))
        write(self.snapshot.parent / "treatments.json", {"hooks": [hook]})
        write(self.bundle / "timing.json", {"turns": [[.04, 2]], "cues": [[.04, 1.96, 0, line]]})
        edit = self.bundle / "short.edit.json"
        write(edit, {"retained_dialogue": [[line]]})
        for path in self.reports.values():
            report = critique.read(path)
            report["follow_up"].append(dict(id=rule["id"], result="met", at_s=2, evidence="Opening checked."))
            report["hook_review"] = dict(spoken_opening=line, first_frame=hook["picture"],
                                         listening_evidence="Fixture only.",
                                         first_answer=dict(at_s=5, observed="Two tracks align."),
                                         reason_to_stay=dict(at_s=8, observed="Do both start there?"),
                                         payoff=dict(at_s=65, observed=hook["payoff"]))
            write(path, report)
        self.verify()
        write(edit, {"retained_dialogue": [["Trace it backwards."]]})
        with self.assertRaisesRegex(ValueError, "first retained speech"):
            self.verify()
        write(edit, {"retained_dialogue": [[line]]})
        path = self.reports["shorts"]
        short = critique.read(path)
        short["hook_review"]["payoff"]["at_s"] = 135
        write(path, short)
        with self.assertRaisesRegex(ValueError, "outside the cut"):
            self.verify()
        del hook["research_basis"]["application"]
        write(self.snapshot.parent / "treatments.json", {"hooks": [hook]})
        with self.assertRaisesRegex(ValueError, "application"):
            self.verify()

    def test_missing_bootstrap_does_not_exempt_a_new_series_episode(self):
        (self.prior_root / "briefs" / (self.series + ".json")).unlink()
        with self.assertRaisesRegex(ValueError, "must include"):
            self.verify()

    def test_changed_brief_preserves_existing_snapshot_on_retry(self):
        critique.prepare(self.prior_root, self.series, self.snapshot)
        write(self.prior_root / "briefs" / (self.series + ".json"), dict(series=self.series, instructions=[]))
        with self.assertRaisesRegex(ValueError, "already exists"):
            critique.prepare(self.prior_root, self.series, self.snapshot)
        self.assertEqual(critique.read(self.snapshot), self.brief)


if __name__ == "__main__":
    unittest.main()
