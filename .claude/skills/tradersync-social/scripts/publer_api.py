"""Send approved TraderSync posts to Publer through its API (Business plan).

Reads the API key from the environment (never pass it on the command line):
    PUBLER_API_KEY        required
    PUBLER_WORKSPACE_ID   optional if the key has a single workspace
    PUBLER_X_ACCOUNT_ID / PUBLER_IG_ACCOUNT_ID   optional; otherwise picked
                          automatically when there is exactly one X / Instagram account

Usage:
    python publer_api.py check                     # verify key, list workspaces and accounts
    python publer_api.py send posts.json           # create DATED DRAFTS (default, safest)
    python publer_api.py send posts.json --schedule   # schedule for publishing

posts.json: list of
    {"date": "2026/12/15 09:00",                 # New York time, 24 h
     "text": "Same text for X and Instagram #tradingjournal #tradersync",
     "images": ["contenido/imagenes/2026-12-14/idea1/img-1.png"],   # exactly one image
     "alt_texts": ["...", ...],                  # optional, one per image
     "label": "TS semana 2026-12-14"}            # optional, informational
Docs: https://publer.com/docs (base URL https://app.publer.com/api/v1).
"""
import json
import mimetypes
import os
import re
import sys
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timedelta
from pathlib import Path

BASE = "https://app.publer.com/api/v1"
PLACEHOLDER = re.compile(r"\[[^\]]+\]")


def die(msg: str) -> None:
    print("ERROR:", msg)
    sys.exit(1)


def headers(json_body: bool = True) -> dict:
    key = os.environ.get("PUBLER_API_KEY")
    if not key:
        die("PUBLER_API_KEY is not set in the environment.")
    h = {"Authorization": f"Bearer-API {key}", "Accept": "application/json"}
    ws = os.environ.get("PUBLER_WORKSPACE_ID")
    if ws:
        h["Publer-Workspace-Id"] = ws
    if json_body:
        h["Content-Type"] = "application/json"
    return h


