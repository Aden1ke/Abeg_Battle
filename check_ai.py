import os, urllib.error, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()
from battle.ai import _models, _call_model
key = os.environ.get("GEMINI_API_KEY", "")
print("key length:", len(key))
for m in _models():
    try:
        print(m, "->", _call_model(key, m, 'Return JSON {"text": "How far?"}'))
    except urllib.error.HTTPError as e:
        print(m, "-> HTTP", e.code, e.read().decode()[:150].replace("\n", " "))
    except Exception as e:
        print(m, "->", type(e).__name__, e)