
import os
import json
import urllib.request
import urllib.error

def chat(messages):
    base = os.getenv("AI_BASE_URL", "").rstrip("/")
    key = os.getenv("AI_API_KEY", "")
    model = os.getenv("AI_MODEL", "")
    if not base or not key or not model:
        raise RuntimeError("Chưa cấu hình AI_BASE_URL, AI_API_KEY và AI_MODEL trong backend/.env")
    payload = json.dumps({"model": model, "messages": messages}).encode()
    req = urllib.request.Request(
        base + "/chat/completions",
        data=payload,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            data = json.loads(resp.read().decode())
        return data["choices"][0]["message"]["content"]
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:1200]
        raise RuntimeError(f"Provider HTTP {e.code}: {detail}")
