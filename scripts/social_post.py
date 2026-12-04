"""Post the day's carousel (and Reel) to Instagram and the Facebook Page
using Meta's free Graph API. Runs inside GitHub Actions.

Reads public/social/<date>/post.json (written by the daily content task):
{
  "slug": "...",
  "images": ["https://www.retirementplankaro.com/blog/social/<date>/ig1.jpg", ...],
  "video": "https://www.retirementplankaro.com/blog/social/<date>/<name>.mp4",   (optional)
  "ig_caption": "...",
  "fb_message": "...",
  "reel_caption": "..."        (optional; posts the video as an IG + FB Reel)
}

Writes social-log/<date>.json with what was posted, so nothing is posted twice.
Needs secret META_PAGE_TOKEN (a non-expiring Page access token).
"""
import json
import os
import pathlib
import sys
import time

import requests

ROOT = pathlib.Path(__file__).resolve().parent.parent
GRAPH = "https://graph.facebook.com/" + os.environ.get("GRAPH_VERSION", "v27.0")
PAGE_ID = os.environ.get("FB_PAGE_ID", "1521147887744395")
TOKEN = os.environ.get("META_PAGE_TOKEN", "").strip()
META_ERROR = None  # set when the Meta token check fails; Telegram/Threads still post
META_TASKS = {"instagram", "facebook", "instagram_reel", "facebook_video"}


def log(*a):
    print(*a, flush=True)


def api(method, path, **params):
    params["access_token"] = TOKEN
    for attempt in range(3):
        r = requests.request(method, f"{GRAPH}/{path}", data=params if method == "POST" else None,
                             params=params if method == "GET" else None, timeout=120)
        try:
            body = r.json()
        except ValueError:
            body = {"raw": r.text}
        if r.ok and "error" not in body:
            return body
        err = body.get("error", body)
        # transient errors: retry
        if isinstance(err, dict) and (err.get("is_transient") or err.get("code") in (1, 2, 4, 17, 341)):
            time.sleep(20 * (attempt + 1))
            continue
        msg = err.get("message", str(err)) if isinstance(err, dict) else str(err)
        raise RuntimeError(f"{path}: {msg}")
    raise RuntimeError(f"{path}: Meta busy, tried 3 times")


def wait_url(url, minutes=12):
    """Wait until the file is really live. Cloudflare Pages answers 200 with an
    HTML page for files that are not deployed yet, so check the content type too."""
    want = "video/" if url.lower().endswith((".mp4", ".mov")) else "image/"
    end = time.time() + minutes * 60
    while time.time() < end:
        try:
            r = requests.get(url, timeout=30, allow_redirects=True, stream=True)
            ctype = r.headers.get("content-type", "")
            r.close()
            if r.status_code == 200 and ctype.startswith(want):
                return True
        except requests.RequestException:
            pass
        log("waiting for blog deploy:", url)
        time.sleep(30)
    return False


def wait_container(cid, minutes=10):
    end = time.time() + minutes * 60
    while time.time() < end:
        st = api("GET", cid, fields="status_code,status").get("status_code")
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram could not process the media ({st})")
        time.sleep(10)
    raise RuntimeError("Instagram media processing timed out")


def ig_user_id():
    env = os.environ.get("IG_USER_ID", "").strip()
    if env:
        return env
    acc = api("GET", PAGE_ID, fields="instagram_business_account").get("instagram_business_account")
    if not acc:
        raise RuntimeError("Instagram account is not linked to the Facebook Page")
    return acc["id"]


def post_instagram_carousel(ig, images, caption):
    children = []
    for url in images[:10]:
        c = api("POST", f"{ig}/media", image_url=url, is_carousel_item="true")
        children.append(c["id"])
    for c in children:
        wait_container(c)
    car = api("POST", f"{ig}/media", media_type="CAROUSEL", children=",".join(children), caption=caption)
    wait_container(car["id"])
    pub = api("POST", f"{ig}/media_publish", creation_id=car["id"])
    link = api("GET", pub["id"], fields="permalink").get("permalink")
    return {"id": pub["id"], "url": link or "https://www.instagram.com/retirementplankaro/"}


