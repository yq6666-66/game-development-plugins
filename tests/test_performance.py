"""Behavior of the shipped offline tool, independent of game engines."""
import importlib.util
import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skills/game-testing-performance'
spec = importlib.util.spec_from_file_location('perf', SKILL/'scripts/analyze.py')
perf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(perf)


class FrameTests(unittest.TestCase):
    def setUp(self):
        self.a, self.b = (perf.load(SKILL/f'examples/{s}.json') for s in 'ab')

    def test_budget_and_rank(self):
        a = perf.summarize(self.a, 16.7)
        b = perf.summarize(self.b, 16.7)
        for run in (a, b):
            frame = run['metrics']['frame_interval']
            self.assertIsNone(frame['p99_ms'])
            self.assertEqual(frame['over_budget'], 2)
        self.assertEqual(perf.compare(a,b)['delta_b_minus_a_ms']['frame_interval']['p95_ms'], -11)

    def test_report_labels(self):
        self.a['scene'] = '<img src="https://example.org">\\n# title'
        report = perf.markdown({'runs': [perf.summarize(self.a)]})
        self.assertIn('variant=A', report)
        self.assertNotIn('<img', report)
        self.assertNotIn('# title', report)

    def test_units(self):
        for i,(unit,v) in enumerate([('s', .016), ('us', 16000), ('ns', 16000000)]):
            self.a['samples'][i].update(unit=unit, value=v)
        self.assertEqual(perf.summarize(self.a)['metrics']['frame_interval']['mean_ms'], 416/24)

    def test_no_fabricated_zero(self):
        for i,k in enumerate(['lost','invalid','pending','unavailable']):
            self.a['samples'][i].update(status=k)
        self.a['samples'][4]['value'] = 0
        m = perf.summarize(self.a)['metrics']
        self.assertEqual(m['frame_interval']['valid'], 19)
        self.assertIsNone(m['frame_interval']['p95_ms'])
        self.assertIsNone(m['gpu_section']['mean_ms'])
        self.assertIn('frame_interval',perf.compare(perf.summarize(self.a),perf.summarize(self.b))['omitted'])

    def test_mismatched_or_incomplete(self):
        for k in (*perf.KEYS,'complete','variant'):
            b = self.b.copy()
            b[k] = {'complete':False,'variant':'A','warmup':0}.get(k,'other')
            c = perf.compare(perf.summarize(self.a),perf.summarize(b))
            self.assertTrue(c['blockers'], k)
            self.assertEqual(c['delta_b_minus_a_ms'], {})

    def test_duplicate(self):
        self.a['samples'].append(self.a['samples'][0])
        with self.assertRaises(ValueError):
            perf.summarize(self.a)

    def test_invalid_times(self):
        for number in [None, False, -1, float('inf'), float('nan'), '16']:
            self.a['samples'][0]['value'] = number
            with self.assertRaises(ValueError):
                perf.summarize(self.a)

    def test_malformed_input(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)/'bad.json'
            for s in ['{"key":0,"key":1}', '{']:
                path.write_text(s)
                with self.assertRaises(ValueError):
                    perf.load(path)

    def test_docs_and_local_links(self):
        for name in ('README.md','README.en.md','PLUGIN-README.md','PLUGIN-README.en.md'):
            text = (ROOT/name).read_text(encoding='utf8')
            self.assertNotRegex(text, r'研究|日报|周报|research/|distill/')
            for d in (ROOT/'skills').iterdir():
                if d.is_dir():
                    self.assertIn('skills/'+d.name+'/SKILL.md',text)
            for ref in re.findall(r'\]\(([^)]+)\)', text):
                if '://' in ref:
                    continue
                path, _, fragment = ref.partition('#')
                target = ROOT/path if path else ROOT/name
                self.assertTrue(target.is_file(),ref)
                if fragment:
                    headings = re.findall(r'^#+ (.*)$',target.read_text(encoding='utf8'),re.M)
                    self.assertIn(fragment,[re.sub(r'[^\w -]', '', h.lower()).replace(' ','-') for h in headings])
