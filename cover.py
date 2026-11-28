"""Square 1200x1200 cover image per article (used for LinkedIn image posts and og:image)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONTS = Path(__file__).resolve().parent / "assets" / "fonts"
GREEN, GOLD, WHITE, DARK = "#0f3d2e", "#d4a843", "#ffffff", "#0b2e22"


def _font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def _wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def make_cover_old(title, tool_name, out_path):
    W = H = 1200
    img = Image.new("RGB", (W, H), GREEN)
    d = ImageDraw.Draw(img)
    # brand row
    d.rounded_rectangle((80, 80, 170, 170), radius=18, fill=GOLD)
    d.text((125, 125), "R", font=_font("DejaVuSerif-Bold.ttf", 64), fill=DARK, anchor="mm")
    d.text((195, 125), "Retirement Plan Karo", font=_font("DejaVuSans-Bold.ttf", 44), fill=WHITE, anchor="lm")
    # title: largest size that fits in the box
    box_w, box_top, box_bottom = W - 160, 250, 880
    for size in range(96, 40, -4):
        f = _font("DejaVuSans-Bold.ttf", size)
        lines = _wrap(d, title, f, box_w)
        lh = int(size * 1.22)
        if lh * len(lines) <= box_bottom - box_top:
            break
    y = box_top + ((box_bottom - box_top) - lh * len(lines)) // 2
    for ln in lines:
        d.text((80, y), ln, font=f, fill=WHITE)
        y += lh
    d.rectangle((80, 905, 260, 913), fill=GOLD)
    if tool_name:
        d.text((80, 950), f"{tool_name}  →  retirementplankaro.com",
               font=_font("DejaVuSans-Bold.ttf", 36), fill=GOLD)
    d.rectangle((0, H - 110, W, H), fill=DARK)
    d.text((W // 2, H - 55), "Padhein: blog.retirementplankaro.com", font=_font("DejaVuSans.ttf", 36),
           fill=WHITE, anchor="mm")
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "JPEG", quality=88)


def make_cover(title, tool_name, out_path):
    """Attractive square cover: big title, illustrated people, calculator pill."""
    import sys as _s
    _s.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
    import slides as S
    S.W, S.H = 1200, 1200
    img, d = S.background(1, 1)
    f, lines, lh = S.fit(d, title, "black", 1080, 520, 92, 46)
    y = S.draw_lines(d, 60, 190, lines, f, lh, S.WHITE)
    kind = "oldcouple" if any(k in title.lower() for k in ("retire", "pension", "senior", "scss")) else "couple"
    S.people(img, kind, 960, S.H - 150, 0.9)
    d = ImageDraw.Draw(img)
    if tool_name:
        tf = S.F("xbold", 34)
        tw = d.textlength(tool_name, font=tf)
        d.rounded_rectangle((60, S.H - 260, 60 + tw + 60, S.H - 186), radius=37, fill=S.WHITE)
        d.text((90, S.H - 223), tool_name, font=tf, fill=S.GREEN, anchor="lm")
        d.text((60, S.H - 150), "Free  |  30 second", font=S.F("semi", 28), fill=S.CREAM, anchor="lm")
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out_path, "JPEG", quality=88)
    S.W, S.H = 1080, 1350
