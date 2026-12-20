"""Thumbnails v5 (owner approved 10 Dec 2026): one spec -> every cover.

Style: glowing gradient background with soft light rays, a red "who is it for" tag,
one white line, one tilted highlight sticker, ONE giant outlined number (or a
labelled A vs B / struck-out old value / short list), a white label sticker.
Few words, very high contrast. No photos, no emoji, no cartoons.
COLOUR RULE (owner): every post gets a different colour theme, and no theme may
repeat within the previous 7 posts (10 themes rotate; see pick_theme).

Usage:  python3 scripts/thumbs.py public/social/<folder>/thumb.json

Writes, from the same design:
  <folder>/cover.jpg        1080x1920  Reel / Short first frame + Instagram Reel cover + FB Reel thumbnail
  <folder>/thumb_feed.jpg   1080x1350  carousel slide 1 (slides.py uses it as ig1.jpg automatically)
  <folder>/yt.jpg           1280x720   YouTube thumbnail (manual upload / long videos)
  public/<slug>/cover.jpg   1200x1200  blog cover: og:image, LinkedIn, Telegram (build.py re-renders it)

thumb.json fields (short plain Hinglish, NO emoji, NO arrow characters):
  "slug":     article slug (required)
  "layout":   the WINNING pattern in today's viral research:
     big_number : giant number + label sticker                        ("big number")
     versus     : two labelled boxes A vs B                           ("before vs after", "X vs Y")
     strike     : old value struck out above, new value giant         ("rule change", "limit badli")
     list       : 3-4 rows "label  value" in a dark panel             ("N changes")
     news       : like big_number, tag reads like a headline band     ("badi khabar")
     question   : like big_number, l2 is the question, number = answer
  "theme":    "auto" (default) or one of THEMES; auto never repeats a theme used in the last 7 posts
  "tag":      2-4 words, WHO it is for ("SIP karte ho?", "PF wale dhyan do")
  "l1":       white line, 2-5 words ("1 Crore kitne")          } if missing, taken from "headline":
  "l2":       highlight sticker, 2-4 words ("saal mein?")       } text outside *stars* = l1, inside = l2
  "number", "number_label"            (big_number, news, question, strike: number = new value)
  "old"                               (strike: the old value, shown struck out)
  "a": ["label","value"], "b": ["label","value"]   (versus; b = the shock / winner side)
  "items": [["label","value"], ...] 3-4 rows       (list)
  "chart": true                        optional rising bar chart behind the number (growth topics)
Keep the total text on a cover under ~15 words. Every number needs its label.
"""
import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
LAYOUTS = ["big_number", "versus", "strike", "list", "news", "question"]
REPEAT_GAP = 7   # a theme may not appear again within this many previous posts

