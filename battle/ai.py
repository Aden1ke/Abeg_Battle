import hashlib
import json
import logging
import os
import urllib.request
from datetime import date

from django.core.cache import cache

log = logging.getLogger(__name__)

DAILY_CAP = 300  # protects the free quota

STYLES = {
    "shakespeare": "Old Shakespearean English (thee, thou, hath), dramatic and funny",
    "nollywood": "over-the-top Nollywood drama, full of wailing and betrayal",
    "chief": "a village chief making a royal proclamation",
    "pidgin": "funny Nigerian Pidgin gist",
    "mc": "an over-excited owambe party MC hyping up the crowd and calling for money to be sprayed",
    "news": "a dramatic breaking-news anchor reporting a crisis live",
    "court": "a pompous lawyer filing a formal court petition",
    "love": "a heartbroken lover writing a dramatic love poem to money",
    "mum": "a dramatic Nigerian mum saying 'after everything I sacrificed for you'",
    "villain": "a movie villain announcing his evil plan, but the plan is getting money",
    "kdrama": "dramatic K-drama begging in English with a few Korean words sprinkled in (oppa, unnie, noona, hyung, eomma, aigoo, jebal, omo, daebak, queen), never full Korean sentences",
}

COMMENTARY_PROMPT = """Role: you are a loud, funny Nigerian football commentator narrating a sibling money battle.
Context: a last born asked an older sibling for money. The last born hid an attack card and the older sibling answered with a defence card. The result is already decided. Never change it.
Constraints: maximum 220 characters. Use the names and the amount. State the result exactly as given. No insults, no threats, no swearing, no URLs.
Output format: ONLY this JSON, nothing else: {{"text": "..."}}
Example 1: last born "Ada" asked "Tunde" for \u20a65000 for "my transport don finish". Attack "My Transport Don Finish", defence "Go And Trek Small". Result: pays nothing (\u20a60). -> {{"text": "Tunde plays Go And Trek Small! Ada wanted \u20a65000 for transport and gets ZERO. Her legs are the new bus. Pay nothing!"}}
Example 2: last born "Bola" asked "Seyi" for \u20a610000 for "data". Attack "Love Is Not Enough", defence "Seniority No Be Salary". Result: pays everything (\u20a610000). -> {{"text": "Seyi tries Seniority No Be Salary but Bola's love card lands! \u20a610000, all of it. Seyi, check your account!"}}
Input: last born "{nick}" asked "{sibling}" for \u20a6{amount} for "{reason}". Attack "{attack}", defence "{defence}". Result: {result} (\u20a6{owed}).
"""

RESTYLE_PROMPT = """Role: you rewrite a short begging message in a funny style.
Style: {style}
Constraints: keep the meaning and any money amount. Maximum 140 characters. No insults, no URLs.
Output format: ONLY this JSON, nothing else: {{"text": "..."}}
Example 1: input "my transport don finish", style Old Shakespearean English -> {{"text": "Alas! Mine bus coin hath fled. Aid thy kin, I beg thee."}}
Example 2: input "I need data to finish my project", style Nollywood drama -> {{"text": "Data! Without it my project dies! Is this how you repay me?!"}}
Input: "{text}"
"""


def _clean(text, limit):
    return str(text or "").replace('"', "'").replace("\n", " ").strip()[:limit]


def _models():
    raw = os.environ.get("GEMINI_MODELS") or os.environ.get("GEMINI_MODEL", "gemini-4-hydrogen")
    return [m.strip() for m in raw.split(",") if m.strip()]


def _call_model(key, model, prompt):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    config = {"maxOutputTokens": 1500, "temperature": 0.9}
    if "gemma" not in model.lower():
        config["responseMimeType"] = "application/json"
        level = os.environ.get("GEMINI_THINKING")
        if level:
            config["thinkingConfig"] = {"thinkingLevel": level}
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}],
                       "generationConfig": config}).encode()
    req = urllib.request.Request(url, data=body, headers={
        "Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.load(resp)
    parts = data["candidates"][0]["content"]["parts"]
    raw = next(p["text"] for p in parts if "text" in p and not p.get("thought"))
    start, end = raw.find("{"), raw.rfind("}")
    return json.loads(raw[start:end + 1])["text"]


def _call(prompt):
    key = os.environ["GEMINI_API_KEY"]
    last = None
    for model in _models():
        try:
            return _call_model(key, model, prompt)
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code in (400, 404, 429, 503):
                continue  # quota, overload or unknown model: try the next one
            raise
    raise last


def commentate(battle):
    """Return the commentary text, or None on any failure (caller uses the hand-written verdict)."""
    if os.environ.get("AI_DISABLED") or not os.environ.get("GEMINI_API_KEY"):
        return None
    cap_key = f"commentate:{date.today().isoformat()}"
    used = cache.get(cap_key, 0)
    if used >= DAILY_CAP:
        return None
    cache.set(cap_key, used + 1, 86400)

    if battle.owed == 0:
        result = "pays nothing"
    elif battle.owed >= battle.amount:
        result = "pays everything"
    else:
        result = "pays part of it"

    prompt = COMMENTARY_PROMPT.format(
        nick=_clean(battle.nickname, 30),
        sibling=_clean(battle.sibling_name or "the older sibling", 30),
        amount=battle.amount,
        reason=_clean(battle.reason, 140),
        attack=_clean(battle.attack_card, 60),
        defence=_clean(battle.defence_card, 60),
        result=result,
        owed=battle.owed,
    )
    log.info("commentate hash=%s", hashlib.sha256(prompt.encode()).hexdigest()[:10])
    for attempt in range(2):  # one retry, then fall back
        try:
            out = _call(prompt)
            if isinstance(out, str):
                out = out.strip()[:220]
                if out and "http" not in out.lower():
                    return out
        except Exception as exc:
            log.warning("commentate attempt %s failed: %s", attempt + 1, type(exc).__name__)
    return None


def restyle(text, style):
    """Return the restyled text, or None on any failure (caller keeps the original)."""
    if os.environ.get("AI_DISABLED") or not os.environ.get("GEMINI_API_KEY") or style not in STYLES:
        return None
    prompt = RESTYLE_PROMPT.format(style=STYLES[style], text=_clean(text, 140))
    for attempt in range(2):
        try:
            out = _call(prompt)
            if isinstance(out, str):
                out = out.strip()[:140]
                if out and "http" not in out.lower():
                    return out
        except Exception as exc:
            log.warning("restyle attempt %s failed: %s", attempt + 1, type(exc).__name__)
    return None