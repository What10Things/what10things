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

 def test_london_slate_from_twentieth(self):
    now=datetime.fromisoformat('2026-12-20T01:05:00+00:00')
    def allocate(slot,slug,pair):
        return reserve(self.root,dict(series_id=slug,release_slot=slot,publication_date='2026-12-20'),
                       slug,now,dict(tiktok=pair[0]*64,youtube=pair[1]*64))
    with self.assertRaises(ValueError):
        allocate('05:59','early','ab')
    self.assertEqual(list(self.root.iterdir()),[])
    editions=set()
    for slot,slug,pair in [('06:00','darts','ab'),('12:30','science','cd'),
                           ('16:00','history','ef'),('19:30','technology','12')]:
        row=allocate(slot,slug,pair)
        self.assertEqual(row['due'],int(datetime.fromisoformat('2026-12-20T'+slot+':00+00:00').timestamp()))
        editions.update(row['editions'].values())
    self.assertEqual(len(editions),8)
    before={p.name:p.read_bytes() for p in self.root.iterdir()}
    with self.assertRaises(ValueError):
        allocate('06:00','different','34')
    self.assertEqual(before,{p.name:p.read_bytes() for p in self.root.iterdir()})

 def test_previous_handoff_and_previous_day_digest_are_protected(self):
    (self.root/'a').mkdir()
    (self.root/'a'/'handoff.json').write_text('{}')
    with self.assertRaises(ValueError):self.book()
    (self.root/'2026-12-18.1800.json').write_text('{"slug":"old","hashes":{"youtube":"'+'a'*64+'"}}')
    with self.assertRaises(ValueError):self.book(slug='new',pair='ca')
