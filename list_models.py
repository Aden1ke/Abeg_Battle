import os, json, urllib.request, django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()
req = urllib.request.Request(
    "https://generativelanguage.googleapis.com/v1beta/models?pageSize=1000",
    headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]})
data = json.load(urllib.request.urlopen(req, timeout=15))
for m in data.get("models", []):
    name = m["name"].replace("models/", "")
    shown = m.get("displayName", "")
    if "generateContent" in m.get("supportedGenerationMethods", []) and (
            "lite" in shown.lower() or "gemma" in shown.lower()):
        print(name, "|", shown)