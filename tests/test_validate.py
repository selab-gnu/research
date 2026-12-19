import unittest
from tools.validate import validate
class ValidationTests(unittest.TestCase):
    def test_empty(self): self.assertEqual(validate([]),[])
    def test_missing(self): self.assertTrue(validate([{'id':'C','type':'claim','depends_on':['R']}]))
    def test_cycle(self): self.assertTrue(validate([{'id':'A','type':'rq','depends_on':['A']}]))
    def test_duplicate(self): self.assertTrue(validate([{'id':'A','type':'rq'}]*2))
    def test_path(self): self.assertTrue(validate([{'id':'D','type':'data','path':'../outside'}]))
