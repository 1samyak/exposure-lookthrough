import unittest
import copy
from decimal import Decimal
from lookthrough import analyze

class TestAudit(unittest.TestCase):
    def test_nested(self):
        a=analyze({"portfolio":{"F":".5","A":".5"},"funds":{"F":{"G":".2","A":".8"},"G":{"B":"1"}},"known_leaves":["A","B"]})
        self.assertEqual(a["known_exposure"],{"A":Decimal(".9"),"B":Decimal(".1")})
    def test_unknown(self):
        a=analyze({"portfolio":{"F":1},"funds":{"F":{"U":".1","A":".9"}},"known_leaves":["A"]})
        self.assertEqual(a["unresolved_weight"],Decimal(".1"));self.assertEqual(a["coverage"],Decimal(".9"))
    def test_cycle(self):
        with self.assertRaises(ValueError):analyze({"portfolio":{"F":1},"funds":{"F":{"G":1},"G":{"F":1}},"known_leaves":[]})
    def test_child_weights(self):
        with self.assertRaises(ValueError):analyze({"portfolio":{"F":1},"funds":{"F":{"A":".9"}},"known_leaves":["A"]})
    def test_repeated_leaf(self):
        a=analyze({"portfolio":{"F":".5","G":".5"},"funds":{"F":{"A":1},"G":{"A":1}},"known_leaves":["A"]})
        self.assertEqual(a["known_exposure"]["A"],1);self.assertEqual(len(a["paths"]),2)
    def test_overlap(self):
        with self.assertRaises(ValueError):analyze({"portfolio":{"F":1},"funds":{"F":{"A":1}},"known_leaves":["F"]})
    def test_zero_cycle(self):
        a=analyze({"portfolio":{"F":1},"funds":{"F":{"A":1,"F":0}},"known_leaves":["A"]})
        self.assertEqual(a["coverage"],1)

if __name__ == "__main__":
    unittest.main()