# c1 = glow centre, c2 = edges, hl = highlight sticker, hlf = its text, tag = tag pill,
# tagf = tag text, num = giant number fill
THEMES = {
    "royal_blue":   dict(c1=(26, 70, 170), c2=(6, 14, 48), hl=(255, 214, 0), hlf=(12, 12, 12), tag=(230, 36, 44), tagf=(255, 255, 255), num=(255, 214, 0)),
    "jet_black":    dict(c1=(56, 56, 56), c2=(6, 6, 6), hl=(255, 214, 0), hlf=(12, 12, 12), tag=(230, 36, 44), tagf=(255, 255, 255), num=(255, 214, 0)),
    "crimson":      dict(c1=(206, 34, 44), c2=(70, 4, 10), hl=(255, 214, 0), hlf=(12, 12, 12), tag=(18, 18, 18), tagf=(255, 255, 255), num=(255, 214, 0)),
    "emerald":      dict(c1=(12, 128, 84), c2=(2, 30, 20), hl=(255, 214, 0), hlf=(12, 12, 12), tag=(230, 36, 44), tagf=(255, 255, 255), num=(255, 214, 0)),
    "royal_purple": dict(c1=(118, 44, 180), c2=(30, 8, 62), hl=(255, 214, 0), hlf=(12, 12, 12), tag=(255, 64, 129), tagf=(255, 255, 255), num=(255, 214, 0)),
    "sunset_orange": dict(c1=(255, 126, 24), c2=(150, 40, 0), hl=(255, 255, 255), hlf=(20, 20, 20), tag=(18, 18, 18), tagf=(255, 255, 255), num=(255, 255, 255)),
    "deep_teal":    dict(c1=(0, 146, 156), c2=(0, 38, 48), hl=(255, 214, 0), hlf=(12, 12, 12), tag=(230, 36, 44), tagf=(255, 255, 255), num=(255, 214, 0)),
    "maroon_gold":  dict(c1=(128, 22, 44), c2=(40, 4, 12), hl=(255, 190, 40), hlf=(20, 10, 0), tag=(255, 255, 255), tagf=(128, 22, 44), num=(255, 190, 40)),
    "navy_cyan":    dict(c1=(22, 44, 100), c2=(4, 8, 24), hl=(0, 229, 255), hlf=(4, 16, 30), tag=(255, 214, 0), tagf=(12, 12, 12), num=(0, 229, 255)),
    "charcoal_lime": dict(c1=(44, 54, 44), c2=(8, 12, 8), hl=(184, 255, 0), hlf=(12, 20, 0), tag=(230, 36, 44), tagf=(255, 255, 255), num=(184, 255, 0)),
}
# colour families of the older (v4) theme names, so the 7-post rule also counts posts made before v5
OLD_FAMILY = {"night_yellow": "jet_black", "news_red": "crimson", "navy_gold": "royal_blue",
              "money_green": "emerald", "yellow_black": "yellow_black", "white_red": "white_red"}
WHITE, INK = (255, 255, 255), (12, 12, 12)


def F(size, w="900Black"):
    return ImageFont.truetype(str(FONTS / f"Poppins_{w}.ttf"), max(10, int(size)))


def fit(text, maxw, start, w="900Black", minimum=28):
    s = start
    while F(s, w).getlength(text) > maxw and s > minimum:
        s -= 2
    return s


def split_headline(sp):
    if sp.get("l1") or sp.get("l2"):
        return sp.get("l1", ""), sp.get("l2", "")
    h = sp.get("headline", "")
    if "*" in h:
        a, b, c = (h.split("*") + ["", ""])[:3]
        l1, l2 = (a + " " + c).strip(" ,"), b.strip()
        return l1, l2
    words = h.split()
    return " ".join(words[: len(words) // 2]), " ".join(words[len(words) // 2:])


# ---------------- pieces (each returns an RGBA image) ----------------

def shadowed(layer, off=12, blur=7, alpha=0.55):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(layer.split()[3].point(lambda v: int(v * alpha)))
    out = Image.new("RGBA", (layer.width + off + 8, layer.height + off + 8), (0, 0, 0, 0))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)), (off, off))
    out.alpha_composite(layer, (0, 0))
    return out


