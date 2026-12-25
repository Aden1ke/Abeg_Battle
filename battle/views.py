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
from django.db.models import Q, F
from datetime import date, timedelta
import random
from django.urls import reverse


def create_battle(request):
    rival = request.GET.get("rival") or request.POST.get("rival") or ""
    prev = Battle.objects.filter(token=rival).first() if rival else None
    initial = {}
    if prev and request.method != "POST":
        initial = {
            "nickname": (prev.sibling_name or "Oga")[:30],
            "sibling_name": prev.nickname[:30],
            "amount": prev.amount,
        }
    form = BattleForm(request.POST or None, initial=initial)
    if request.method == "POST" and form.is_valid():
        battle = form.save(commit=False)
        if prev:
            battle.rivalry = prev.rivalry or prev.token
            battle.round = prev.round + 1
        battle.save()
        return redirect("share", token=battle.token)
    return render(
        request, "battle/create.html", {"form": form, "rival": rival if prev else ""}
    )


def rivalry_score(battle):
    key = battle.rivalry or battle.token
    rounds = Battle.objects.filter(Q(rivalry=key) | Q(token=key), status="done")
    wins, names = {}, {}
    for b in rounds:
        beggar = b.nickname.strip()
        defender = (b.sibling_name or "Oga").strip()
        for n in (beggar, defender):
            names.setdefault(n.lower(), n)
            wins.setdefault(n.lower(), 0)
        if b.owed == 0:
            wins[defender.lower()] += 1
        elif b.owed >= b.amount:
            wins[beggar.lower()] += 1
    score = [(names[k], v) for k, v in sorted(wins.items(), key=lambda x: -x[1])]
    return score, rounds.count()


def share(request, token):
    battle = get_object_or_404(Battle, token=token)
    link = request.build_absolute_uri(f"/b/{battle.token}/")
    text = f"{battle.nickname} has summoned you to an Abeg Battle: {link}"
    return render(
        request,
        "battle/share.html",
        {
            "link": link,
            "wa_link": "https://wa.me/?text=" + quote(text),
        },
    )


def defend(request, token):
    battle = get_object_or_404(Battle, token=token)
    if battle.status == "done":
        return redirect("result", token=token)
    if battle.status in ("blocked", "reported") or battle.expires_at < timezone.now():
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
                try:
                    d = date.fromisoformat(request.POST.get("promise", ""))
                    if (
                        timezone.localdate()
                        <= d
                        <= timezone.localdate() + timedelta(days=30)
                    ):
                        battle.promise_date = d
                except ValueError:
                    pass
            battle.commentary = commentate(battle) or ""
            battle.save()
            tokens = request.session.get("sibling_tokens", [])
            tokens.append(str(battle.token))
            request.session["sibling_tokens"] = tokens[-20:]
            return redirect("result", token=token)
    if request.method == "GET":
        ua = request.META.get("HTTP_USER_AGENT", "").lower()
        if not any(
            b in ua
            for b in ("whatsapp", "bot", "crawler", "facebookexternalhit", "preview")
        ):
            Battle.objects.filter(pk=battle.pk).update(opens=F("opens") + 1)
    today = timezone.localdate()
    return render(
        request,
        "battle/defend.html",
        {
            "battle": battle,
            "cards": DEFENCE_CARDS,
            "today": today.isoformat(),
            "max_date": (today + timedelta(days=30)).isoformat(),
        },
    )


def result(request, token):
    battle = get_object_or_404(Battle, token=token)
    if battle.status != "done":
        return redirect("defend", token=token)
    attack_meaning = next(
        (c["meaning"] for c in ATTACK_CARDS if c["name"] == battle.attack_card), ""
    )
    defence_meaning = next(
        (c["meaning"] for c in DEFENCE_CARDS if c["name"] == battle.defence_card), ""
    )
    verdict = VERDICTS.get(
        (battle.attack_card, battle.defence_card), "The cards have spoken."
    )
    score, rounds = rivalry_score(battle)
    return render(
        request,
        "battle/result.html",
        {
            "battle": battle,
            "attack_meaning": attack_meaning,
            "defence_meaning": defence_meaning,
            "verdict": battle.commentary or verdict,
            "score": score,
            "rounds": rounds,
        },
    )