def cover_for(video):
    """cover.jpg made by reel.py next to short.mp4, if it is live."""
    url = video.rsplit("/", 1)[0] + "/cover.jpg"
    try:
        r = requests.get(url, timeout=30)
        if r.ok and r.headers.get("content-type", "").startswith("image/"):
            return url, r.content
    except requests.RequestException:
        pass
    return None, None


def post_instagram_reel(ig, video, caption):
    cover, _ = cover_for(video)
    extra = {"cover_url": cover} if cover else {"thumb_offset": "0"}
    c = api("POST", f"{ig}/media", media_type="REELS", video_url=video, caption=caption, share_to_feed="true", **extra)
    wait_container(c["id"], minutes=15)
    pub = api("POST", f"{ig}/media_publish", creation_id=c["id"])
    link = api("GET", pub["id"], fields="permalink").get("permalink")
    return {"id": pub["id"], "url": link or "https://www.instagram.com/retirementplankaro/reels/"}


def post_facebook_photos(images, message):
    ids = []
    for url in images[:10]:
        p = api("POST", f"{PAGE_ID}/photos", url=url, published="false")
        ids.append(p["id"])
    params = {"message": message}
    for i, pid in enumerate(ids):
        params[f"attached_media[{i}]"] = json.dumps({"media_fbid": pid})
    post = api("POST", f"{PAGE_ID}/feed", **params)
    pid = post["id"]
    return {"id": pid, "url": f"https://www.facebook.com/{pid.replace('_', '/posts/')}"}


def post_facebook_video(video, description, title):
    """Publish the vertical video as a Facebook Page Reel (needs only pages_manage_posts)."""
    start = api("POST", f"{PAGE_ID}/video_reels", upload_phase="start")
    vid = start["video_id"]
    upload_url = start.get("upload_url") or f"https://rupload.facebook.com/video-upload/{GRAPH.rsplit('/', 1)[1]}/{vid}"
    r = requests.post(upload_url, headers={"Authorization": f"OAuth {TOKEN}", "file_url": video}, timeout=300)
    if not r.ok:
        raise RuntimeError(f"Facebook reel upload: {r.text[:200]}")
    api("POST", f"{PAGE_ID}/video_reels", upload_phase="finish", video_id=vid,
        video_state="PUBLISHED", description=description, title=title[:250])
    _, img = cover_for(video)
    if img:
        try:
            requests.post(f"{GRAPH}/{vid}/thumbnails", timeout=120,
                          data={"access_token": TOKEN, "is_preferred": "true"},
                          files={"source": ("cover.jpg", img, "image/jpeg")})
        except requests.RequestException as e:
            log("facebook thumbnail skipped:", e)
    return {"id": vid, "url": f"https://www.facebook.com/reel/{vid}"}


# ---------- Telegram channel (free Bot API) ----------
TG_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
TG_CHAT = os.environ.get("TELEGRAM_CHAT", "").strip()


def social_text(spec, source, limit):
    """Reuse the Facebook text with this platform's UTM source, trimmed to the platform limit."""
    text = spec.get(f"{source}_text") or spec.get("fb_message", "")
    text = text.replace("utm_source=facebook", f"utm_source={source}")
    if len(text) > limit:
        text = text[: limit - 1].rsplit("\n", 1)[0].rstrip() + "\u2026"
    return text


def _fetch_image(urls, tries=20):
    """Download the first URL that returns a real image; wait for Cloudflare deploy."""
    import time
    for _ in range(tries):
        for u in urls:
            try:
                g = requests.get(u, timeout=30)
                if g.ok and g.headers.get("content-type", "").startswith("image/"):
                    return g.content
            except requests.RequestException:
                pass
        time.sleep(15)
    return None


