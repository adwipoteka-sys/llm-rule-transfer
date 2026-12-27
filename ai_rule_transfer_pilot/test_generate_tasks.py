import csv
import io
import unittest
from collections import Counter, defaultdict
from generate_tasks import generate, write_csv
from verify_tasks import verify, solve
from score import score_rows

class PilotTest(unittest.TestCase):
    def setUp(self):
        self.rows = generate()
    def test_shape(self):
        self.assertEqual(len(self.rows),75)
        self.assertEqual(len({r["prompt"] for r in self.rows}),75)
        self.assertEqual(Counter(r["split"] for r in self.rows),{"dev":15,"test":60})
        groups=defaultdict(dict)
        for r in self.rows: groups[r["id"]][r["version"]]=r
        self.assertEqual(len(groups),25)
        for v in groups.values():
            self.assertEqual(set(v),{"base","rephrased","rule_changed"})
            self.assertEqual(v["base"]["expected_answer"],v["rephrased"]["expected_answer"])
            self.assertNotEqual(v["base"]["expected_answer"],v["rule_changed"]["expected_answer"])
    def test_oracle_all_real_rows(self):
        for r in self.rows:
            with self.subTest(id=r["id"],version=r["version"]): verify(r)
    def test_tamper_each_family(self):
        for family in {r["family"] for r in self.rows}:
            row=next(r for r in self.rows if r["family"]==family).copy()
            row["expected_answer"]="INVALID"
            with self.assertRaises(ValueError): verify(row)
    def test_tamper_rule(self):
        row=next(r for r in self.rows if r["family"]=="arithmetic_base" and r["version"]=="base").copy()
        row["prompt"]=row["prompt"].replace("base 7","base 8")
        with self.assertRaises(ValueError): verify(row)
    def test_serialized_roundtrip(self):
        f=io.StringIO();write_csv(self.rows,f);f.seek(0)
        rows=list(csv.DictReader(f));self.assertEqual(rows,self.rows)
    def test_perfect_and_stale_rule(self):
        test=[r for r in self.rows if r["split"]=="test"]
        perf=[dict(r,model="synthetic_oracle",answer=solve(r["prompt"])) for r in test]
        s=score_rows(test,perf)[0]
        self.assertEqual(s["all_three_correct"],20)
        answers={r["id"]:r["expected_answer"] for r in test if r["version"]=="base"}
        stale=[dict(r,model="synthetic_stale_rule",answer=answers[r["id"]]) for r in test]
        s=score_rows(test,stale)[0]
        self.assertEqual(s["stale_rule_errors"],20)
        self.assertEqual(s["rule_changed_correct"],0)
    def test_incomplete_run_rejected(self):
        test=[r for r in self.rows if r["split"]=="test"]
        with self.assertRaises(ValueError):
            score_rows(test,[dict(test[0],model="incomplete",answer="0")])
if __name__=="__main__": unittest.main()