def call(method: str, path: str, body=None, raw: bytes | None = None, extra: dict | None = None):
    h = headers(json_body=raw is None)
    if extra:
        h.update(extra)
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    req = urllib.request.Request(BASE + path, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            txt = r.read().decode() or "{}"
            return json.loads(txt)
    except urllib.error.HTTPError as e:
        die(f"{method} {path} -> HTTP {e.code}: {e.read().decode()[:500]}")


def ny_iso(date_str: str) -> str:
    """'2026/12/15 09:00' (New York time) -> ISO 8601 with the right UTC offset."""
    dt = datetime.strptime(date_str, "%Y/%m/%d %H:%M")
    try:
        from zoneinfo import ZoneInfo
        return dt.replace(tzinfo=ZoneInfo("America/New_York")).isoformat(timespec="minutes")
    except Exception:
        # US DST: second Sunday of March 02:00 to first Sunday of November 02:00.
        y = dt.year
        mar = datetime(y, 3, 8) + timedelta(days=(6 - datetime(y, 3, 8).weekday()) % 7)
        nov = datetime(y, 11, 1) + timedelta(days=(6 - datetime(y, 11, 1).weekday()) % 7)
        dst = mar.replace(hour=2) <= dt < nov.replace(hour=2)
        return dt.strftime("%Y-%m-%dT%H:%M") + ("-04:00" if dst else "-05:00")


def x_length(text: str) -> int:
    text = re.sub(r"https?://\S+", "x" * 23, text)
    return sum(2 if ord(c) > 0x2000 and not 0x2010 <= ord(c) <= 0x2027 else 1 for c in text)


def pick_accounts() -> tuple[str, str]:
    accts = call("GET", "/accounts")
    accts = accts.get("accounts", accts) if isinstance(accts, dict) else accts
    def choose(env: str, provider: str) -> str:
        if os.environ.get(env):
            return os.environ[env]
        found = [a for a in accts if a.get("provider") == provider]
        if len(found) != 1:
            die(f"Found {len(found)} {provider} accounts; set {env} to the right id (run 'check').")
        return found[0]["id"]
    return choose("PUBLER_X_ACCOUNT_ID", "twitter"), choose("PUBLER_IG_ACCOUNT_ID", "instagram")


def upload(path: Path) -> str:
    boundary = uuid.uuid4().hex
    mime = mimetypes.guess_type(path.name)[0] or "image/png"
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{path.name}\"\r\n"
            f"Content-Type: {mime}\r\n\r\n").encode() + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    res = call("POST", "/media", raw=body, extra={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    res = res.get("data", res)
    if not res.get("id"):
        die(f"Upload of {path} returned no id: {res}")
    return res["id"]


def wait_job(job_id: str) -> dict:
    for _ in range(60):
        res = call("GET", f"/job_status/{job_id}")
        data = res.get("data", res)
        status = data.get("status")
        if status in ("complete", "completed", "failed"):
            return data
        time.sleep(3)
    die(f"Job {job_id} did not finish in 3 minutes.")


def validate(posts: list, base: Path) -> None:
    errors = []
    for i, p in enumerate(posts, 1):
        t = p.get("text", "")
        if PLACEHOLDER.search(t):
            errors.append(f"post {i}: unresolved placeholder {PLACEHOLDER.search(t).group()}")
        if x_length(t) > 280:
            errors.append(f"post {i}: {x_length(t)} characters, over 280 for X")
        imgs = p.get("images") or []
        if len(imgs) != 1:
            errors.append(f"post {i}: needs exactly 1 image (one image per post)")
        for im in imgs:
            if not (base / im).is_file():
                errors.append(f"post {i}: image not found {im}")
        try:
            ny_iso(p["date"])
        except Exception:
            errors.append(f"post {i}: date must be AAAA/MM/DD HH:MM")
    if errors:
        die("nothing was sent:\n  " + "\n  ".join(errors))


def send(src: str, schedule: bool) -> None:
    posts = json.loads(Path(src).read_text(encoding="utf-8"))
    base = Path.cwd()
    validate(posts, base)
    x_id, ig_id = pick_accounts()
    for i, p in enumerate(posts, 1):
        alts = p.get("alt_texts") or []
        media = [{"id": upload(base / im), "type": "image", "alt_text": alts[k] if k < len(alts) else ""}
                 for k, im in enumerate(p["images"])]
        when = ny_iso(p["date"])
        body = {"bulk": {"state": "scheduled" if schedule else "draft", "posts": [{
            "networks": {
                "twitter": {"type": "photo", "text": p["text"], "media": media},
                "instagram": {"type": "photo", "text": p["text"], "media": media},
            },
            "accounts": [{"id": x_id, "scheduled_at": when}, {"id": ig_id, "scheduled_at": when}],
        }]}}
        res = call("POST", "/posts/schedule", body)
        job = res.get("job_id") or res.get("data", {}).get("job_id")
        result = wait_job(job) if job else res
        failures = (result.get("payload") or result.get("result") or {}).get("failures")
        state = "SCHEDULED" if schedule else "DRAFT"
        if failures:
            print(f"post {i} ({p['date']}): FAILED {json.dumps(failures)[:400]}")
        else:
            print(f"post {i} ({p['date']} NY = {when}): {state} on X and Instagram, {len(media)} image(s)")


def check() -> None:
    ws = call("GET", "/workspaces")
    print("Workspaces:")
    for w in (ws if isinstance(ws, list) else ws.get("workspaces", [])):
        print(f"  {w.get('id')}  {w.get('name')}  ({w.get('role')})")
    if not os.environ.get("PUBLER_WORKSPACE_ID"):
        print("Set PUBLER_WORKSPACE_ID to one of the ids above, then run 'check' again to list accounts.")
        return
    accts = call("GET", "/accounts")
    accts = accts.get("accounts", accts) if isinstance(accts, dict) else accts
    print("Accounts:")
    for a in accts:
        print(f"  {a.get('id')}  {a.get('provider')}  {a.get('name')}")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "check":
        check()
    elif len(sys.argv) >= 3 and sys.argv[1] == "send":
        send(sys.argv[2], schedule="--schedule" in sys.argv)
    else:
        print(__doc__)
        sys.exit(2)
