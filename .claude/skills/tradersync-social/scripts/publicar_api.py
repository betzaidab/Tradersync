"""Publish approved TraderSync posts directly to X and Instagram through their official APIs.

Credentials come only from environment variables (never from the command line or chat):
  X (OAuth 1.0a user context, app with Read and Write permissions):
    X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_TOKEN_SECRET
  Instagram (Instagram API with Instagram Login, professional account):
    IG_ACCESS_TOKEN, IG_USER_ID (optional, defaults to "me")

Usage:
    python publicar_api.py check                               # verify both accounts, publish nothing
    python publicar_api.py publish post.json --red x           # DRY RUN: shows what would be sent
    python publicar_api.py publish post.json --red ig --confirmo   # really publishes
    python publicar_api.py ig-refresh                          # refresh the 60-day Instagram token

post.json (one post):
    {"text": "Same text for X and Instagram #tradingjournal #tradersync",
     "image": "contenido/imagenes/2026-11-30/miercoles/img-1.png",   # for X (PNG or JPG, max 5 MB)
     "image_url_jpg": "https://.../img-1.jpg",                       # for Instagram: PUBLIC JPEG URL
     "alt_text": "..."}

Docs: https://docs.x.com/x-api/posts/create-post , https://docs.x.com/x-api/media/upload-media ,
https://developers.facebook.com/docs/instagram-platform/content-publishing
Neither API schedules posts: this script publishes immediately. Scheduling is done by whoever runs it.
"""
import base64
import hashlib
import hmac
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

X_API = "https://api.x.com/2"
IG_API = "https://graph.instagram.com"
PLACEHOLDER = re.compile(r"\[[^\]]+\]")


def die(msg: str) -> None:
    print("ERROR:", msg)
    sys.exit(1)


def env(name: str) -> str:
    v = os.environ.get(name)
    if not v:
        die(f"{name} is not set in the environment.")
    return v


def http(method: str, url: str, headers: dict, data: bytes | None = None) -> dict:
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        die(f"{method} {url.split('?')[0]} -> HTTP {e.code}: {e.read().decode()[:500]}")


# ---------- X (OAuth 1.0a) ----------
def x_auth_header(method: str, url: str, query: dict | None = None) -> str:
    """OAuth 1.0a HMAC-SHA1 header. JSON and multipart bodies are not part of the signature."""
    oauth = {
        "oauth_consumer_key": env("X_API_KEY"),
        "oauth_nonce": uuid.uuid4().hex,
        "oauth_signature_method": "HMAC-SHA1",
        "oauth_timestamp": str(int(time.time())),
        "oauth_token": env("X_ACCESS_TOKEN"),
        "oauth_version": "1.0",
    }
    q = lambda s: urllib.parse.quote(str(s), safe="")
    params = {**oauth, **(query or {})}
    base_params = "&".join(f"{q(k)}={q(v)}" for k, v in sorted(params.items()))
    base = "&".join([method.upper(), q(url), q(base_params)])
    key = f"{q(env('X_API_SECRET'))}&{q(env('X_ACCESS_TOKEN_SECRET'))}"
    oauth["oauth_signature"] = base64.b64encode(hmac.new(key.encode(), base.encode(), hashlib.sha1).digest()).decode()
    return "OAuth " + ", ".join(f'{q(k)}="{q(v)}"' for k, v in sorted(oauth.items()))


def x_me() -> dict:
    url = f"{X_API}/users/me"
    return http("GET", url, {"Authorization": x_auth_header("GET", url)})


def x_upload(path: Path) -> str:
    url = f"{X_API}/media/upload"
    boundary = uuid.uuid4().hex
    mime = "image/jpeg" if path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"media_category\"\r\n\r\ntweet_image\r\n"
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"media\"; filename=\"{path.name}\"\r\n"
            f"Content-Type: {mime}\r\n\r\n").encode() + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
    res = http("POST", url, {"Authorization": x_auth_header("POST", url),
                             "Content-Type": f"multipart/form-data; boundary={boundary}"}, body)
    media_id = (res.get("data") or {}).get("id") or res.get("media_id_string")
    if not media_id:
        die(f"X media upload returned no id: {res}")
    return media_id


def x_alt_text(media_id: str, alt: str) -> None:
    if not alt:
        return
    url = f"{X_API}/media/metadata"
    body = json.dumps({"id": media_id, "metadata": {"alt_text": {"text": alt[:1000]}}}).encode()
    http("POST", url, {"Authorization": x_auth_header("POST", url), "Content-Type": "application/json"}, body)


def x_publish(post: dict, base: Path) -> str:
    media_id = x_upload(base / post["image"])
    try:
        x_alt_text(media_id, post.get("alt_text", ""))
    except SystemExit:
        print("warning: alt text not set on X (post continues)")
    url = f"{X_API}/tweets"
    body = json.dumps({"text": post["text"], "media": {"media_ids": [media_id]}}).encode()
    res = http("POST", url, {"Authorization": x_auth_header("POST", url), "Content-Type": "application/json"}, body)
    tid = (res.get("data") or {}).get("id")
    if not tid:
        die(f"X did not return a post id: {res}")
    return tid


