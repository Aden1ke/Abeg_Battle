from urllib.parse import quote
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .forms import BattleForm
from .models import Battle
from .cards import DEFENCE_CARDS
from .payout import payout


def create_battle(request):
    form = BattleForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        battle = form.save()
        return redirect("share", token=battle.token)
    return render(request, "battle/create.html", {"form": form})


def share(request, token):
    battle = get_object_or_404(Battle, token=token)
    link = request.build_absolute_uri(f"/b/{battle.token}/")
    text = f"{battle.nickname} has summoned you to an Abeg Battle: {link}"
    return render(request, "battle/share.html", {
        "link": link,
        "wa_link": "https://wa.me/?text=" + quote(text),
    })


def defend(request, token):
    battle = get_object_or_404(Battle, token=token)
    if battle.status == "done":
        return redirect("result", token=token)
    if battle.status == "blocked" or battle.expires_at < timezone.now():
        return render(request, "battle/closed.html")
    if request.method == "POST":
        if "stop" in request.POST:
            battle.status = "blocked"
            battle.save()
            return render(request, "battle/closed.html")
        card = request.POST.get("defence_card")
        if card in [c["name"] for c in DEFENCE_CARDS]:
            battle.defence_card = card
            battle.owed = payout(battle.attack_card, card, battle.amount)
            battle.status = "done"
            battle.save()
            return redirect("result", token=token)
    return render(request, "battle/defend.html", {"battle": battle, "cards": DEFENCE_CARDS})


def result(request, token):
    battle = get_object_or_404(Battle, token=token)
    if battle.status != "done":
        return redirect("defend", token=token)
    return render(request, "battle/result.html", {"battle": battle})