"""Clean, minimal carousel slides for Retirement Plan Karo (no emoji, no cartoons).

Usage:  python3 scripts/slides.py spec.json out_dir
spec.json = {"slides": [ {...}, ... ]}   (5-7 slides, saved as ig1.jpg ... 1080x1350)

Design: off-white paper, near-black text, ONE accent colour (deep green) for the key
number/word, thin rules, lots of white space. Reads like a good finance newsletter.

Slide types (all text short, plain Hinglish, no emoji):
  hook    : {"type":"hook","kicker":"Private job wale","title":"PF nikaala? 41 lakh ka nuksaan","highlight":"41 lakh","number":"₹41 lakh","number_label":"58 ki umar tak ka fark"}
            (dark bold feed cover; kicker = red tag; highlight words get a yellow box;
             number + number_label optional; else "sub")
  stat    : {"type":"stat","label":"₹5,000 mahina x 30 saal","value":"₹92.2 lakh","caption":"Aapne daale sirf ₹18 lakh","bars":[["Aapka paisa",18],["Kamaai",74.2]]}
  compare : {"type":"compare","title":"25 vs 40 se shuru","left":{"name":"25 se","value":"₹92.2 L","points":["30 saal compounding"]},"right":{"name":"40 se","value":"₹33.6 L","points":["Sirf 20 saal"]},"winner":"left","note":"9% maan kar"}
  bars    : {"type":"bars","title":"Kitni pension milegi?","unit":"₹","items":[["40% annuity",18445],["60% annuity",27668]],"caption":"6% annuity rate"}
  list    : {"type":"list","title":"3 galtiyan","items":["...","...","..."]}
  cta     : {"type":"cta","title":"Apna number khud nikaalein","tool":"Free NPS Calculator","url":"retirementplankaro.com"}
("person" fields from older specs are ignored.)
"""
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
W, H = 1080, 1350
PAPER = (247, 245, 240)
INK = (24, 28, 26)
MUTED = (110, 116, 112)
ACCENT = (14, 92, 64)        # deep green, the only colour
ACCENT_SOFT = (222, 236, 228)
RULE = (214, 210, 200)
M = 84                        # margin
# old names kept so cover.py and other callers still work
GREEN, DEEP, GOLD, CREAM, WHITE = ACCENT, INK, ACCENT, MUTED, INK


def F(weight, size):
    name = {"black": "Poppins_800ExtraBold.ttf", "xbold": "Poppins_800ExtraBold.ttf",
            "semi": "Poppins_600SemiBold.ttf", "reg": "Poppins_400Regular.ttf"}[weight]
    p = FONTS / name
    if not p.exists():
        p = FONTS / ("DejaVuSans-Bold.ttf" if weight != "reg" else "DejaVuSans.ttf")
    return ImageFont.truetype(str(p), size)


def indian(v):
    """1000000 -> 10,00,000 (Indian digit grouping)."""
    n = f"{abs(v):.0f}"
    head, tail = n[:-3], n[-3:]
    while head:
        head, tail = head[:-2], head[-2:] + "," + tail
    return ("-" if v < 0 else "") + tail


def wrap(d, text, font, width):
    out = []
    for para in str(text).split("\n"):
        cur = ""
        for w in [x for x in para.split(" ") if x]:
            t = (cur + " " + w).strip(" ")
            if d.textlength(t, font=font) <= width or not cur:
                cur = t
            else:
                out.append(cur)
                cur = w
        out.append(cur)
    return out


def fit(d, text, weight, width, max_h, start, minimum=26, spacing=1.15):
    for size in range(start, minimum - 1, -2):
        f = F(weight, size)
        lines = wrap(d, text, f, width)
        if all(d.textlength(l, font=f) <= width for l in lines) and len(lines) * size * spacing <= max_h:
            return f, lines, int(size * spacing)
    f = F(weight, minimum)
    return f, wrap(d, text, f, width), int(minimum * spacing)


