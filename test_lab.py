import copy
import json
import subprocess
import sys
import unittest
from build import ROOT, build
from trace_check import review, compare, check_ids


class Checks(unittest.TestCase):
    def setUp(self):
        self.lines=(ROOT/'boundary.jsonl').read_text().splitlines()
        self.first=json.loads(self.lines[0])
        self.old=self.first['legacy']
        self.new=copy.deepcopy(self.old)

    def test_full_baseline(self):
        r=review((ROOT/'baseline.jsonl').read_text().splitlines())
        self.assertEqual((r['cases'],r['changed']),(168,0))

    def test_hidden(self):
        result=review(self.lines)
        self.assertEqual((result['changed'],result['hidden_by_return']),(32,20))
        for row in result['results'].values():
            self.assertIn('requests[0].query missing region',row['changes'])

    def test_bounded_repair(self):
        self.assertEqual(review(self.lines,'merged')['outcome'],'MATCH_IN_SAMPLE')

    def test_ignore_supplied_flags(self):
        self.first.update(parity=True,same_return=False)
        self.assertEqual(review([json.dumps(self.first)])['hidden_by_return'],1)

    def test_request_order(self):
        self.new['requests'].reverse()
        self.assertIn('requests[0].path',compare(self.old,self.new)['changes'])

    def test_missing_write(self):
        # Hand-built control outside the recorded region challenge.
        post={'answer':[True,'/accepted','ok'],'requests':[dict(method='POST',path='/accepted',body='A',query=[])],
              'writes':[['/accepted','A']]}
        changed=dict(post,writes=[])
        self.assertEqual(compare(post,changed),{'same_return':True,'changes':['writes']})

    def test_repeated_key(self):
        self.new['requests'][0]['query'].append(['page','2'])
        self.assertEqual(compare(self.old,self.new)['changes'],['requests[0].query'])

    def test_count(self):
        self.new['requests'].pop()
        self.assertIn('requests.count',compare(self.old,self.new)['changes'])

    def test_value_change(self):
        self.new['requests'][0]['query'][0][1]='east'
        self.assertEqual(compare(self.old,self.new)['changes'],['requests[0].query'])

    def test_recorded_redirect(self):
        row=json.loads((ROOT/'redirect.jsonl').read_text())
        self.assertTrue(row['legacy']['answer'][0] and row['reviewed']['answer'][0])
        self.assertEqual(compare(row['legacy'],row['reviewed'])['changes'],
                         ['answer.url','writes','requests.count'])

    def test_type(self):
        self.new['answer'][0]=1
        with self.assertRaises(ValueError):
            compare(self.old,self.new)

    def test_unknown_trace_field(self):
        with self.assertRaises(ValueError):
            compare(self.old,dict(self.new,headers={}))

    def test_empty_cases(self):
        with self.assertRaises(ValueError):
            review([])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            review(self.lines*2)

    def test_bad_json(self):
        for value in ['{','{"id":"a","id":"a"}','{}','null']:
            with self.assertRaises(ValueError):
                review([value])

    def test_incomplete_trace(self):
        for key in self.old:
            with self.subTest(key=key),self.assertRaises(ValueError):
                compare(self.old,{k:v for k,v in self.new.items() if k!=key})

    def test_truncated_file(self):
        ids=(ROOT/'boundary.ids').read_text().splitlines()
        with self.assertRaises(ValueError):
            check_ids(review(self.lines[:-1]),ids)

    def test_duplicate_manifest(self):
        ids=(ROOT/'boundary.ids').read_text().splitlines()
        with self.assertRaises(ValueError):
            check_ids(review(self.lines),ids+ids[:1])

    def test_exit(self):
        for args,code in [([],2),(['--candidate','merged'],0),(['template.html'],1)]:
            run=subprocess.run([sys.executable,'-B','trace_check.py',*args],cwd=ROOT,capture_output=True)
            self.assertEqual(run.returncode,code)

    def test_rebuild(self):
        self.assertEqual(build(),(ROOT/'BST-005-Release-Review.html').read_text(encoding='utf8'))
