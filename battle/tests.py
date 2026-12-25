from django.test import TestCase
from .cards import ATTACK_CARDS, DEFENCE_CARDS
from .payout import PAYOUT_PERCENT, payout
from .verdicts import VERDICTS
from battle.models import Battle

from django.urls import reverse

from unittest.mock import patch



class CounterTests(TestCase):
    def make(self, with_session=True):
        b = Battle.objects.create(
            nickname="Tee",
            amount=1000,
            reason="rent",
            attack_card="x",
            shown_tone="x",
            defence_card="y",
            status="done",
            owed=600,
        )
        if with_session:
            s = self.client.session
            s["sibling_tokens"] = [str(b.token)]
            s.save()
        return b

    def throw(self, b, theirs, game, move):
        with patch("battle.views.random.choice", return_value=theirs):
            self.client.post(
                reverse("counter", args=[b.token]), {"game": game, "move": move}
            )
        b.refresh_from_db()

    def test_win_halves(self):
        b = self.make()
        self.throw(b, "scissors", "rps", "rock")
        self.assertEqual((b.counter_result, b.owed), ("won", 300))

    def test_loss_locks_and_cannot_retry(self):
        b = self.make()
        self.throw(b, "paper", "rps", "rock")
        self.assertEqual((b.counter_result, b.owed), ("lost", 600))
        self.throw(b, "scissors", "rps", "rock")
        self.assertEqual((b.counter_result, b.owed), ("lost", 600))

    def test_needs_sibling_session(self):
        b = self.make(with_session=False)
        self.throw(b, "scissors", "rps", "rock")
        self.assertEqual(b.counter_result, "")

    def test_dice_higher_wins(self):
        b = self.make()
        with patch("battle.views.random.randint", side_effect=[5, 3]):
            self.client.post(
                reverse("counter", args=[b.token]), {"game": "dice", "move": "roll"}
            )
        b.refresh_from_db()
        self.assertEqual((b.counter_result, b.owed), ("won", 300))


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
        self.assertEqual(
            payout("I'll Tell The Group", "Family Group Is Muted", 5000), 0
        )
        self.assertEqual(payout("I'll Tell The Group", "Go And Trek Small", 5000), 5000)
        self.assertEqual(
            payout("I'll Tell The Group", "I Love You From Afar", 5000), 2500
        )
        self.assertEqual(
            payout("I'll Tell The Group", "I Love You From Afar", 1550), 700
        )