@require_POST
def restyle_view(request):
    ip = (
        request.META.get("HTTP_X_FORWARDED_FOR", request.META.get("REMOTE_ADDR", ""))
        .split(",")[0]
        .strip()
    )
    key = f"restyle:{ip}"
    used = cache.get(key, 0)
    if used >= 15:
        return JsonResponse(
            {
                "success": False,
                "error": {
                    "code": "LIMIT",
                    "message": "Too many tries today. Keep your own words.",
                },
            },
            status=429,
        )
    cache.set(key, used + 1, 86400)
    text = request.POST.get("text", "").strip()[:140]
    if not text:
        return JsonResponse(
            {
                "success": False,
                "error": {"code": "EMPTY", "message": "Type your reason first."},
            },
            status=400,
        )
    out = restyle(text, request.POST.get("style", ""))
    if not out:
        return JsonResponse(
            {
                "success": False,
                "error": {
                    "code": "AI_UNAVAILABLE",
                    "message": "Could not make it fancy. Keep your own words.",
                },
            },
            status=503,
        )
    return JsonResponse({"success": True, "data": {"text": out}})


@require_POST
def report(request, token):
    battle = get_object_or_404(Battle, token=token)
    battle.status = "reported"
    battle.save()
    return render(request, "battle/closed.html")


def stats(request):
    qs = Battle.objects.all()
    created = qs.count()
    replied = qs.filter(status="done").count()
    s = {
        "created": created,
        "opened": qs.filter(opens__gt=0).count(),
        "replied": replied,
        "reply_pct": round(100 * replied / created) if created else 0,
        "comebacks": qs.filter(status="done").exclude(comeback="").count(),
        "rematches": qs.filter(round__gt=1).count(),
        "ai_lines": qs.exclude(commentary="").count(),
    }
    return render(request, "battle/stats.html", {"s": s})


GAMES = {
    "rps": {"name": "Rock Paper Scissors", "moves": ["rock", "paper", "scissors"]},
    "coin": {"name": "Coin flip", "moves": ["heads", "tails"]},
    "dice": {"name": "Dice duel", "moves": ["roll"]},
}
BEATS = {"rock": "scissors", "paper": "rock", "scissors": "paper"}


def throw(game, move):
    if game == "dice":
        mine, theirs = random.randint(1, 6), random.randint(1, 6)
        if mine == theirs:
            return str(theirs), "draw", str(mine)
        return str(theirs), ("won" if mine > theirs else "lost"), str(mine)
    theirs = random.choice(GAMES[game]["moves"])
    if game == "rps":
        if theirs == move:
            return theirs, "draw", move
        return theirs, ("won" if BEATS[move] == theirs else "lost"), move
    return theirs, ("won" if theirs == move else "lost"), move

@require_POST
def counter(request, token):
    battle = get_object_or_404(Battle, token=token)
    back = redirect("result", token=token)
    allowed = str(battle.token) in request.session.get("sibling_tokens", [])
    if (
        not allowed
        or battle.status != "done"
        or battle.owed <= 0
        or battle.counter_result
    ):
        return back
    game = request.POST.get("game", "")
    move = request.POST.get("move", "")
    if game not in GAMES or move not in GAMES[game]["moves"]:
        return back
    note = f"{GAMES[game]['name']}: you {mine}, they {theirs}"
    if outcome == "draw":
        return redirect(f"{reverse('result', args=[token])}?draw={theirs}")
    note = f"{GAMES[game]['name']}: you {move}, they {theirs}"
    new_owed = battle.owed // 2 if outcome == "won" else battle.owed
    Battle.objects.filter(pk=battle.pk, counter_result="").update(
        counter_result=outcome, counter_note=note, owed=new_owed
    )
    return back
