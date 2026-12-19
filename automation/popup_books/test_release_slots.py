from release_slots import reserve
from tempfile import TemporaryDirectory
from datetime import datetime
from pathlib import Path
import unittest
class Slots(unittest.TestCase):
 def setUp(self):
    t=TemporaryDirectory()
    self.addCleanup(t.cleanup)
    self.root=Path(t.name)
 def book(self,series='darts',slot='09:00',slug='a',pair='ab',day='2026-12-19'):
    return reserve(self.root,dict(series_id=series,release_slot=slot,publication_date=day),slug,datetime.fromisoformat('2026-12-19T08:30:00+00:00'),dict(tiktok=pair[0]*64,youtube=pair[1]*64))
 def test_pairs(self):
    a=self.book()
    b=self.book('physics','12:30','b','cd')
    self.assertEqual(b['due']-a['due'],12600)
    self.assertEqual(len(set([*a['editions'].values(),*b['editions'].values()])),4)
 def test_replay(self):
    self.book()
    for args in [(),('x','12:30','a','cd'),('x','12:30','b','ac'),('x','09:10','b','cd'),('darts','12:30','b','cd')]:
        with self.assertRaises(ValueError):self.book(*args)
 def test_dates(self):
    for kw in [dict(slot='08:15'),dict(slot='14:60'),dict(day='2026-12-20'),dict(slug='../a'),dict(pair='aa')]:
        with self.assertRaises(ValueError):self.book(**kw)
 def test_legacy(self):
    p=self.root/'2026-12-19.json'
    p.write_text('{"slug":"old"}')
    with self.assertRaises(ValueError):self.book()
    self.assertEqual(p.read_text(),'{"slug":"old"}')