def post_telegram(spec, images):
    cover = f"https://www.retirementplankaro.com/blog/{spec['slug']}/cover.jpg"
    data = _fetch_image([cover] + list(images[:1]))
    cap = social_text(spec, "telegram", 1024)
    if data:
        r = requests.post(f"https://api.telegram.org/bot{TG_TOKEN}/sendPhoto", timeout=60,
                          data={"chat_id": TG_CHAT, "caption": cap},
                          files={"photo": ("cover.jpg", data, "image/jpeg")})
    else:
        r = requests.post(f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage", timeout=60,
                          data={"chat_id": TG_CHAT, "text": cap})
    if True:
        body = r.json()
        if not body.get("ok"):
            raise RuntimeError(f"Telegram: {body.get('description', body)}")
    msg = body["result"]
    chat = msg["chat"].get("username")
    url = f"https://t.me/{chat}/{msg['message_id']}" if chat else "Telegram channel"
    return {"id": str(msg["message_id"]), "url": url}


# ---------- Threads (free Threads API) ----------
THREADS = "https://graph.threads.net/v1.0"
THREADS_SECRET = os.environ.get("THREADS_TOKEN", "").strip()
THREADS_STORE = ROOT / "social-log" / "threads_token.enc"
_threads_token = None


def _fernet():
    import base64, hashlib
    from cryptography.fernet import Fernet
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(("rpk:" + THREADS_SECRET).encode()).digest()))


def threads_token():
    """Long-lived Threads tokens last 60 days; refresh on every run and keep the newest one encrypted in the repo."""
    global _threads_token
    if _threads_token:
        return _threads_token
    tok = THREADS_SECRET
    if THREADS_STORE.exists():
        try:
            tok = _fernet().decrypt(THREADS_STORE.read_bytes()).decode()
        except Exception:
            tok = THREADS_SECRET
    try:
        r = requests.get("https://graph.threads.net/refresh_access_token",
                         params={"grant_type": "th_refresh_token", "access_token": tok}, timeout=60).json()
        if r.get("access_token"):
            tok = r["access_token"]
            THREADS_STORE.parent.mkdir(exist_ok=True)
            THREADS_STORE.write_bytes(_fernet().encrypt(tok.encode()))
    except Exception as e:
        log("threads token refresh skipped:", e)
    _threads_token = tok
    return tok


def threads_api(method, path, **params):
    params["access_token"] = threads_token()
    r = requests.request(method, f"{THREADS}/{path}", timeout=120,
                         data=params if method == "POST" else None, params=params if method == "GET" else None)
    body = r.json()
    if not r.ok or "error" in body:
        err = body.get("error", body)
        raise RuntimeError(f"Threads {path}: {err.get('message', err) if isinstance(err, dict) else err}")
    return body


def threads_wait(cid):
    for _ in range(40):
        st = threads_api("GET", cid, fields="status,error_message")
        if st.get("status") == "FINISHED":
            return
        if st.get("status") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Threads media {st.get('status')}: {st.get('error_message', '')}")
        time.sleep(10)
    raise RuntimeError("Threads media processing timed out")


def post_threads(spec, images):
    uid = threads_api("GET", "me", fields="id,username")
    text = social_text(spec, "threads", 500)
    kids = []
    for url in images[:20]:
        kids.append(threads_api("POST", f"{uid['id']}/threads", media_type="IMAGE",
                                image_url=url, is_carousel_item="true")["id"])
    for k in kids:
        threads_wait(k)
    car = threads_api("POST", f"{uid['id']}/threads", media_type="CAROUSEL", children=",".join(kids), text=text)
    threads_wait(car["id"])
    pub = threads_api("POST", f"{uid['id']}/threads_publish", creation_id=car["id"])
    link = threads_api("GET", pub["id"], fields="permalink").get("permalink")
    return {"id": pub["id"], "url": link or f"https://www.threads.com/@{uid.get('username', '')}"}


def resolve_page_token():
    """Accept either a Page token or a User token in META_PAGE_TOKEN; always post with the Page token."""
    global TOKEN
    me = api("GET", "me", fields="id,name")
    if me.get("id") == PAGE_ID:
        log("Token type: Page")
        return
    page = api("GET", PAGE_ID, fields="access_token,name")
    if not page.get("access_token"):
        raise SystemExit("Token cannot manage the Facebook Page")
    TOKEN = page["access_token"]
    log("Token type: User -> using Page token for", page.get("name"))


