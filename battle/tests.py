from django.test import TestCase
from .cards import ATTACK_CARDS, DEFENCE_CARDS
from .payout import PAYOUT_PERCENT, payout
from .verdicts import VERDICTS


class CardGridTests(TestCase):
    def test_every_pair_has_payout_and_verdict(self):
        for a in ATTACK_CARDS:
            for d in DEFENCE_CARDS:
                pair = (a["name"], d["name"])
                self.assertIn(pair, PAYOUT_PERCENT, pair)
                self.assertIn(pair, VERDICTS, pair)

    def test_no_extra_pairs(self):
        self.assertEqual(len(PAYOUT_PERCENT), 16)
        self.assertEqual(set(PAYOUT_PERCENT), set(VERDICTS))

    def test_payout_values(self):
        self.assertEqual(payout("I'll Tell The Group", "Family Group Is Muted", 5000), 0)
        self.assertEqual(payout("I'll Tell The Group", "Go And Trek Small", 5000), 5000)
        self.assertEqual(payout("I'll Tell The Group", "I Love You From Afar", 5000), 2500)
        self.assertEqual(payout("I'll Tell The Group", "I Love You From Afar", 1550), 700)