def draw_lines(d, x, y, lines, font, lh, fill, highlight=None, center=False):
    hl = {w.lower().strip(".,?!:") for w in (highlight or "").split()}
    for ln in lines:
        words = ln.split(" ")
        cx = x - d.textlength(ln, font=font) / 2 if center else x
        for i, word in enumerate(words):
            piece = word + (" " if i < len(words) - 1 else "")
            col = ACCENT if word.lower().strip(".,?!:") in hl else fill
            d.text((cx, y), piece, font=font, fill=col)
            cx += d.textlength(piece, font=font)
        y += lh
    return y


def background(idx, total):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 10), fill=ACCENT)
    d.text((M, 88), "RETIREMENT PLAN KARO", font=F("semi", 24), fill=ACCENT, anchor="lm")
    if total > 1:
        d.text((W - M, 88), f"{idx:02d} / {total:02d}", font=F("reg", 24), fill=MUTED, anchor="rm")
    d.line((M, H - 110, W - M, H - 110), fill=RULE, width=2)
    d.text((M, H - 66), "retirementplankaro.com", font=F("semi", 26), fill=INK, anchor="lm")
    if total > 1:
        right = "Swipe karein  >" if idx == 1 else ("Share karein" if idx == total else "Save karein")
        d.text((W - M, H - 66), right, font=F("reg", 26), fill=MUTED, anchor="rm")
    return img, d


def people(*a, **k):
    """Illustrations removed in the clean design (kept for old callers)."""
    return None


YEL, RED, DARK = (255, 210, 48), (226, 45, 45), (12, 14, 13)


def s_hook(sl, img, d):
    """First slide = the feed cover: dark, bold, one highlighted phrase, optional big number."""
    d.rectangle((0, 0, W, H), fill=DARK)
    d.text((M, 88), "RETIREMENT PLAN KARO", font=F("semi", 24), fill=(170, 176, 172), anchor="lm")
    d.text((W - M, H - 66), "Swipe karein  >", font=F("semi", 28), fill=YEL, anchor="rm")
    d.text((M, H - 66), "retirementplankaro.com", font=F("semi", 26), fill=(170, 176, 172), anchor="lm")
    y = 250
    if sl.get("kicker"):
        kf = F("xbold", 36); t = sl["kicker"].upper(); tw = d.textlength(t, font=kf)
        d.rounded_rectangle((M, y, M + tw + 52, y + 70), 12, fill=RED)
        d.text((M + 26, y + 12), t, font=kf, fill=(255, 255, 255))
        y += 120
    phrase = (sl.get("highlight") or "").strip()
    title = sl["title"]
    if phrase and phrase in title:
        title = title.replace(phrase, phrase.replace(" ", "\u00a0"))
    hl = {phrase.lower().strip(".,?!:")} | {w.lower().strip(".,?!:") for w in phrase.split()}
    f, lines, lh = fit(d, title, "black", W - 2 * M, 470 if sl.get("number") else 620, 116, 56, 1.14)
    for ln in lines:
        x = M
        for i, word in enumerate(ln.split(" ")):
            piece = word + " "
            if word.replace("\u00a0", " ").lower().strip(".,?!:") in hl:
                pw = d.textlength(word, font=f)
                d.rectangle((x - 8, y + f.size * 0.16, x + pw + 8, y + f.size * 1.12), fill=YEL)
                d.text((x, y), piece, font=f, fill=DARK)
            else:
                d.text((x, y), piece, font=f, fill=(255, 255, 255))
            x += d.textlength(piece, font=f)
        y += lh
    if sl.get("number"):
        num = sl["number"].replace("→", "se").replace("->", "se")
        nf, nl, nlh = fit(d, num, "black", W - 2 * M, 230, 200, 90, 1.0)
        draw_lines(d, M, y + 40, nl, nf, nlh, YEL)
        y += 40 + nlh * len(nl)
        if sl.get("number_label"):
            f3, l3, lh3 = fit(d, sl["number_label"], "semi", W - 2 * M, 120, 40, 28, 1.3)
            draw_lines(d, M, y + 36, l3, f3, lh3, (255, 255, 255))
    elif sl.get("sub"):
        f2, l2, lh2 = fit(d, sl["sub"], "semi", W - 2 * M, 160, 40, 26, 1.35)
        draw_lines(d, M, y + 40, l2, f2, lh2, (170, 176, 172))