# ---------- Instagram (Instagram API with Instagram Login) ----------
def ig_get(path: str, params: dict) -> dict:
    params = {**params, "access_token": env("IG_ACCESS_TOKEN")}
    return http("GET", f"{IG_API}/{path}?{urllib.parse.urlencode(params)}", {})


def ig_post(path: str, params: dict) -> dict:
    params = {**params, "access_token": env("IG_ACCESS_TOKEN")}
    data = urllib.parse.urlencode(params).encode()
    return http("POST", f"{IG_API}/{path}", {"Content-Type": "application/x-www-form-urlencoded"}, data)


def ig_me() -> dict:
    return ig_get(os.environ.get("IG_USER_ID", "me"), {"fields": "user_id,username,account_type"})


def ig_publish(post: dict) -> str:
    url = post.get("image_url_jpg", "")
    if not url.startswith("https://") or not url.lower().split("?")[0].endswith((".jpg", ".jpeg")):
        die("Instagram needs 'image_url_jpg': a public https URL to a JPEG image.")
    uid = os.environ.get("IG_USER_ID", "me")
    params = {"image_url": url, "caption": post["text"]}
    if post.get("alt_text"):
        params["alt_text"] = post["alt_text"]
    container = ig_post(f"{uid}/media", params).get("id")
    if not container:
        die("Instagram did not return a media container id.")
    for _ in range(10):  # docs: poll about once a minute, max 5 minutes; we poll every 30 s
        status = ig_get(container, {"fields": "status_code"}).get("status_code")
        if status == "FINISHED":
            break
        if status in ("ERROR", "EXPIRED"):
            die(f"Instagram container {status}.")
        time.sleep(30)
    else:
        die("Instagram container not ready after 5 minutes.")
    media_id = ig_post(f"{uid}/media_publish", {"creation_id": container}).get("id")
    if not media_id:
        die("Instagram did not return a published media id.")
    return media_id


def ig_refresh() -> None:
    res = ig_get("refresh_access_token", {"grant_type": "ig_refresh_token"})
    days = int(res.get("expires_in", 0)) // 86400
    print(f"New Instagram token issued, valid about {days} days. Save it as IG_ACCESS_TOKEN (not printed here).")
    out = Path(os.environ.get("IG_TOKEN_OUT", "ig_token.new"))
    out.write_text(res.get("access_token", ""), encoding="utf-8")
    print(f"Token written to {out} — move it into your environment and delete the file.")


# ---------- common ----------
def x_length(text: str) -> int:
    text = re.sub(r"https?://\S+", "x" * 23, text)
    return sum(2 if ord(c) > 0x2000 and not 0x2010 <= ord(c) <= 0x2027 else 1 for c in text)


def validate(post: dict, red: str, base: Path) -> None:
    t = post.get("text", "")
    errs = []
    if not t.strip():
        errs.append("empty text")
    if PLACEHOLDER.search(t):
        errs.append(f"unresolved placeholder {PLACEHOLDER.search(t).group()}")
    if red in ("x", "ambas"):
        if x_length(t) > 280:
            errs.append(f"{x_length(t)} characters, over 280 for X")
        img = base / post.get("image", "")
        if not img.is_file():
            errs.append(f"image not found: {post.get('image')}")
        elif img.stat().st_size > 5 * 1024 * 1024:
            errs.append("image over 5 MB for X")
    if red in ("ig", "ambas") and not post.get("image_url_jpg"):
        errs.append("missing image_url_jpg (public JPEG URL) for Instagram")
    if errs:
        die("nothing was published:\n  " + "\n  ".join(errs))


def main() -> None:
    a = sys.argv[1:]
    if a[:1] == ["check"]:
        if os.environ.get("X_API_KEY"):
            me = x_me().get("data", {})
            print(f"X: OK, posting as @{me.get('username')}")
        else:
            print("X: credentials not set")
        if os.environ.get("IG_ACCESS_TOKEN"):
            me = ig_me()
            print(f"Instagram: OK, posting as @{me.get('username')} ({me.get('account_type')})")
        else:
            print("Instagram: credentials not set")
    elif a[:1] == ["ig-refresh"]:
        ig_refresh()
    elif len(a) >= 2 and a[0] == "publish":
        post = json.loads(Path(a[1]).read_text(encoding="utf-8"))
        red = a[a.index("--red") + 1] if "--red" in a else "ambas"
        if red not in ("x", "ig", "ambas"):
            die("--red must be x, ig or ambas")
        base = Path.cwd()
        validate(post, red, base)
        if "--confirmo" not in a:
            print(f"DRY RUN (nothing published). Would publish on {red}:\n---\n{post['text']}\n---")
            print(f"X image: {post.get('image')} | Instagram image URL: {post.get('image_url_jpg')}")
            print("Add --confirmo only after Betza says yes for this post and this network.")
            return
        if red in ("x", "ambas"):
            tid = x_publish(post, base)
            print(f"X: published https://x.com/i/web/status/{tid}")
        if red in ("ig", "ambas"):
            mid = ig_publish(post)
            print(f"Instagram: published, media id {mid}")
    else:
        print(__doc__)
        sys.exit(2)


if __name__ == "__main__":
    main()
