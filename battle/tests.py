from django.test import SimpleTestCase
from .payout import payout

class PayoutTests(SimpleTestCase):
    def test_half(self):
        self.assertEqual(payout("I'll Tell The Group", "Seniority No Be Salary", 8000), 4000)

    def test_half_rounds_down(self):
        self.assertEqual(payout("I'll Tell The Group", "Seniority No Be Salary", 1250), 600)
        self.assertEqual(payout("I'll Tell The Group", "Seniority No Be Salary", 3330), 1600)

    def test_nothing(self):
        self.assertEqual(payout("I'll Tell The Group", "Family Group Is Muted", 5000), 0)

    def test_everything_is_exact(self):
        self.assertEqual(payout("I'll Tell The Group", "Go And Trek Small", 3330), 3330)