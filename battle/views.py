from django.utils import timezone
from .cards import DEFENCE_CARDS
from .payout import payout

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