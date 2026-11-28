"""Branded carousel slides for Retirement Plan Karo.

Usage:  python3 scripts/slides.py spec.json out_dir
spec.json = {"slides": [ {...}, ... ]}   (5-7 slides, saved as ig1.jpg ... 1080x1350)

Slide types (all text in short Hinglish):
  hook    : {"type":"hook","kicker":"Private job hai?","title":"Pension kahan se aayegi?","highlight":"Pension","sub":"30 second ka hisaab","person":"man|woman|oldman|oldwoman|couple"}
  stat    : {"type":"stat","label":"₹5,000 mahina x 30 saal","value":"₹92.2 lakh","caption":"Aapne daale sirf ₹18 lakh","bars":[["Aapka paisa",18],["Kamaai",74.2]]}
  compare : {"type":"compare","title":"PPF vs SIP (15 saal)","left":{"name":"PPF","value":"₹40.7 L","points":["Safe, fixed rate","Tax free"]},"right":{"name":"SIP","value":"₹50.4 L","points":["Market linked","12% maan kar"]},"winner":"right","note":"Assumption: ..."}
  bars    : {"type":"bars","title":"Umar ke hisaab se SIP","unit":"₹","items":[["25 saal",8000],["35 saal",22000],["45 saal",70000]],"caption":"1 crore ke liye 60 tak"}
  list    : {"type":"list","title":"3 galtiyan","items":["...","...","..."],"person":"woman"}
  cta     : {"type":"cta","title":"Apna number khud nikaalein","tool":"Free NPS Calculator","url":"retirementplankaro.com"}
"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
W, H = 1080, 1350
GREEN, DEEP, GOLD, CREAM, WHITE = (15, 61, 46), (8, 38, 28), (212, 168, 67), (250, 244, 228), (255, 255, 255)
MINT, RED = (124, 214, 166), (235, 110, 90)


def F(weight, size):
    name = {"black": "Poppins_900Black.ttf", "xbold": "Poppins_800ExtraBold.ttf",
            "semi": "Poppins_600SemiBold.ttf", "reg": "Poppins_400Regular.ttf"}[weight]
    p = FONTS / name
    if not p.exists():
        p = FONTS / ("DejaVuSans-Bold.ttf" if weight != "reg" else "DejaVuSans.ttf")
    return ImageFont.truetype(str(p), size)


def wrap(d, text, font, width):
    out = []
    for para in str(text).split("\n"):
        cur = ""
        for w in para.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=font) <= width or not cur:
                cur = t
            else:
                out.append(cur)
                cur = w
        out.append(cur)
    return out


def fit(d, text, weight, width, max_h, start, minimum=28, spacing=1.12):
    for size in range(start, minimum - 1, -2):
        f = F(weight, size)
        lines = wrap(d, text, f, width)
        if all(d.textlength(l, font=f) <= width for l in lines) and len(lines) * size * spacing <= max_h:
            return f, lines, int(size * spacing)
    f = F(weight, minimum)
    return f, wrap(d, text, f, width), int(minimum * spacing)


def draw_lines(d, x, y, lines, font, lh, fill, highlight=None, anchor="la"):
    hl = {w.lower().strip(".,?!:") for w in (highlight or "").split()}
    for ln in lines:
        if anchor == "ma":
            total = d.textlength(ln, font=font)
            cx = x - total / 2
        else:
            cx = x
        for i, word in enumerate(ln.split(" ")):
            piece = word + (" " if i < len(ln.split(" ")) - 1 else "")
            col = GOLD if word.lower().strip(".,?!:") in hl else fill
            d.text((cx, y), piece, font=font, fill=col)
            cx += d.textlength(piece, font=font)
        y += lh
    return y


def background(idx, total):
    img = Image.new("RGB", (W, H), GREEN)
    top, bot = GREEN, DEEP
    px = img.load()
    for yy in range(H):
        t = yy / H
        c = tuple(int(top[k] * (1 - t) + bot[k] * t) for k in range(3))
        for xx in range(0, W):
            px[xx, yy] = c
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.ellipse((W - 420, -220, W + 260, 460), fill=(212, 168, 67, 55))
    g.ellipse((-300, H - 420, 380, H + 260), fill=(124, 214, 166, 30))
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    img = Image.alpha_composite(img.convert("RGBA"), glow)
    d = ImageDraw.Draw(img)
    # header
    d.rounded_rectangle((60, 56, 132, 128), radius=18, fill=GOLD)
    d.text((96, 92), "R", font=F("black", 46), fill=DEEP, anchor="mm")
    d.text((150, 92), "Retirement Plan Karo", font=F("semi", 32), fill=WHITE, anchor="lm")
    pill = f"{idx}/{total}"
    if total > 1:
      d.rounded_rectangle((W - 170, 66, W - 60, 118), radius=26, outline=GOLD, width=3)
      d.text((W - 115, 92), pill, font=F("semi", 26), fill=GOLD, anchor="mm")
    # footer
    d.rectangle((0, H - 96, W, H), fill=GOLD)
    d.text((60, H - 48), "retirementplankaro.com", font=F("xbold", 30), fill=DEEP, anchor="lm")
    d.text((W - 60, H - 48), "Save karein  |  Share karein", font=F("semi", 26), fill=DEEP, anchor="rm")
    # progress dots
    for i in range(total if total > 1 else 0):
        cx = W // 2 - (total - 1) * 14 + i * 28
        d.ellipse((cx - 6, H - 130, cx + 6, H - 118), fill=GOLD if i + 1 == idx else (90, 130, 110))
    return img, d


# ---------- illustrated people (flat style, original) ----------
SKINS = [(198, 134, 94), (224, 172, 130), (168, 112, 76)]


def person(img, cx, base_y, s=1.0, kind="man", shirt=(52, 120, 200), skin=None):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    skin = skin or SKINS[hash(kind) % len(SKINS)]
    old = kind.startswith("old")
    female = "woman" in kind
    hair = (225, 225, 225) if old else (30, 22, 18)
    # body
    d.rounded_rectangle((cx - 120 * s, base_y - 230 * s, cx + 120 * s, base_y + 40 * s), radius=int(90 * s), fill=shirt)
    if female:
        d.polygon([(cx - 120 * s, base_y - 150 * s), (cx - 40 * s, base_y - 230 * s), (cx - 10 * s, base_y - 230 * s),
                   (cx - 90 * s, base_y - 60 * s)], fill=(214, 72, 96))  # dupatta
    else:
        d.polygon([(cx - 22 * s, base_y - 228 * s), (cx + 22 * s, base_y - 228 * s), (cx, base_y - 170 * s)], fill=WHITE)
    # neck + head
    d.rectangle((cx - 26 * s, base_y - 262 * s, cx + 26 * s, base_y - 220 * s), fill=skin)
    hx0, hy0, hx1, hy1 = cx - 78 * s, base_y - 420 * s, cx + 78 * s, base_y - 236 * s
    if female:
        d.rounded_rectangle((hx0 - 18 * s, hy0 - 6 * s, hx1 + 18 * s, hy1 + 40 * s), radius=int(80 * s), fill=hair)
    d.ellipse((hx0, hy0, hx1, hy1), fill=skin)
    d.ellipse((hx0 - 10 * s, hy0 + 70 * s, hx0 + 18 * s, hy0 + 110 * s), fill=skin)
    d.ellipse((hx1 - 18 * s, hy0 + 70 * s, hx1 + 10 * s, hy0 + 110 * s), fill=skin)
    # hair top
    d.chord((hx0 - 4 * s, hy0 - 14 * s, hx1 + 4 * s, hy0 + 110 * s), 180, 360, fill=hair)
    if female:
        d.ellipse((cx - 40 * s, hy0 - 40 * s, cx + 40 * s, hy0 + 20 * s), fill=hair)  # bun
        d.ellipse((cx - 7 * s, hy0 + 62 * s, cx + 7 * s, hy0 + 76 * s), fill=(200, 30, 50))  # bindi
    # eyes, smile
    for ex in (-30, 30):
        d.ellipse((cx + (ex - 8) * s, hy0 + 92 * s, cx + (ex + 8) * s, hy0 + 110 * s), fill=(35, 28, 24))
    d.arc((cx - 32 * s, hy0 + 110 * s, cx + 32 * s, hy0 + 152 * s), 20, 160, fill=(120, 50, 40), width=max(3, int(6 * s)))
    if old:
        d.rounded_rectangle((cx - 58 * s, hy0 + 86 * s, cx - 6 * s, hy0 + 118 * s), radius=int(12 * s), outline=(40, 40, 40), width=max(2, int(5 * s)))
        d.rounded_rectangle((cx + 6 * s, hy0 + 86 * s, cx + 58 * s, hy0 + 118 * s), radius=int(12 * s), outline=(40, 40, 40), width=max(2, int(5 * s)))
        d.line((cx - 6 * s, hy0 + 100 * s, cx + 6 * s, hy0 + 100 * s), fill=(40, 40, 40), width=max(2, int(4 * s)))
        if not female:
            d.chord((cx - 40 * s, hy0 + 118 * s, cx + 40 * s, hy0 + 150 * s), 180, 360, fill=hair)  # moustache
    elif not female:
        d.chord((cx - 34 * s, hy0 + 116 * s, cx + 34 * s, hy0 + 140 * s), 180, 360, fill=hair)
    img.alpha_composite(layer)


def people(img, kind, cx, base_y, s):
    if kind == "couple":
        person(img, cx - 95 * s, base_y, s * 0.92, "woman", shirt=(120, 70, 160))
        person(img, cx + 95 * s, base_y, s * 0.92, "man", shirt=(52, 120, 200))
    elif kind == "oldcouple":
        person(img, cx - 95 * s, base_y, s * 0.92, "oldwoman", shirt=(150, 80, 60))
        person(img, cx + 95 * s, base_y, s * 0.92, "oldman", shirt=(70, 110, 160))
    else:
        shirts = {"man": (52, 120, 200), "woman": (120, 70, 160), "oldman": (70, 110, 160), "oldwoman": (150, 80, 60)}
        person(img, cx, base_y, s, kind, shirt=shirts.get(kind, (52, 120, 200)))


def bubble(d, x, y, text):
    f = F("black", 64)
    d.ellipse((x - 62, y - 62, x + 62, y + 62), fill=WHITE)
    d.ellipse((x - 70, y + 58, x - 46, y + 82), fill=WHITE)
    d.ellipse((x - 92, y + 92, x - 78, y + 106), fill=WHITE)
    d.text((x, y), text, font=f, fill=GREEN, anchor="mm")


# ---------- slide types ----------
def s_hook(sl, img, d):
    y = 200
    if sl.get("kicker"):
        k = sl["kicker"]
        f = F("semi", 34)
        tw = d.textlength(k, font=f)
        d.rounded_rectangle((60, y, 60 + tw + 44, y + 62), radius=31, fill=GOLD)
        d.text((82, y + 31), k, font=f, fill=DEEP, anchor="lm")
        y += 96
    f, lines, lh = fit(d, sl["title"], "black", W - 120, 400, 100, 50)
    y = draw_lines(d, 60, y, lines, f, lh, WHITE, sl.get("highlight"))
    if sl.get("sub"):
        f2, l2, lh2 = fit(d, sl["sub"], "reg", 560, 170, 38, 26, 1.3)
        draw_lines(d, 60, y + 24, l2, f2, lh2, CREAM)
    people(img, sl.get("person", "man"), 820, H - 150, 1.05)
    d = ImageDraw.Draw(img)
    bubble(d, 990, H - 610, "?")
    d.rounded_rectangle((60, H - 240, 330, H - 168), radius=36, fill=WHITE)
    d.text((195, H - 204), "Swipe karein  >>", font=F("semi", 28), fill=GREEN, anchor="mm")


def s_stat(sl, img, d):
    y = 210
    f, lines, lh = fit(d, sl.get("label", ""), "semi", W - 120, 140, 46, 28)
    y = draw_lines(d, 60, y, lines, f, lh, CREAM)
    f, lines, lh = fit(d, sl["value"], "black", W - 120, 300, 190, 80, 1.05)
    y = draw_lines(d, 60, y + 10, lines, f, lh, GOLD)
    if sl.get("caption"):
        f, lines, lh = fit(d, sl["caption"], "semi", W - 120, 150, 40, 26, 1.3)
        y = draw_lines(d, 60, y + 20, lines, f, lh, WHITE)
    bars = sl.get("bars")
    if bars:
        top = max(y + 70, 640)
        total = sum(v for _, v in bars) or 1
        x = 60
        cols = [MINT, GOLD, (120, 170, 255), RED]
        bw = W - 120
        d.rounded_rectangle((60, top, 60 + bw, top + 90), radius=24, fill=(28, 84, 64))
        for i, (lab, v) in enumerate(bars):
            w = bw * v / total
            d.rounded_rectangle((x, top, x + w, top + 90), radius=24, fill=cols[i % 4])
            x += w
        ly = top + 120
        for i, (lab, v) in enumerate(bars):
            d.rounded_rectangle((60, ly, 96, ly + 36), radius=8, fill=cols[i % 4])
            d.text((116, ly + 18), f"{lab}", font=F("semi", 32), fill=WHITE, anchor="lm")
            ly += 56


def card(d, box, head, value, points, color, win):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, radius=34, fill=CREAM if win else (28, 84, 64),
                        outline=GOLD if win else None, width=6 if win else 0)
    tc = GREEN if win else WHITE
    d.rounded_rectangle((x0 + 28, y0 + 28, x1 - 28, y0 + 100), radius=22, fill=color)
    d.text(((x0 + x1) / 2, y0 + 64), head, font=fit(d, head, "xbold", x1 - x0 - 80, 60, 40, 24)[0], fill=WHITE, anchor="mm")
    f, lines, lh = fit(d, value, "black", x1 - x0 - 50, 200, 88, 40, 1.05)
    yy = y0 + 140
    for ln in lines:
        d.text(((x0 + x1) / 2, yy), ln, font=f, fill=GOLD if not win else (196, 140, 30), anchor="ma")
        yy += lh
    yy += 30
    for pt in points[:3]:
        f2, l2, lh2 = fit(d, pt, "semi", x1 - x0 - 100, 110, 30, 22, 1.25)
        d.ellipse((x0 + 34, yy + 10, x0 + 54, yy + 30), fill=MINT if win else CREAM)
        for ln in l2:
            d.text((x0 + 70, yy), ln, font=f2, fill=tc)
            yy += lh2
        yy += 14
    if win:
        d.rounded_rectangle(((x0 + x1) / 2 - 110, y1 - 30, (x0 + x1) / 2 + 110, y1 + 30), radius=30, fill=GOLD)
        d.text(((x0 + x1) / 2, y1), "Zyada fayda", font=F("xbold", 26), fill=DEEP, anchor="mm")


def s_compare(sl, img, d):
    f, lines, lh = fit(d, sl["title"], "black", W - 120, 200, 70, 40)
    y = draw_lines(d, W / 2, 190, lines, f, lh, WHITE, sl.get("highlight"), anchor="ma")
    top, bottom = max(y + 40, 360), H - 250
    win = sl.get("winner")
    card(d, (50, top, 520, bottom), sl["left"]["name"], sl["left"]["value"], sl["left"].get("points", []), (70, 120, 200), win == "left")
    card(d, (560, top, 1030, bottom), sl["right"]["name"], sl["right"]["value"], sl["right"].get("points", []), (200, 110, 60), win == "right")
    d.ellipse((W / 2 - 52, top + 200, W / 2 + 52, top + 304), fill=GOLD, outline=DEEP, width=6)
    d.text((W / 2, top + 252), "VS", font=F("black", 42), fill=DEEP, anchor="mm")
    if sl.get("note"):
        f, lines, lh = fit(d, sl["note"], "reg", W - 120, 60, 24, 18, 1.2)
        draw_lines(d, W / 2, bottom + 46, lines[:2], f, lh, CREAM, anchor="ma")


def s_bars(sl, img, d):
    f, lines, lh = fit(d, sl["title"], "black", W - 120, 220, 72, 40)
    y = draw_lines(d, 60, 190, lines, f, lh, WHITE, sl.get("highlight"))
    items = sl["items"][:6]
    mx = max(v for _, v in items) or 1
    unit = sl.get("unit", "")
    area_top, area_bot = y + 40, H - 260
    row = (area_bot - area_top) / len(items)
    bh = min(70, row * 0.55)
    for i, (lab, v) in enumerate(items):
        yy = area_top + i * row
        d.text((60, yy), str(lab), font=F("semi", 32), fill=CREAM)
        w = max(60, (W - 340) * v / mx)
        d.rounded_rectangle((60, yy + 46, 60 + w, yy + 46 + bh), radius=int(bh / 2), fill=GOLD if i == len(items) - 1 else MINT)
        txt = f"{unit}{v:,.0f}" if isinstance(v, (int, float)) else str(v)
        if isinstance(v, float) and v != int(v):
            txt = f"{unit}{v:,.1f}"
        d.text((60 + w + 20, yy + 46 + bh / 2), sl.get("labels", {}).get(str(lab), txt), font=F("xbold", 36), fill=WHITE, anchor="lm")
    if sl.get("caption"):
        f, lines, lh = fit(d, sl["caption"], "semi", W - 120, 90, 32, 22, 1.25)
        draw_lines(d, 60, H - 240, lines, f, lh, GOLD)


def s_list(sl, img, d):
    f, lines, lh = fit(d, sl["title"], "black", W - 120, 230, 78, 40)
    y = draw_lines(d, 60, 190, lines, f, lh, WHITE, sl.get("highlight"))
    y += 40
    has_p = bool(sl.get("person"))
    width = (W - 120 - 60) if not has_p else 640
    for i, it in enumerate(sl["items"][:5]):
        d.ellipse((60, y, 124, y + 64), fill=GOLD)
        d.text((92, y + 32), str(i + 1), font=F("black", 36), fill=DEEP, anchor="mm")
        f2, l2, lh2 = fit(d, it, "semi", width, 160, 38, 24, 1.25)
        yy = y + 8
        for ln in l2:
            d.text((150, yy), ln, font=f2, fill=WHITE)
            yy += lh2
        y = max(y + 90, yy + 34)
    if has_p:
        people(img, sl["person"], 900, H - 150, 0.8)


def s_cta(sl, img, d):
    f, lines, lh = fit(d, sl.get("title", "Apna number khud nikaalein"), "black", W - 120, 260, 84, 44)
    y = draw_lines(d, W / 2, 190, lines, f, lh, WHITE, sl.get("highlight"), anchor="ma")
    # phone mockup
    px0, py0, px1, py1 = W / 2 - 190, y + 50, W / 2 + 190, y + 640
    d.rounded_rectangle((px0, py0, px1, py1), radius=50, fill=DEEP, outline=GOLD, width=8)
    d.rounded_rectangle((px0 + 24, py0 + 40, px1 - 24, py1 - 40), radius=28, fill=CREAM)
    d.text((W / 2, py0 + 100), sl.get("tool", "Free Calculator"), font=fit(d, sl.get("tool", ""), "xbold", 300, 60, 34, 20)[0], fill=GREEN, anchor="mm")
    for i, w in enumerate((0.9, 0.7, 0.8)):
        yy = py0 + 160 + i * 80
        d.rounded_rectangle((px0 + 50, yy, px0 + 50 + 280 * w, yy + 46), radius=14, fill=(230, 222, 200))
    d.rounded_rectangle((px0 + 50, py0 + 410, px1 - 50, py0 + 480), radius=22, fill=GREEN)
    d.text((W / 2, py0 + 445), "Calculate", font=F("xbold", 30), fill=WHITE, anchor="mm")
    d.text((W / 2, py1 + 50), sl.get("url", "retirementplankaro.com"), font=F("xbold", 44), fill=GOLD, anchor="mm")
    d.text((W / 2, py1 + 110), "Free  •  Login ki zaroorat nahi  •  30 second", font=F("semi", 28), fill=CREAM, anchor="mm")


TYPES = {"hook": s_hook, "stat": s_stat, "compare": s_compare, "bars": s_bars, "list": s_list, "cta": s_cta}


def render(spec, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    slides = spec["slides"]
    paths = []
    for i, sl in enumerate(slides, 1):
        img, d = background(i, len(slides))
        TYPES[sl["type"]](sl, img, ImageDraw.Draw(img))
        p = out / f"ig{i}.jpg"
        img.convert("RGB").save(p, "JPEG", quality=90)
        paths.append(p)
    return paths


if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for p in render(spec, sys.argv[2]):
        print(p)
