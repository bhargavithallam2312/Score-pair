import unittest
from score_pair import *

class Tests(unittest.TestCase):
    def test_blank(self):
        z=score_pair({}, {}, PLAN)
        self.assertEqual(z.confidence,0)
        self.assertEqual(z.field_scores,{})
    def test_phone(self):
        z=score_pair({"phone":"+91 98765 43210"},{"phone":"09876543210"},PLAN)
        self.assertEqual(z.confidence,1)
    def test_date(self):
        z=score_pair({"date_of_birth":"03.11.00"},{"date_of_birth":"03-Nov-2000"},PLAN)
        self.assertEqual(z.confidence,1)
    def test_name(self):
        self.assertGreaterEqual(score_pair({"name":"Kumar, Suresh"},{"name":"Suresh Kumar"},PLAN).confidence,.9)
        self.assertGreaterEqual(score_pair({"name":"S. Kumar"},{"name":"Suresh Kumar"},PLAN).confidence,.8)
    def test_email(self):
        self.assertEqual(score_pair({"email":"A@B.COM"},{"email":" a@b.com "},PLAN).confidence,1)
    def test_weighted(self):
        z=score_pair({"city":"X","pin_code":"1"},{"city":"x","pin_code":"2"},PLAN)
        self.assertAlmostEqual(z.confidence,1/3)
