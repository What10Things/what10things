import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from archive_media import CC0, CC_BY, cma_record, commons_record, archive_credits, check_shot, frame_files, inspected, prepare


class ArchiveTests(unittest.TestCase):
    def commons(self, name="CC BY 4.0", url=CC_BY, **fields):
        values = dict(LicenseShortName=name, LicenseUrl=url, ImageDescription="A harbour tug entering port",
                      DateTimeOriginal="2018", Artist="A. Photographer", Credit="Own work", **fields)
        row = {"title":"File:Harbour.jpg","pageid":123,"imageinfo":[{"mime":"image/jpeg",
               "url":"https://upload.wikimedia.org/real.jpg","extmetadata":{k:{"value":v} for k,v in values.items()}}]}
        return commons_record(row)

    def test_licence_is_per_item(self):
        with self.assertRaises(ValueError):
            cma_record({"share_license_status":"Copyrighted"})
        self.assertEqual(self.commons(name="CC0", url=CC0 + "deed.en")["license_url"], CC0)
        for bad in ["CC BY-SA 4.0", "CC BY-NC 4.0", "Public domain"]:
            with self.assertRaises(ValueError):
                self.commons(name=bad)
        for overrides in [dict(Restrictions="personality rights"), dict(url="https://example.org/CC0")]:
            with self.assertRaises(ValueError):
                self.commons(**overrides)

    def test_cue_evidence_and_trimmed_credits(self):
        asset=self.commons(Attribution="Credit A. Photographer")
        s=dict(asset=asset, cue="Look at the tug.", turn=2, catalog_excerpt="harbour tug",
               role="documentary", context="Harbour tug", seconds=4)
        episode=dict(dialogue=[[],[],[s["cue"]]], archive_shots=[s])
        check_shot(s, episode, asset)
        self.assertEqual(archive_credits(episode, [0]), "")
        actual=archive_credits(episode,[1])
        for required in [asset["source_url"],CC_BY,"A. Photographer","Resized and framed","Credit A. Photographer"]:
            self.assertIn(required, actual)
        with self.assertRaises(ValueError):
            check_shot(dict(s, catalog_excerpt="landing at Omaha Beach"), episode, asset)
        with self.assertRaises(ValueError):
            check_shot(dict(s,asset=dict(asset,creator="A. Different")),episode,asset)

    def test_bundled_artwork_is_pinned_and_decodable(self):
        asset, content=inspected("cleveland","1921.441")
        self.assertEqual(asset["creator"], "Joseph Pennell")
        with tempfile.TemporaryDirectory() as root:
            self.assertEqual(frame_files(content, {"asset":asset, "seconds":4}, Path(root)), 1)

    def test_old_episodes_do_not_fetch(self):
        with tempfile.TemporaryDirectory() as folder:
            episode = Path(folder)
            (episode / "episode.json").write_text("{}")
            with patch("archive_media.inspected", side_effect=AssertionError("unexpected download")):
                prepare(episode, episode / "cache")
            self.assertFalse((episode / "cache").exists())


if __name__ == "__main__":
    unittest.main()
