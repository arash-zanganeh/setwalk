import unittest
from setwalk import predict, measure, experiment


def oracle(n, d, p, s, w):
    # Independent reference, unbounded last-use timestamps and sorting on eviction.
    touched = {}
    misses = 0
    for t in range(n*p):
        block = d * (t % n)
        if block not in touched:
            misses += 1
            candidates = [b for b in touched if b % s == block % s]
            if len(candidates) == w:
                del touched[min(candidates, key=touched.get)]
        touched[block] = t
    return misses


class Tests(unittest.TestCase):
    def test_padding_both_directions(self):
        self.assertEqual([experiment(9, d)["misses"] for d in (4032,4096,4160)],
                         [9,1152,9])
        self.assertEqual(measure(9,4096)["conflict"],1143)
        self.assertEqual(measure(8,4096)["misses"],8)

    def test_mixed(self):
        # Populate two sets with three and two lines. Only one overflows.
        a = experiment(5,128,4,4,2,64)
        self.assertEqual((a["overloaded_lines"],a["misses"],a["conflict"]),(3,14,9))

    def test_capacity(self):
        a = experiment(5,64,3,2,2,64)
        self.assertEqual((a["capacity"],a["cold"],a["conflict"],a["hits"]),(6,5,0,4))

    def test_invalid(self):
        for f in (predict,measure):
            for args in [(0,64),(9,63),(4,64,0),(1,64,1,-1),(3,64,2,2,0)]:
                with self.assertRaises(ValueError):
                    f(*args)

    def test_crosscheck(self):
        for s in (1,2,3,4,5,8,16):
            for w in (1,2,3,4):
                for n in range(1,19):
                    for step in (1,2,3,4,6,7,8,9,16,17):
                        for p in (1,2,5):
                            a = experiment(n,step*64,p,s,w,64)
                            self.assertEqual(a["misses"],oracle(n,step,p,s,w))
                            self.assertEqual(a["misses"],a["cold"]+a["capacity"]+a["conflict"])
                            self.assertEqual(n*p,a["hits"]+a["misses"])


if __name__ == "__main__":
    unittest.main()
