import unittest,threading
from unittest.mock import patch
from types import SimpleNamespace
from datetime import date,datetime
import studio as s

def row(i,day,score=1):
    return dict(reviewId=str(i),at=datetime.fromisoformat(day),score=score,content='A long enough review '+str(i))

class Sampling(unittest.TestCase):
    def plan(self,**opts):
        return s.sampling_plan(opts,date(2026,1,15))

    def test_calendar(self):
        self.assertEqual(self.plan(),dict(mode='random',start='2025-12-17',end='2026-01-15'))
        for opts in [dict(sampling='other'),dict(days=-1),dict(sampling='range'),dict(days='custom',**{'from':'2026-01-16','to':'2026-01-16'}),dict(sampling='range',**{'from':'2026-01-12','to':'2026-01-11'})]:
            with self.assertRaises(ValueError):self.plan(**opts)

    def collect(self,plan,pages,target=2):
        self.stats={}
        with patch.object(s,'reviews',side_effect=[(page,SimpleNamespace(token=str(i))) for i,page in enumerate(pages)]) as api,patch.object(s.time,'sleep'):
            result=s.collect('x.y','Example','in',target,lambda n: None,threading.Event(),plan,self.stats)
            self.calls=api.call_count
        return [r['review_id'] for r in result]

    def test_random_includes_later_pages(self):
        pages=[[row(0,'2026-01-16'),row(1,'2026-01-15'),row(2,'2026-01-14')],
               [row(2,'2026-01-14'),row(3,'2025-12-17'),row(4,'2025-12-16')]]
        with patch.object(s.random,'sample',return_value=[2,0]) as draw:
            self.assertEqual(self.collect(self.plan(),pages),['1','3'])
            draw.assert_called_once_with(range(3),2)
        self.assertEqual(self.stats['eligible'],3)
        self.assertFalse(self.stats['limited'])

    def test_extra_pool(self):
        picked=self.collect(self.plan(),[[row(i,'2026-01-15') for i in range(1100)],[]])
        extra=self.stats['extra']
        self.assertEqual(len(extra),998)
        self.assertEqual(len(set(picked+[r[0] for r in extra])),1000)
        self.assertTrue(all(len(r)==4 for r in extra))

    def test_range_and_latest(self):
        pages=[[row(0,'2026-01-15'),row(1,'2026-01-14',5),dict(row(2,'2026-01-14'),content='short')],
               [row(3,'2026-01-13'),row(4,'2026-01-12'),row(5,'2026-01-11')]]
        self.assertEqual(self.collect(self.plan(sampling='latest'),pages),['0','3'])
        plan=self.plan(sampling='range',**{'from':'2026-01-12','to':'2026-01-13'})
        self.assertEqual(self.collect(plan,pages,5),['3','4'])
        self.assertEqual(self.collect(self.plan(sampling='latest'),pages,1),['0'])
        self.assertEqual(self.calls,1)

    def test_small_pool_and_scan_limit(self):
        with patch.object(s,'PAGE_LIMIT',1):
            self.assertEqual(self.collect(self.plan(),[[row(1,'2026-01-13')]]),['1'])
            self.assertTrue(self.stats['limited'])
            with self.assertRaisesRegex(ValueError,'Scan limit'):
                self.collect(self.plan(),[[row(1,'2026-01-13',5)]])