def s_hook_old(sl, img, d):
    y = 300
    if sl.get("kicker"):
        d.text((M, y), sl["kicker"].upper(), font=F("semi", 30), fill=MUTED)
        y += 70
    d.rectangle((M, y, M + 90, y + 8), fill=ACCENT)
    y += 50
    f, lines, lh = fit(d, sl["title"], "black", W - 2 * M, 520, 104, 52, 1.12)
    y = draw_lines(d, M, y, lines, f, lh, INK, sl.get("highlight"))
    if sl.get("sub"):
        f2, l2, lh2 = fit(d, sl["sub"], "reg", W - 2 * M, 160, 38, 26, 1.35)
        draw_lines(d, M, y + 36, l2, f2, lh2, MUTED)


def s_stat(sl, img, d):
    y = 250
    f, lines, lh = fit(d, sl.get("label", ""), "semi", W - 2 * M, 130, 40, 26)
    y = draw_lines(d, M, y, lines, f, lh, MUTED)
    f, lines, lh = fit(d, sl["value"], "black", W - 2 * M, 320, 190, 80, 1.05)
    y = draw_lines(d, M, y + 20, lines, f, lh, ACCENT)
    if sl.get("caption"):
        f, lines, lh = fit(d, sl["caption"], "semi", W - 2 * M, 140, 42, 26, 1.3)
        y = draw_lines(d, M, y + 24, lines, f, lh, INK)
    bars = sl.get("bars")
    if bars:
        top = max(y + 80, 760)
        total = sum(v for _, v in bars) or 1
        bw = W - 2 * M
        x = M
        cols = [RULE, ACCENT, MUTED]
        for i, (lab, v) in enumerate(bars):
            w = bw * v / total
            d.rectangle((x, top, x + w, top + 56), fill=cols[i % 3])
            x += w
        ly = top + 96
        for i, (lab, v) in enumerate(bars):
            d.rectangle((M, ly + 6, M + 28, ly + 34), fill=cols[i % 3])
            d.text((M + 48, ly + 20), str(lab), font=F("reg", 32), fill=INK, anchor="lm")
            ly += 58


def s_compare(sl, img, d):
    f, lines, lh = fit(d, sl["title"], "black", W - 2 * M, 200, 72, 40)
    y = draw_lines(d, M, 230, lines, f, lh, INK, sl.get("highlight"))
    top = max(y + 60, 430)
    colw = (W - 2 * M - 40) / 2
    win = sl.get("winner")
    for side, x0 in (("left", M), ("right", M + colw + 40)):
        c = sl[side]
        is_win = win == side
        if is_win:
            d.rectangle((x0, top, x0 + colw, H - 260), fill=ACCENT_SOFT)
        d.rectangle((x0, top, x0 + colw, top + 8), fill=ACCENT if is_win else RULE)
        d.text((x0 + 30, top + 50), c["name"].upper(), font=F("semi", 30), fill=MUTED)
        fv, lv, lhv = fit(d, c["value"], "black", colw - 60, 200, 92, 40, 1.05)
        yy = draw_lines(d, x0 + 30, top + 110, lv, fv, lhv, ACCENT if is_win else INK)
        yy += 30
        for pt in c.get("points", [])[:3]:
            f2, l2, lh2 = fit(d, pt, "reg", colw - 60, 110, 32, 22, 1.3)
            yy = draw_lines(d, x0 + 30, yy, l2, f2, lh2, INK) + 16
        if is_win:
            d.text((x0 + 30, H - 310), "Behtar", font=F("semi", 30), fill=ACCENT)
    if sl.get("note"):
        f, lines, lh = fit(d, sl["note"], "reg", W - 2 * M, 60, 24, 18, 1.2)
        draw_lines(d, M, H - 200, lines[:2], f, lh, MUTED)


