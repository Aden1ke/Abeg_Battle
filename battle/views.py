from urllib.parse import quote
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .forms import BattleForm
from .models import Battle
from .payout import payout
from .cards import ATTACK_CARDS, DEFENCE_CARDS
from .verdicts import VERDICTS
from .ai import commentate
from django.core.cache import cache
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .ai import commentate, restyle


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
            reply = request.POST.get("comeback", "").strip()[:100]
            if reply and not any(x in reply.lower() for x in ("http", "www.", ".com")):
                battle.comeback = reply
            battle.commentary = commentate(battle) or ""
            battle.save()
            return redirect("result", token=token)
    return render(request, "battle/defend.html", {"battle": battle, "cards": DEFENCE_CARDS})


def result(request, token):
    battle = get_object_or_404(Battle, token=token)
    if battle.status != "done":
        return redirect("defend", token=token)
    attack_meaning = next((c["meaning"] for c in ATTACK_CARDS if c["name"] == battle.attack_card), "")
    defence_meaning = next((c["meaning"] for c in DEFENCE_CARDS if c["name"] == battle.defence_card), "")
    verdict = VERDICTS.get((battle.attack_card, battle.defence_card), "The cards have spoken.")
    return render(request, "battle/result.html", {
        "battle": battle,
        "attack_meaning": attack_meaning,
        "defence_meaning": defence_meaning,
        "verdict": battle.commentary or verdict,
    })

@require_POST
def restyle_view(request):
    ip = request.META.get("HTTP_X_FORWARDED_FOR", request.META.get("REMOTE_ADDR", "")).split(",")[0].strip()
    key = f"restyle:{ip}"
    used = cache.get(key, 0)
    if used >= 15:
        return JsonResponse({"success": False, "error": {"code": "LIMIT", "message": "Too many tries today. Keep your own words."}}, status=429)
    cache.set(key, used + 1, 86400)
    text = request.POST.get("text", "").strip()[:140]
    if not text:
        return JsonResponse({"success": False, "error": {"code": "EMPTY", "message": "Type your reason first."}}, status=400)
    out = restyle(text, request.POST.get("style", ""))
    if not out:
        return JsonResponse({"success": False, "error": {"code": "AI_UNAVAILABLE", "message": "Could not make it fancy. Keep your own words."}}, status=503)
    return JsonResponse({"success": True, "data": {"text": out}})