def main():
    """Post every public/social/<folder>/post.json (e.g. 2026-11-27 and 2026-11-27-night).
    Already-posted platforms are skipped using social-log/<folder>.json."""
    # A Meta (Facebook/Instagram) problem must not stop Telegram and Threads:
    # remember the error, mark only the Meta platforms as failed, and carry on.
    global META_ERROR
    if not TOKEN:
        META_ERROR = "META_PAGE_TOKEN secret is not set"
        log(META_ERROR + "; Instagram/Facebook skipped, other platforms continue.")
    else:
        try:
            resolve_page_token()
        except (Exception, SystemExit) as e:
            META_ERROR = f"Facebook token: {e}"[:300]
            log(f"{META_ERROR}; Instagram/Facebook skipped, other platforms continue.")
    wanted = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else None
    folders = sorted(p.parent.name for p in (ROOT / "public" / "social").glob("*/post.json"))
    if wanted:
        folders = [f for f in folders if f == wanted]
    if not folders:
        log("No post.json found; nothing to post.")
    for folder in folders:
        log(f"== {folder} ==")
        post_folder(folder)


def post_folder(date):
    spec_file = ROOT / "public" / "social" / date / "post.json"
    spec = json.loads(spec_file.read_text(encoding="utf-8"))
    log_file = ROOT / "social-log" / f"{date}.json"
    done = json.loads(log_file.read_text()) if log_file.exists() else {}
    done["date"] = date
    done["slug"] = spec.get("slug")

    images = spec.get("images", [])
    video = spec.get("video")
    for url in images:
        if not wait_url(url):
            raise SystemExit(f"Blog file never went live: {url}; not posting.")
    if video and not wait_url(video, minutes=6):
        log("video not live yet:", video)
    time.sleep(20)  # let every Cloudflare edge pick up the new files

    ig = None
    tasks = []
    cfg_file = ROOT / "data" / "social_config.json"
    cfg = json.loads(cfg_file.read_text()) if cfg_file.exists() else {}
    ig_on = cfg.get("instagram", True)
    if not ig_on:
        log("instagram: OFF (owner posts on Instagram manually; data/social_config.json)")
    if len(images) >= 2:
        if ig_on:
            tasks.append(("instagram", lambda: post_instagram_carousel(ig, images, spec["ig_caption"])))
        tasks.append(("facebook", lambda: post_facebook_photos(images, spec["fb_message"])))
    if video and spec.get("reel_caption"):
        if ig_on:
            tasks.append(("instagram_reel", lambda: post_instagram_reel(ig, video, spec["reel_caption"])))
        if os.environ.get("FB_VIDEO") == "1":  # needs publish_video permission; off for now
          tasks.append(("facebook_video", lambda: post_facebook_video(
            video, spec.get("fb_video_description", spec["reel_caption"]), spec.get("video_title", spec.get("slug", "")))))

    if TG_TOKEN and TG_CHAT and images:
        tasks.append(("telegram", lambda: post_telegram(spec, images)))
    if THREADS_SECRET and len(images) >= 2:
        tasks.append(("threads", lambda: post_threads(spec, images)))

    for name, fn in tasks:
        if done.get(name, {}).get("ok"):
            log(f"{name}: already posted, skipping")
            continue
        if META_ERROR and name in META_TASKS:
            done[name] = {"ok": False, "error": META_ERROR}
            log(f"{name}: SKIPPED ({META_ERROR})")
            continue
        try:
            if ig is None and name.startswith("instagram"):
                ig = ig_user_id()
            res = fn()
            done[name] = {"ok": True, **res}
            log(f"{name}: posted {res['url']}")
        except Exception as e:  # keep going with other platforms
            done[name] = {"ok": False, "error": str(e)[:300]}
            log(f"{name}: FAILED {e}")

    log_file.parent.mkdir(exist_ok=True)
    log_file.write_text(json.dumps(done, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
