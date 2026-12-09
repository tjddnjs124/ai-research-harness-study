import unittest
from scripts.count_catalogue import count_catalogue

class CountTests(unittest.TestCase):
    def test_four_statuses_and_scope(self):
        text = """## Results
| **1.** [A](results/a/) | ✅ | **3.** [C](results/c/) | 🟡 |
| **2.** [B](results/b/) | 🟢 | **4.** [D](results/d/) | ⬜ |
## Supplements
| **5.** [E](results/e/) | ✅ | | |
"""
        self.assertEqual(count_catalogue(text), {"counts": {"full": 1, "partial_computer": 1, "partial": 1, "no_lean": 1}, "total": 4})

    def test_odd_row(self):
        self.assertEqual(count_catalogue("## Results\n| **1.** [A](results/a/) | ✅ |  |  |")["total"], 1)

    def test_invalid_status(self):
        with self.assertRaises(ValueError):
            count_catalogue("## Results\n| **1.** [A](results/a/) | ? |  |  |")

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            count_catalogue("## Results\n| **1.** [A](results/a/) | ✅ | **2.** [A](results/a/) | 🟡 |")

    def test_empty(self):
        with self.assertRaises(ValueError):
            count_catalogue("## Results\n## Supplements")

if __name__ == "__main__":
    unittest.main()
