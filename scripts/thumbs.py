"""Thumbnails v4 (Dec 2026): one spec -> every cover, a different look on every post.

Usage:  python3 scripts/thumbs.py public/social/<folder>/thumb.json

Writes, from the same design:
  <folder>/cover.jpg        1080x1920  Reel first frame + Instagram Reel cover + FB Reel thumbnail
                                       (and the YouTube Short frame: reel.py opens on it)
  <folder>/thumb_feed.jpg   1080x1350  carousel slide 1 (slides.py uses it as ig1.jpg automatically)
  <folder>/yt.jpg           1280x720   YouTube thumbnail (long videos / manual upload)
  public/<slug>/cover.jpg   1200x1200  blog cover: og:image (Google, WhatsApp), LinkedIn, Telegram
                                       (build.py also re-renders it from thumb.json)

thumb.json fields (all text short, plain Hinglish, NO emoji, NO arrow characters):
  "slug":     article slug (required)
  "layout":   pick the one that matches the WINNING thumbnail pattern in today's viral research:
     big_number : tag + headline + one giant labelled number           ("big number")
     versus     : tag + headline + two labelled boxes A vs B            ("before vs after", "X vs Y")
     strike     : tag + headline + old value struck out, new value      ("limit badli", "rule change")
     list       : tag + headline + 3-4 rows "label .... value"          ("N changes", "listicle")
     news       : full-width coloured band + headline panel + number    ("news headline", "badi khabar")
     question   : big question + answer number in a stamp               ("question + answer")
  "theme":    "auto" (default: rotates, never the same as the last 2 posts) or one of THEMES below
  "tag":      2-4 words, WHO it is for ("PF wale dhyan do", "35 saal ke ho?")
  "headline": 4-9 words, the consequence with the number; wrap the highlight in *stars*
  "number", "number_label"      (big_number, news, question)
  "a": ["label","value"], "b": ["label","value"]   (versus; b is the winner/shock side)
  "old", "new", "strike_label"  (strike)
  "items": [["label","value"], ...] 3-4 rows       (list)
  "sub":      optional small line under everything ("Zyadatar log ye miss karte hain")
"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"

THEMES = {
    # bg, text, highlight bg, highlight text, tag bg, tag text, panel, panel text, number, muted
    "night_yellow": dict(bg=(12, 14, 13), fg=(255, 255, 255), hl=(255, 210, 48), hlf=(12, 14, 13),
                         tag=(226, 45, 45), tagf=(255, 255, 255), pan=(44, 48, 46), panf=(255, 255, 255),
                         num=(255, 210, 48), mut=(170, 176, 172)),
    "news_red": dict(bg=(176, 18, 24), fg=(255, 255, 255), hl=(255, 222, 0), hlf=(20, 20, 20),
                     tag=(255, 222, 0), tagf=(20, 20, 20), pan=(255, 255, 255), panf=(20, 20, 20),
                     num=(255, 222, 0), mut=(255, 205, 205)),
    "white_red": dict(bg=(250, 250, 247), fg=(18, 18, 18), hl=(214, 30, 36), hlf=(255, 255, 255),
                      tag=(18, 18, 18), tagf=(255, 255, 255), pan=(255, 236, 160), panf=(18, 18, 18),
                      num=(214, 30, 36), mut=(110, 110, 110)),
    "navy_gold": dict(bg=(10, 26, 64), fg=(255, 255, 255), hl=(255, 196, 37), hlf=(10, 26, 64),
                      tag=(0, 168, 107), tagf=(255, 255, 255), pan=(255, 255, 255), panf=(10, 26, 64),
                      num=(255, 196, 37), mut=(170, 186, 220)),
    "money_green": dict(bg=(6, 78, 52), fg=(255, 255, 255), hl=(255, 255, 255), hlf=(6, 78, 52),
                        tag=(255, 214, 10), tagf=(6, 40, 28), pan=(255, 214, 10), panf=(6, 40, 28),
                        num=(255, 214, 10), mut=(170, 220, 196)),
    "yellow_black": dict(bg=(255, 207, 0), fg=(15, 15, 15), hl=(15, 15, 15), hlf=(255, 207, 0),
                         tag=(214, 30, 36), tagf=(255, 255, 255), pan=(15, 15, 15), panf=(255, 255, 255),
                         num=(214, 30, 36), mut=(70, 60, 0)),
}
LAYOUTS = ["big_number", "versus", "strike", "list", "news", "question"]


def F(w, s):
    n = {"b": "Poppins_900Black.ttf", "x": "Poppins_800ExtraBold.ttf",
         "s": "Poppins_600SemiBold.ttf", "r": "Poppins_400Regular.ttf"}[w]
    return ImageFont.truetype(str(FONTS / n), max(10, int(s)))


_D = ImageDraw.Draw(Image.new("RGB", (10, 10)))


def tl(t, f):
    return _D.textlength(t, font=f)


def fit_size(text, w, start, weight="b", minimum=24):
    s = start
    while s > minimum and tl(text, F(weight, s)) > w:
        s -= 2
    return s


def parse_hl(text):
    words, on = [], False
    for raw in text.split():
        if raw.startswith("*"):
            on = True
        words.append((raw.strip("*"), on))
        if raw.endswith("*"):
            on = False
    return words


def wrap_words(words, f, w):
    lines, cur = [], []
    for wd in words:
        t = " ".join(x for x, _ in cur + [wd])
        if tl(t, f) <= w or not cur:
            cur.append(wd)
        else:
            lines.append(cur)
            cur = [wd]
    if cur:
        lines.append(cur)
    return lines


# ---------- blocks: each returns an RGBA image of the given width ----------

def blk_tag(text, w, s, T, align="center"):
    f = F("x", 44 * s)
    t = text.upper()
    f = F("x", fit_size(t, w - 60 * s, 44 * s, "x"))
    tw = tl(t, f)
    h = int(f.size * 1.75)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0 = (w - tw) / 2 - 28 * s if align == "center" else 0
    d.rounded_rectangle((x0, 0, x0 + tw + 56 * s, h), int(12 * s), fill=T["tag"])
    d.text((x0 + 28 * s, h / 2), t, font=f, fill=T["tagf"], anchor="lm")
    return im


def blk_headline(text, w, s, T, align="center", size=118, max_lines=3, color=None, hl=None, hlf=None):
    words = parse_hl(text)
    size = size * s
    while True:
        f = F("b", size)
        lines = wrap_words(words, f, w)
        if (len(lines) <= max_lines and all(tl(" ".join(x for x, _ in ln), f) <= w for ln in lines)) or size < 30:
            break
        size -= 4
    lh = int(size * 1.25)
    pad = 12 * s

    def line_w(ln):
        t = tl(" ".join(x for x, _ in ln), f)
        runs = sum(1 for i, (_, h) in enumerate(ln) if h and (i == 0 or not ln[i - 1][1]))
        return t + runs * 2 * pad

    while any(line_w(ln) > w for ln in lines) and size > 30:
        size -= 4
        f = F("b", size)
        lines = wrap_words(words, f, w - 4 * pad)
        lh = int(size * 1.25)
    im = Image.new("RGBA", (w, lh * len(lines) + int(size * 0.2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    sp_w = tl(" ", f)
    y = 0
    for ln in lines:
        x = (w - line_w(ln)) / 2 if align == "center" else 0
        i = 0
        while i < len(ln):
            h = ln[i][1]
            j = i
            while j < len(ln) and ln[j][1] == h:
                j += 1
            t = " ".join(x_ for x_, _ in ln[i:j])
            tw_ = tl(t, f)
            if h:
                d.rectangle((x, y + size * 0.10, x + tw_ + 2 * pad, y + size * 1.28), fill=hl or T["hl"])
                d.text((x + pad, y), t, font=f, fill=hlf or T["hlf"])
                x += tw_ + 2 * pad
            else:
                d.text((x, y), t, font=f, fill=color or T["fg"])
                x += tw_
            x += sp_w
            i = j
        y += lh
    return im


def blk_number(num, label, w, s, T, align="center", size=230):
    sz = fit_size(num, w, size * s, "b")
    f = F("b", sz)
    lab_im = blk_text(label, w, s, T["fg"], 50, "x", align) if label else None
    h = int(sz * 1.08) + (lab_im.height + int(10 * s) if lab_im else 0)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = (w - tl(num, f)) / 2 if align == "center" else 0
    d.text((x, -sz * 0.1), num, font=f, fill=T["num"])
    if lab_im:
        im.alpha_composite(lab_im, (0, int(sz * 1.0)))
    return im


def blk_text(text, w, s, color, size=40, weight="s", align="center", max_lines=2):
    size = size * s
    while True:
        f = F(weight, size)
        lines = wrap_words([(x, False) for x in text.split()], f, w)
        if len(lines) <= max_lines or size < 20:
            break
        size -= 2
    lh = int(size * 1.25)
    im = Image.new("RGBA", (w, lh * len(lines)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        t = " ".join(x for x, _ in ln)
        x = (w - tl(t, f)) / 2 if align == "center" else 0
        d.text((x, i * lh), t, font=f, fill=color)
    return im


def blk_versus(a, b, w, s, T):
    gap = int(40 * s)
    bw = (w - gap) // 2
    bh = int(390 * s)
    im = Image.new("RGBA", (w, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k, (lab, val) in enumerate([a, b]):
        x0 = 0 if k == 0 else bw + gap
        fill, col = (T["pan"], T["panf"]) if k == 0 else (T["hl"], T["hlf"])
        d.rounded_rectangle((x0, 0, x0 + bw, bh), int(26 * s), fill=fill)
        r = int(56 * s)
        inner = bw - r - 40 * s
        cx_ = x0 + (bw - r) / 2 if k == 0 else x0 + r + (bw - r) / 2
        lf = F("x", fit_size(lab, inner, 44 * s, "x"))
        d.text((cx_, bh * 0.25), lab, font=lf, fill=col, anchor="mm")
        vf = F("b", fit_size(val, inner, 130 * s, "b"))
        d.text((cx_, bh * 0.62), val, font=vf, fill=col, anchor="mm")
    r = int(56 * s)
    cx, cy = w / 2, bh / 2
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=T["tag"])
    d.text((cx, cy), "VS", font=F("b", 46 * s), fill=T["tagf"], anchor="mm")
    return im


def blk_strike(old, new, label, w, s, T):
    k = 1.0
    while True:
        of, nf = F("b", 130 * s * k), F("b", 190 * s * k)
        if tl(old, of) + tl(new, nf) + 110 * s <= w or k < 0.3:
            break
        k -= 0.04
    lab = blk_text(label, w, s, T["fg"], 46, "x") if label else None
    h = int(nf.size * 1.15) + (lab.height + int(16 * s) if lab else 0)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ow, nw = tl(old, of), tl(new, nf)
    gap = 50 * s
    x = (w - ow - gap - nw) / 2
    cy = nf.size * 0.58
    d.text((x, cy), old, font=of, fill=T["mut"], anchor="lm")
    d.line((x - 8 * s, cy + 4 * s, x + ow + 8 * s, cy - 4 * s), fill=T["tag"], width=int(14 * s))
    nx = x + ow + gap
    d.rounded_rectangle((nx - 20 * s, cy - nf.size * 0.62, nx + nw + 20 * s, cy + nf.size * 0.55),
                        int(20 * s), fill=T["hl"])
    d.text((nx, cy), new, font=nf, fill=T["hlf"], anchor="lm")
    if lab:
        im.alpha_composite(lab, (0, int(nf.size * 1.15) + int(16 * s)))
    return im


def blk_list(items, w, s, T):
    items = items[:4]
    rh = int(118 * s)
    gap = int(16 * s)
    im = Image.new("RGBA", (w, len(items) * (rh + gap)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, (lab, val) in enumerate(items):
        y = i * (rh + gap)
        last = i == len(items) - 1
        fill, col = (T["hl"], T["hlf"]) if last else (T["pan"], T["panf"])
        d.rounded_rectangle((0, y, w, y + rh), int(18 * s), fill=fill)
        vf = F("b", fit_size(val, w * 0.4, 66 * s, "b"))
        vw = tl(val, vf)
        lf = F("x", fit_size(lab, w - vw - 90 * s, 46 * s, "x"))
        d.text((30 * s, y + rh / 2), lab, font=lf, fill=col, anchor="lm")
        d.text((w - 30 * s, y + rh / 2), val, font=vf, fill=col, anchor="rm")
    return im


def blk_band(text, w, s, T):
    f = F("b", fit_size(text.upper(), w - 80 * s, 76 * s, "b"))
    h = int(f.size * 1.7)
    im = Image.new("RGBA", (w, h), T["tag"] + (255,))
    ImageDraw.Draw(im).text((w / 2, h / 2), text.upper(), font=f, fill=T["tagf"], anchor="mm")
    return im


def blk_panel(inner, w, s, T, pad=34):
    p = int(pad * s)
    im = Image.new("RGBA", (w, inner.height + 2 * p), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, im.height - 1), int(24 * s), fill=T["pan"])
    im.alpha_composite(inner, ((w - inner.width) // 2, p))
    return im


def blk_stamp(num, label, w, s, T):
    nf = F("b", fit_size(num, w * 0.8, 170 * s, "b"))
    lab = blk_text(label, int(w * 0.8), s, T["hlf"], 42, "x") if label else None
    bw = int(min(w, max(tl(num, nf), lab.width if lab else 0) + 110 * s))
    bh = int(nf.size * 1.2 + (lab.height + 20 * s if lab else 0) + 40 * s)
    im = Image.new("RGBA", (w, bh + int(20 * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0 = (w - bw) / 2
    d.rounded_rectangle((x0 + 12 * s, 14 * s, x0 + bw + 12 * s, bh + 14 * s), int(28 * s), fill=T["tag"])
    d.rounded_rectangle((x0, 0, x0 + bw, bh), int(28 * s), fill=T["hl"])
    d.text((w / 2, 20 * s + nf.size * 0.55), num, font=nf, fill=T["hlf"], anchor="mm")
    if lab:
        im.alpha_composite(lab, ((w - lab.width) // 2, int(20 * s + nf.size * 1.15)))
    return im


# ---------- layouts -> list of (block_image, gap_after) ----------

def build_blocks(sp, w, s, T, landscape=False, part="all"):
    """part: all | text (tag+headline) | visual (number/versus/...). Landscape uses text|visual."""
    L = sp["layout"]
    al = "left" if landscape else "center"
    out = []
    want_text = part in ("all", "text")
    want_vis = part in ("all", "visual")
    if want_text:
        if L == "news":
            if sp.get("tag"):
                out.append((blk_band(sp["tag"], w, s, T), 28 * s))
            pan_T = dict(T, fg=T["panf"])
            h = blk_headline(sp["headline"], w - int(70 * s), s, pan_T, "center", 104, 3)
            out.append((blk_panel(h, w, s, T), 36 * s))
        elif L == "question":
            out.append((blk_headline(sp["headline"], w, s, T, al, 132, 3), 44 * s))
        else:
            if sp.get("tag"):
                out.append((blk_tag(sp["tag"], w, s, T, al), 34 * s))
            out.append((blk_headline(sp["headline"], w, s, T, al, 118, 3), 46 * s))
    if want_vis:
        if L in ("big_number", "news") and sp.get("number"):
            out.append((blk_number(sp["number"], sp.get("number_label", ""), w, s, T, "center",
                                   230 if L == "big_number" else 190), 24 * s))
        elif L == "question":
            out.append((blk_stamp(sp["number"], sp.get("number_label", ""), w, s, T), 30 * s))
        elif L == "versus":
            out.append((blk_versus(sp["a"], sp["b"], w, s, T), 30 * s))
        elif L == "strike":
            out.append((blk_strike(sp["old"], sp["new"], sp.get("strike_label", ""), w, s, T), 24 * s))
        elif L == "list":
            out.append((blk_list(sp["items"], w, s, T), 24 * s))
        if sp.get("sub"):
            out.append((blk_text(sp["sub"], w, s, T["mut"], 40, "s"), 0))
    return out


def stack(sp, w, h, T, landscape=False, part="all", start=1.0):
    s = start
    while True:
        blocks = build_blocks(sp, w, s, T, landscape, part)
        total = sum(b.height for b, _ in blocks) + sum(g for _, g in blocks[:-1])
        if total <= h or s < 0.4:
            break
        s -= 0.04
    im = Image.new("RGBA", (w, int(total)), (0, 0, 0, 0))
    y = 0
    for b, g in blocks:
        im.alpha_composite(b, ((w - b.width) // 2, int(y)))
        y += b.height + g
    return im


def canvas(W, H, T, brand_y=None, brand=True):
    im = Image.new("RGBA", (W, H), T["bg"] + (255,))
    if brand:
        d = ImageDraw.Draw(im)
        f = F("s", max(24, W * 0.03))
        d.text((W / 2, brand_y or H - 60), "RETIREMENT PLAN KARO", font=f, fill=T["mut"], anchor="mm")
    return im


def faces():
    fs = sorted((ROOT / "assets/brand/faces").glob("face_*.png"))
    old = ROOT / "assets/brand/face.png"
    return fs or ([old] if old.exists() else [])


def pick_face(folder):
    fs = faces()
    if not fs:
        return None
    n = len(list((ROOT / "public/social").glob("*/thumb.json")))
    return Image.open(fs[n % len(fs)]).convert("RGBA")


def with_face(sp, T, W, H, face, text_box, face_h, brand_y):
    """Viral-Reel style: tag + headline (+ number) on top, the owner big at the bottom centre."""
    im = canvas(W, H, T, brand_y, brand=False)
    d = ImageDraw.Draw(im)
    # soft spotlight behind the person
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse((W * 0.08, H - face_h * 1.05, W * 0.92, H + face_h * 0.4), fill=T["hl"] + (70,))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    fc = face.copy(); fc.thumbnail((int(W * 0.95), face_h))
    im.alpha_composite(fc, ((W - fc.width) // 2, H - fc.height))
    sp2 = {k: v for k, v in sp.items() if k != "sub"}
    x0, y0, x1, y1 = text_box
    st = stack(sp2, x1 - x0, y1 - y0, T, start=1.25)
    im.alpha_composite(st, (x0, y0))
    d.text((W / 2, 40 + W * 0.02), "RETIREMENT PLAN KARO", font=F("s", max(22, W * 0.026)), fill=T["mut"], anchor="mm")
    return im


def face_paste(im, box_bottom, max_wh):
    return False


def render_vertical(sp, T, W, H, box, brand_y):
    im = canvas(W, H, T, brand_y)
    x0, y0, x1, y1 = box
    st = stack(sp, x1 - x0, y1 - y0, T, start=1.3)
    im.alpha_composite(st, (x0, y0 + (y1 - y0 - st.height) // 2))
    return im.convert("RGB")


def render_landscape(sp, T, W=1280, H=720):
    im = canvas(W, H, T, H - 34)
    pad = 56
    lw = int(W * (0.52 if sp["layout"] in ("big_number", "question", "news") else 0.45))
    txt = stack(sp, lw - pad, H - 2 * pad - 40, T, True, "text")
    vis = stack(sp, W - lw - pad - 40, H - 2 * pad - 40, T, True, "visual")
    im.alpha_composite(txt, (pad, (H - 40 - txt.height) // 2))
    im.alpha_composite(vis, (lw + 40, (H - 40 - vis.height) // 2))
    return im.convert("RGB")


def pick_theme(sp, folder):
    t = sp.get("theme", "auto")
    if t in THEMES:
        return t
    recent = []
    for p in sorted((ROOT / "public/social").glob("*/thumb.json")):
        if p.parent == folder:
            continue
        try:
            recent.append(json.loads(p.read_text(encoding="utf-8")).get("_theme_used"))
        except Exception:
            pass
    last2 = set(recent[-2:])
    names = list(THEMES)
    start = (names.index(recent[-1]) + 1) if recent and recent[-1] in names else 0
    for k in range(len(names)):
        n = names[(start + k) % len(names)]
        if n not in last2:
            return n
    return names[0]


def recent_layouts(folder, n=2):
    out = []
    for p in sorted((ROOT / "public/social").glob("*/thumb.json")):
        if p.parent != folder:
            try:
                out.append(json.loads(p.read_text(encoding="utf-8")).get("layout"))
            except Exception:
                pass
    return out[-n:]


def render_blog_cover(sp, out_path):
    T = THEMES[sp.get("_theme_used") or "night_yellow"]
    im = render_vertical(sp, T, 1200, 1200, (70, 70, 1130, 1090), 1145)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, "JPEG", quality=90)
    return im


def main(spec_path):
    spec_path = Path(spec_path).resolve()
    folder = spec_path.parent
    sp = json.loads(spec_path.read_text(encoding="utf-8"))
    assert sp.get("layout") in LAYOUTS, f"layout must be one of {LAYOUTS}"
    if sp["layout"] in recent_layouts(folder):
        print(f"note: layout '{sp['layout']}' was used in the last 2 posts; pick another if the research allows")
    theme = pick_theme(sp, folder)
    sp["_theme_used"] = theme
    spec_path.write_text(json.dumps(sp, ensure_ascii=False, indent=1), encoding="utf-8")
    T = THEMES[theme]
    face = pick_face(folder)
    if face is not None:
        reel = with_face(sp, T, 1080, 1920, face, (50, 230, 1030, 1000), 1000, 1880)
        feed = with_face(sp, T, 1080, 1350, face, (50, 110, 1030, 720), 660, 1300)
    else:
        reel = render_vertical(sp, T, 1080, 1920, (60, 300, 1020, 1560), 1610).convert("RGBA")
        feed = canvas(1080, 1350, T, 1290)
        st = stack(sp, 960, 1150, T, start=1.2)
        feed.alpha_composite(st, (60, 70 + (1150 - st.height) // 2))
    reel.convert("RGB").save(folder / "cover.jpg", "JPEG", quality=92)
    d = ImageDraw.Draw(feed)
    d.text((1020, 1290), "Swipe karein  >", font=F("x", 30), fill=T["num"], anchor="rm")
    feed.convert("RGB").save(folder / "thumb_feed.jpg", "JPEG", quality=92)
    if (folder / "ig1.jpg").exists():
        feed.convert("RGB").save(folder / "ig1.jpg", "JPEG", quality=92)
    render_landscape(sp, T).save(folder / "yt.jpg", "JPEG", quality=92)
    render_blog_cover(sp, ROOT / "public" / sp["slug"] / "cover.jpg")
    print(f"theme={theme} layout={sp['layout']}")
    for n in ("cover.jpg", "thumb_feed.jpg", "yt.jpg"):
        print(folder / n)
    print(ROOT / "public" / sp["slug"] / "cover.jpg")


if __name__ == "__main__":
    main(sys.argv[1])