def s_bars(sl, img, d):
    f, lines, lh = fit(d, sl["title"], "black", W - 2 * M, 220, 72, 40)
    y = draw_lines(d, M, 230, lines, f, lh, INK, sl.get("highlight"))
    items = sl["items"][:6]
    mx = max(v for _, v in items) or 1
    unit = sl.get("unit", "")
    top, bot = y + 60, H - 280
    row = (bot - top) / len(items)
    bh = min(44, row * 0.4)
    for i, (lab, v) in enumerate(items):
        yy = top + i * row
        d.text((M, yy), str(lab), font=F("reg", 32), fill=INK)
        w = max(40, (W - 2 * M - 260) * v / mx)
        last = i == len(items) - 1
        d.rectangle((M, yy + 52, M + w, yy + 52 + bh), fill=ACCENT if last else RULE)
        txt = f"{unit}{indian(v)}" if isinstance(v, (int, float)) else str(v)
        d.text((M + w + 20, yy + 52 + bh / 2), sl.get("labels", {}).get(str(lab), txt),
               font=F("semi", 34), fill=ACCENT if last else INK, anchor="lm")
    if sl.get("caption"):
        f, lines, lh = fit(d, sl["caption"], "reg", W - 2 * M, 90, 30, 22, 1.25)
        draw_lines(d, M, H - 250, lines, f, lh, MUTED)


def s_list(sl, img, d):
    f, lines, lh = fit(d, sl["title"], "black", W - 2 * M, 230, 76, 40)
    y = draw_lines(d, M, 230, lines, f, lh, INK, sl.get("highlight")) + 40
    for i, it in enumerate(sl["items"][:5]):
        d.line((M, y, W - M, y), fill=RULE, width=2)
        y += 34
        d.text((M, y), f"{i + 1:02d}", font=F("black", 40), fill=ACCENT)
        f2, l2, lh2 = fit(d, it, "semi", W - 2 * M - 110, 160, 40, 24, 1.28)
        y = max(y + 60, draw_lines(d, M + 110, y + 2, l2, f2, lh2, INK)) + 26


def s_cta(sl, img, d):
    y = 330
    d.rectangle((M, y, M + 90, y + 8), fill=ACCENT)
    f, lines, lh = fit(d, sl.get("title", "Apna number khud nikaalein"), "black", W - 2 * M, 300, 92, 44)
    y = draw_lines(d, M, y + 50, lines, f, lh, INK, sl.get("highlight")) + 50
    tool = sl.get("tool", "Free Calculator")
    tf = F("semi", 40)
    tw = d.textlength(tool, font=tf)
    d.rectangle((M, y, M + tw + 80, y + 96), fill=ACCENT)
    d.text((M + 40, y + 48), tool, font=tf, fill=PAPER, anchor="lm")
    y += 150
    d.text((M, y), sl.get("url", "retirementplankaro.com"), font=F("semi", 40), fill=INK)
    d.text((M, y + 66), "Free. Login ki zaroorat nahi. 30 second.", font=F("reg", 30), fill=MUTED)


TYPES = {"hook": s_hook, "stat": s_stat, "compare": s_compare, "bars": s_bars, "list": s_list, "cta": s_cta}


def render(spec, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    slides = spec["slides"]
    paths = []
    feed = out / "thumb_feed.jpg"
    for i, sl in enumerate(slides, 1):
        if i == 1 and sl["type"] == "hook" and feed.exists():
            # thumbnails v4: the feed cover comes from scripts/thumbs.py (run it first)
            p = out / "ig1.jpg"
            Image.open(feed).convert("RGB").save(p, "JPEG", quality=92)
            paths.append(p)
            continue
        img, d = background(i, len(slides))
        TYPES[sl["type"]](sl, img, d)
        p = out / f"ig{i}.jpg"
        img.save(p, "JPEG", quality=92)
        paths.append(p)
    return paths


if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    for p in render(spec, sys.argv[2]):
        print(p)