def sticker(text, size, fill, tf, angle=0.0, padx=34, pady=12, radius=18, upper=False):
    t = text.upper() if upper else text
    f = F(size)
    w = f.getlength(t)
    h = size * 1.18
    L = Image.new("RGBA", (int(w + padx * 2), int(h + pady * 2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, L.width - 1, L.height - 1), radius, fill=fill)
    d.text((padx, pady - size * 0.06), t, font=f, fill=tf)
    out = shadowed(L, 10, 6, 0.5)
    return out.rotate(angle, expand=True, resample=Image.BICUBIC) if angle else out


def outlined(text, size, fill, stroke=None, color=WHITE):
    stroke = stroke or max(4, int(size * 0.045))
    f = F(size)
    w = f.getlength(text)
    L = Image.new("RGBA", (int(w + stroke * 2 + 30), int(size * 1.32 + stroke * 2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.text((stroke + 14, stroke), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=INK)
    return shadowed(L, max(8, int(size * 0.05)), 5, 0.6)


def white_line(text, size):
    f = F(size)
    w = f.getlength(text)
    L = Image.new("RGBA", (int(w + 30), int(size * 1.34)), (0, 0, 0, 0))
    ImageDraw.Draw(L).text((15, 0), text, font=f, fill=WHITE, stroke_width=max(3, size // 30), stroke_fill=INK)
    return shadowed(L, 6, 4, 0.45)


def versus_block(a, b, w, s, T):
    bw, bh, gap = int((w - 40 * s) / 2), int(330 * s), int(40 * s)
    L = Image.new("RGBA", (w, bh + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    for k, (lab, val) in enumerate((a, b)):
        x0 = 0 if k == 0 else bw + gap
        col = WHITE if k == 0 else T["num"]
        d.rounded_rectangle((x0, 0, x0 + bw, bh), int(26 * s), fill=(0, 0, 0, 165), outline=col, width=max(3, int(6 * s)))
        lf = F(fit(lab, bw - 40 * s, 46 * s, "800ExtraBold"), "800ExtraBold")
        d.text((x0 + bw / 2, bh * 0.24), lab, font=lf, fill=col, anchor="mm")
        vf = F(fit(val, bw - 110 * s, 130 * s))  # keep clear of the VS badge
        d.text((x0 + bw / 2, bh * 0.63), val, font=vf, fill=col, anchor="mm", stroke_width=max(3, int(6 * s)), stroke_fill=INK)
    vs = sticker("VS", int(56 * s), T["tag"], T["tagf"], 0, int(20 * s), int(4 * s), int(14 * s))
    L.alpha_composite(vs, (int(w / 2 - vs.width / 2 + 4), int(bh / 2 - vs.height / 2)))
    return L


def list_block(items, w, s, T):
    rows = items[:4]
    rh = int(108 * s)
    L = Image.new("RGBA", (w, rh * len(rows) + int(40 * s)), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, w - 1, L.height - 1), int(26 * s), fill=(0, 0, 0, 165))
    for i, (lab, val) in enumerate(rows):
        y = int(20 * s) + i * rh + rh / 2
        vf = F(fit(val, w * 0.42, 70 * s))
        lf = F(fit(lab, w * 0.5, 46 * s, "800ExtraBold"), "800ExtraBold")
        d.text((36 * s, y), lab, font=lf, fill=WHITE, anchor="lm")
        d.text((w - 36 * s, y), val, font=vf, fill=T["num"], anchor="rm", stroke_width=max(2, int(3 * s)), stroke_fill=INK)
        if i < len(rows) - 1:
            d.line((36 * s, int(20 * s) + (i + 1) * rh, w - 36 * s, int(20 * s) + (i + 1) * rh), fill=(255, 255, 255, 60), width=2)
    return L


def strike_line(old, size, T):
    f = F(size)
    w = f.getlength(old)
    L = Image.new("RGBA", (int(w + 60), int(size * 1.4)), (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    d.text((30, 0), old, font=f, fill=(225, 225, 225), stroke_width=4, stroke_fill=INK)
    y = size * 0.72
    d.line((14, y, w + 46, y), fill=(230, 36, 44), width=max(8, size // 7))
    return L


def blocks(sp, w, s, T):
    """Vertical stack of (image, gap_after) for the given width and scale."""
    out = []
    l1, l2 = split_headline(sp)
    if sp.get("tag"):
        tg = sp["tag"]
        out.append((sticker(tg, fit(tg.upper(), w - 90 * s, 46 * s), T["tag"], T["tagf"], 2, int(30 * s), int(10 * s), int(14 * s), upper=True), 18 * s))
    if l1:
        out.append((white_line(l1, fit(l1, w - 40 * s, 128 * s)), 0))
    if l2:
        out.append((sticker(l2, fit(l2, w - 110 * s, 122 * s), T["hl"], T["hlf"], -3, int(30 * s), int(6 * s)), 36 * s))
    lay = sp.get("layout", "big_number")
    if lay == "versus" and sp.get("a") and sp.get("b"):
        out.append((versus_block(sp["a"], sp["b"], w, s, T), 10 * s))
    elif lay == "list" and sp.get("items"):
        out.append((list_block(sp["items"], w, s, T), 10 * s))
    else:
        if lay == "strike" and sp.get("old"):
            out.append((strike_line(sp["old"], int(96 * s), T), -10 * s))
        num = sp.get("number") or sp.get("new") or ""
        if num:
            out.append((outlined(num, fit(num, w - 40 * s, 300 * s), T["num"]), 4 * s))
        lab = sp.get("number_label") or sp.get("strike_label") or ""
        if lab:
            out.append((sticker(lab, fit(lab, w - 120 * s, 54 * s, minimum=26), WHITE, (16, 16, 16), 0, int(28 * s), int(8 * s)), 0))
    return out


def stack(sp, w, max_h, T, start=1.0):
    s = start
    while True:
        bl = blocks(sp, w, s, T)
        total = sum(b.height for b, _ in bl) + sum(g for _, g in bl[:-1])
        if total <= max_h or s < 0.35:
            break
        s -= 0.04
    im = Image.new("RGBA", (w, int(total) + 4), (0, 0, 0, 0))
    y = 0
    for b, g in bl:
        bx = (w - b.width) // 2
        im.alpha_composite(b, (max(0, bx), int(y)))
        y += b.height + g
    return im


# ---------------- background ----------------

def background(W, H, T, cy, chart=False, chart_base=None):
    im = Image.new("RGB", (W, H), T["c2"])
    R = int(max(W, H) * 0.62)
    g = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(g)
    for r in range(R, 0, -max(8, R // 60)):
        d.ellipse((W / 2 - r, cy - r, W / 2 + r, cy + r), fill=int(255 * (1 - r / R) ** 1.3))
    im = Image.composite(Image.new("RGB", (W, H), T["c1"]), im, g.filter(ImageFilter.GaussianBlur(40)))
    rays = Image.new("L", (W, H), 0)
    rd = ImageDraw.Draw(rays)
    L = max(W, H) * 2
    for k in range(18):
        a = k * math.pi / 9
        rd.polygon([(W / 2, cy), (W / 2 + L * math.cos(a - 0.06), cy + L * math.sin(a - 0.06)),
                    (W / 2 + L * math.cos(a + 0.06), cy + L * math.sin(a + 0.06))], fill=22)
    im = Image.composite(Image.new("RGB", (W, H), WHITE), im, rays.filter(ImageFilter.GaussianBlur(8)))
    im = im.convert("RGBA")
    if chart and chart_base:
        x0, y0, cw, chh = chart_base
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        n, bw = 5, cw / 5 * 0.7
        pts = []
        for i in range(n):
            x = x0 + i * cw / 5
            h = chh * (0.2 + 0.8 * (i + 1) / n) ** 1.4
            od.rounded_rectangle((x, y0 - h, x + bw, y0), 12, fill=T["num"] + (55,))
            pts.append((x + bw / 2, y0 - h - 40))
        od.line(pts, fill=T["num"] + (170,), width=max(6, int(W * 0.013)))
        im.alpha_composite(ov)
    return im


def brand(im, y, size):
    ImageDraw.Draw(im).text((im.width / 2, y), "RETIREMENT PLAN KARO", font=F(size, "800ExtraBold"),
                            fill=(255, 255, 255, 210), anchor="mm")


def render_vertical(sp, T, W, H, box, brand_y, start=1.0):
    x0, y0, x1, y1 = box
    st = stack(sp, x1 - x0, y1 - y0, T, start)
    top = y0 + (y1 - y0 - st.height) // 2
    im = background(W, H, T, top + st.height * 0.45, sp.get("chart"),
                    (W * 0.16, top + st.height * 0.92, W * 0.7, st.height * 0.38))
    im.alpha_composite(st, (x0, top))
    brand(im, brand_y, max(22, W * 0.031))
    return im


def render_landscape(sp, T, W=1280, H=720):
    im = background(W, H, T, H * 0.45, sp.get("chart"), (W * 0.55, H * 0.85, W * 0.38, H * 0.5))
    text_sp = {k: v for k, v in sp.items() if k not in ("number", "number_label", "a", "b", "items", "old", "new", "strike_label")}
    vis_sp = {k: v for k, v in sp.items() if k not in ("tag", "l1", "l2", "headline")}
    vis_sp["l1"] = vis_sp["l2"] = ""
    left = stack(text_sp, int(W * 0.5), H - 140, T, 0.85)
    right = stack(vis_sp, int(W * 0.42), H - 140, T, 0.85)
    im.alpha_composite(left, (40, (H - 30 - left.height) // 2))
    im.alpha_composite(right, (int(W * 0.55), (H - 30 - right.height) // 2))
    brand(im, H - 26, 22)
    return im


# ---------------- theme rotation ----------------

def recent(folder, key, n):
    out = []
    for p in sorted((ROOT / "public/social").glob("*/thumb.json")):
        if p.parent.resolve() == Path(folder).resolve():
            continue
        try:
            out.append(json.loads(p.read_text(encoding="utf-8")).get(key))
        except Exception:
            pass
    return out[-n:]


def pick_theme(sp, folder):
    if sp.get("_theme_used") in THEMES:          # re-run of the same post: keep its colour
        return sp["_theme_used"]
    if sp.get("theme") in THEMES and sp["theme"] not in [OLD_FAMILY.get(u, u) for u in recent(folder, "_theme_used", REPEAT_GAP)]:
        return sp["theme"]
    used = [OLD_FAMILY.get(u, u) for u in recent(folder, "_theme_used", REPEAT_GAP)]
    names = list(THEMES)
    last = next((u for u in reversed(used) if u in names), None)
    start = names.index(last) + 1 if last else 0
    for k in range(len(names)):
        n = names[(start + k) % len(names)]
        if n not in used:
            return n
    return names[start % len(names)]


def render_blog_cover(sp, out_path):
    T = THEMES.get(sp.get("_theme_used")) or THEMES["royal_blue"]
    im = render_vertical(sp, T, 1200, 1200, (80, 80, 1120, 1100), 1150, 0.95)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGB").save(out_path, "JPEG", quality=90)
    return im


def main(spec_path):
    spec_path = Path(spec_path).resolve()
    folder = spec_path.parent
    sp = json.loads(spec_path.read_text(encoding="utf-8"))
    assert sp.get("layout") in LAYOUTS, f"layout must be one of {LAYOUTS}"
    if sp["layout"] in recent(folder, "layout", 2):
        print(f"note: layout '{sp['layout']}' was used in the last 2 posts; pick another if the research allows")
    theme = pick_theme(sp, folder)
    sp["_theme_used"] = theme
    spec_path.write_text(json.dumps(sp, ensure_ascii=False, indent=1), encoding="utf-8")
    T = THEMES[theme]
    # Reel / Short cover: key content inside the 4:5 grid crop (y 285..1635)
    render_vertical(sp, T, 1080, 1920, (50, 300, 1030, 1540), 1600).convert("RGB").save(folder / "cover.jpg", "JPEG", quality=92)
    feed = render_vertical(sp, T, 1080, 1350, (50, 90, 1030, 1230), 1300, 0.95)
    ImageDraw.Draw(feed).text((1030, 1300), "Swipe karein  >", font=F(30, "800ExtraBold"), fill=T["num"], anchor="rm")
    feed.convert("RGB").save(folder / "thumb_feed.jpg", "JPEG", quality=92)
    if (folder / "ig1.jpg").exists():
        feed.convert("RGB").save(folder / "ig1.jpg", "JPEG", quality=92)
    render_landscape(sp, T).convert("RGB").save(folder / "yt.jpg", "JPEG", quality=92)
    render_blog_cover(sp, ROOT / "public" / sp["slug"] / "cover.jpg")
    print(f"theme={theme} layout={sp['layout']}")
    for n in ("cover.jpg", "thumb_feed.jpg", "yt.jpg"):
        print(folder / n)
    print(ROOT / "public" / sp["slug"] / "cover.jpg")


if __name__ == "__main__":
    main(sys.argv[1])
