import secrets
from datetime import timedelta
from django.db import models
from django.utils import timezone


def new_token():
    return secrets.token_urlsafe(10)


def default_expiry():
    return timezone.now() + timedelta(hours=48)


class Battle(models.Model):
    token = models.CharField(max_length=20, unique=True, default=new_token)
    nickname = models.CharField(max_length=30)
    amount = models.PositiveIntegerField()
    reason = models.CharField(max_length=140)
    attack_card = models.CharField(max_length=60)  # the real card, hidden
    shown_tone = models.CharField(
        max_length=20
    )  # what the sibling sees, can be a bluff
    defence_card = models.CharField(max_length=60, blank=True)
    status = models.CharField(max_length=10, default="waiting")
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(default=default_expiry)
    owed = models.PositiveIntegerField(null=True, blank=True)
    sibling_name = models.CharField(max_length=30, blank=True)
    commentary = models.CharField(max_length=300, blank=True)
    comeback = models.CharField(max_length=100, blank=True)
    rivalry = models.CharField(max_length=20, blank=True)
    round = models.PositiveSmallIntegerField(default=1)
    opens = models.PositiveIntegerField(default=0)
    promise_date = models.DateField(null=True, blank=True)
    counter_result = models.CharField(max_length=10, blank=True)
    counter_note = models.CharField(max_length=80, blank=True)

    @property
    def promise_days_left(self):
        if not self.promise_date:
            return None
        return (self.promise_date - timezone.localdate()).days
