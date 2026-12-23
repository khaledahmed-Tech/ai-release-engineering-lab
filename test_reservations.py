import json
import unittest
from pathlib import Path
from reservations import collect
from trace_check import review, check_ids

ROOT = Path(__file__).resolve().parent


class InventoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = collect()
        cls.report = review([json.dumps(r) for r in cls.rows])

    def test_manifest(self):
        check_ids(self.report, (ROOT / 'reservations.ids').read_text().splitlines())

    def test_live_reproduction(self):
        expected = [json.loads(s) for s in (ROOT / 'reservations.jsonl').read_text().splitlines()]
        self.assertEqual(self.rows, expected)

    def test_false_assurance(self):
        self.assertTrue(all(r['legacy']['answer'] == r['reviewed']['answer'] for r in self.rows))
        self.assertEqual(self.report['hidden_by_return'], 4)

    def test_write_obligations(self):
        expected = [['west','sku=017&units=2']]
        wrong = {r['id'] for r in self.rows if r['reviewed']['writes'] != expected}
        self.assertEqual(wrong, {'default-site', 'quantity', 'duplicate'})
        self.assertEqual(wrong, {k for k,v in self.report['results'].items() if 'writes' in v['changes']})

    def test_correct_but_flagged(self):
        self.assertEqual(self.report['results']['reordered']['changes'], ['requests[0].query'])

    def test_unchanged(self):
        self.assertEqual(self.report['results']['unchanged']['changes'], [])
