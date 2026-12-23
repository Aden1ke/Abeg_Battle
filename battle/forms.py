from django import forms
from .models import Battle
from .cards import ATTACK_CARDS, TONES


class BattleForm(forms.ModelForm):
    amount = forms.IntegerField(min_value=100, max_value=1_000_000)
    attack_card = forms.ChoiceField(
        choices=[(c["name"], c["name"]) for c in ATTACK_CARDS],
        widget=forms.RadioSelect,
    )
    shown_tone = forms.ChoiceField(
        choices=[(t, t) for t in TONES],
        widget=forms.RadioSelect,
        required=False,
        label="Want to bluff? Show a different move (optional)",
    )

    class Meta:
        model = Battle
        fields = ["nickname", "sibling_name", "amount", "reason", "attack_card", "shown_tone"]
        labels = {"sibling_name": "Your older sibling's name (for the preview)"}
        widgets = {
            "reason": forms.TextInput(attrs={
                "placeholder": "Beg however you like. Shakespeare, Pidgin, Nollywood drama. The wilder the better.",
                "maxlength": 140,
            }),
        }

    def clean(self):
        data = super().clean()
        card = data.get("attack_card")
        if card and not data.get("shown_tone"):
            data["shown_tone"] = next(c["move"] for c in ATTACK_CARDS if c["name"] == card)
        return data