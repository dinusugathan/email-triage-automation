import csv
import tempfile
import unittest
from pathlib import Path
from triage import ROOT, run, safe_cell

class TriageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as d:
            cls.rows = run(ROOT / 'samples', Path(d) / 'out.csv')
        cls.by_file = {r['file']: r for r in cls.rows}

    def test_count(self): self.assertEqual(len(self.rows), 20)
    def test_duplicate(self): self.assertIn('duplicate', self.by_file['11.eml']['reason'])
    def test_unknown(self): self.assertEqual(self.by_file['12.eml']['decision'], 'Review')
    def test_injection(self): self.assertIn('suspicious instruction', self.by_file['13.eml']['reason'])
    def test_ambiguous(self): self.assertEqual(self.by_file['14.eml']['decision'], 'Review')
    def test_csv_safety(self): self.assertEqual(safe_cell('=1+1'), "'=1+1")
    def test_normal(self): self.assertEqual(self.by_file['01.eml']['request_type'], 'Incident')
    def test_negated_urgency(self): self.assertEqual(self.by_file['17.eml']['urgency'], 'Low')

if __name__ == '__main__': unittest.main()
