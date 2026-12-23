import os, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()
key = os.environ.get("GEMINI_API_KEY", "")
print("key set:", bool(key), "| length:", len(key))
print("model:", os.environ.get("GEMINI_MODEL"))
print("AI_DISABLED:", os.environ.get("AI_DISABLED"))
from battle.ai import _call
try:
    print("reply:", _call('Return JSON {"text": "How far?"}'))
except Exception as e:
    print("ERROR:", type(e).__name__, e)
    