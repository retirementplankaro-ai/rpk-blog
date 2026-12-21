"""Make the 1080x1920 Reel/Short. If <folder>/reel.json exists it runs scripts/voice_reel.py (Hindi voice, required for every post).
The text below describes the old slideshow version, now only a fallback (--slides).

Usage: python3 scripts/reel.py public/social/<folder> "<top line>" "<big number>" "<unit>" "<green pill>" "<bottom line>" "<header>"
Example: python3 scripts/reel.py public/social/2026-11-30 "₹10,000 SIP" "₹1.99" "CRORE" "₹99 lakh ZYADA" "Step Up SIP" "₹10k SIP se ₹1.99 Cr kaise?"

Why: old reels were silent padded slides; 90% of viewers skipped in 3 s.
This one opens on the answer number full screen, keeps a header on every
slide, slow zoom on each slide, and an original generated music bed
(no copyright). Writes <folder>/short.mp4 (H.264 High, yuv420p, 30fps, AAC 48k).
Do not use the arrow character; Poppins has no glyph for it.
"""
import subprocess, sys, tempfile, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
GREEN, DEEP, GOLD, CREAM, MINT = (15, 61, 46), (8, 38, 28), (212, 168, 67), (250, 244, 228), (124, 214, 166)


def F(w, s):
    n = {"b": "900Black", "x": "800ExtraBold", "s": "600SemiBold"}[w]
    return ImageFont.truetype(str(ROOT / f"assets/fonts/Poppins_{n}.ttf"), s)


def center(d, y, t, f, fill, maxw=980):
    while d.textlength(t, font=f) > maxw and f.size > 30:
        f = ImageFont.truetype(f.path, f.size - 4)
    d.text(((1080 - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill)


def _wrap(d, words, f, w):
    lines, cur = [], []
    for wd in words:
        t = " ".join(x for x, _ in cur + [wd])
        if d.textlength(t, font=f) <= w or not cur: cur.append(wd)
        else: lines.append(cur); cur = [wd]
    lines.append(cur)
    return lines


def thumbnail(folder, top, big, unit, pill, bottom, header):
    """Cover v3 (Dec 2026), modelled on the top PF/finance Reels found with vidIQ:
    a news-style HEADLINE that states the consequence with a number, ONE word block
    highlighted, a labelled number (or labelled A vs B), very high contrast.
      <top>    = small tag above the headline, e.g. "PF wale dhyan do" (optional)
      <header> = the headline, 4-8 words; wrap the words to highlight in *stars*,
                 e.g. "PF nikaala? *₹41 lakh* ka nuksaan"
      <big>,<unit> = the number and what it means ("₹41 lakh", "58 ki umar tak ka nuksaan")
      <pill>   = for a comparison "label: value vs label: value",
                 e.g. "Aaj nikaala: ₹4.5 L vs 58 tak bante: ₹41 L" (VS split, both labelled)
    If assets/brand/face.png (transparent cutout of the owner) exists it is placed bottom right.
    Key content stays inside y 300..1560 (the 4:5 grid crop)."""
    BG, WH, YEL, RED, MUT = (12, 14, 13), (255, 255, 255), (255, 210, 48), (226, 45, 45), (170, 176, 172)
    im = Image.new("RGB", (1080, 1920), BG)
    lay = Image.new("RGB", (1080, 2400), BG); d = ImageDraw.Draw(lay)
    y = 0
    if top:
        tf = F("x", 40); tw = d.textlength(top.upper(), font=tf)
        d.rounded_rectangle((540 - tw / 2 - 30, y, 540 + tw / 2 + 30, y + 74), 14, fill=RED)
        d.text((540 - tw / 2, y + 12), top.upper(), font=tf, fill=WH)
        y += 120
    # headline with *highlight*
    words, hl = [], False
    for raw in header.split():
        st = raw.startswith("*"); en = raw.endswith("*")
        if st: hl = True
        words.append((raw.strip("*"), hl))
        if en: hl = False
    size = 124
    while True:
        hf = F("b", size); lines = _wrap(d, words, hf, 960)
        if len(lines) <= 3 or size <= 70: break
        size -= 6
    for ln in lines:
        t = " ".join(w for w, _ in ln); x = 540 - d.textlength(t, font=hf) / 2
        for i, (w, h) in enumerate(ln):
            piece = w + (" " if i < len(ln) - 1 else "")
            if h and i > 0 and not ln[i - 1][1]:
                x += 14
            if h:
                pw = d.textlength(w, font=hf)
                d.rectangle((x - 10, y + size * 0.18, x + pw + 10, y + size * 1.12), fill=YEL)
                d.text((x, y), piece, font=hf, fill=BG)
            else:
                d.text((x, y), piece, font=hf, fill=WH)
            x += d.textlength(piece, font=hf)
        y += int(size * 1.16)
    y += 50
    if " vs " in pill.lower():
        parts = [x.strip() for x in pill.replace(" VS ", " vs ").split(" vs ", 1)]
        boxes = []
        for prt in parts:
            lab, val = (prt.split(":", 1) + [""])[:2] if ":" in prt else ("", prt)
            boxes.append((lab.strip(), val.strip()))
        bh = 400
        for k, (lab, val) in enumerate(boxes):
            x0 = 50 if k == 0 else 560
            fill, col = ((48, 52, 50), WH) if k == 0 else (YEL, BG)
            d.rounded_rectangle((x0, y, x0 + 470, y + bh), 24, fill=fill)
            if lab:
                lf = F("s", 40)
                while d.textlength(lab, font=lf) > 420 and lf.size > 26: lf = F("s", lf.size - 2)
                d.text((x0 + 235 - d.textlength(lab, font=lf) / 2, y + 60), lab, font=lf, fill=col)
            vf = F("b", 120)
            while d.textlength(val, font=vf) > 420 and vf.size > 50: vf = F("b", vf.size - 6)
            d.text((x0 + 235 - d.textlength(val, font=vf) / 2, y + 160), val, font=vf, fill=col)
        d.ellipse((470, y + 130, 610, y + 270), fill=RED)
        center(d, y + 162, "VS", F("b", 60), WH)
        y += bh
    elif big:
        center(d, y, big, F("b", 230), YEL, 1000)
        y += 280
        if unit: center(d, y, unit, F("x", 56), WH, 980); y += 80
    has_face = (ROOT / "assets/brand/face.png").exists()
    mid = 860 if has_face else 930
    top_y = max(300, int(mid - y / 2))
    im.paste(lay.crop((0, 0, 1080, y)), (0, top_y))
    d = ImageDraw.Draw(im)
    face = ROOT / "assets/brand/face.png"
    if face.exists():
        fc = Image.open(face).convert("RGBA"); fc.thumbnail((520, 620))
        im.paste(fc, (1080 - fc.width - 10, 1560 - fc.height), fc)
    center(d, 1600, "RETIREMENT PLAN KARO", F("s", 34), MUT)
    im.save(folder / "cover.jpg", "JPEG", quality=92)
    return im


def frames(folder, top, big, unit, pill, bottom, header, out):
    spec = folder / "thumb.json"
    if spec.exists():  # thumbnails v4: one design for every cover (scripts/thumbs.py)
        sys.path.insert(0, str(ROOT / "scripts"))
        import thumbs
        thumbs.main(spec)
        im = Image.open(folder / "cover.jpg").convert("RGB")
    else:
        im = thumbnail(folder, top, big, unit, pill, bottom, header)
    im.save(out / "f0.png")
    n = 0
    for i in range(1, 11):
        src = folder / f"ig{i}.jpg"
        if not src.exists():
            break
        c = Image.new("RGB", (1080, 1920), DEEP); d = ImageDraw.Draw(c)
        center(d, 120, header.replace("*", ""), F("x", 58), GOLD)
        center(d, 205, "(Educational only. Guarantee nahi.)", F("s", 34), CREAM)
        c.paste(Image.open(src).convert("RGB"), (0, 300))
        c.save(out / f"f{i}.png"); n = i
    return n


def music(path, dur):
    sr = 48000; beat = 60 / 96; t = np.arange(int(sr * dur)) / sr; o = np.zeros_like(t)
    chords = [[220, 277.18, 329.63], [196, 246.94, 293.66], [174.61, 220, 261.63], [196, 246.94, 293.66]]
    bar = beat * 4
    for k in range(int(dur / bar) + 1):
        s = int(k * bar * sr); e = min(int((k + 1) * bar * sr), len(t))
        if s >= len(t): break
        tt = t[s:e] - t[s]; env = np.minimum(1, tt / 0.3) * np.exp(-tt * 0.35)
        for f in chords[k % 4]:
            o[s:e] += 0.10 * env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt))
    for b in range(int(dur / beat)):
        s = int(b * beat * sr); n = int(0.25 * sr); tt = np.arange(n) / sr
        if s + n > len(t): break
        f = 60 + 80 * np.exp(-tt * 30)
        o[s:s + n] += (0.55 if b % 2 == 0 else 0.25) * np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 14)
    fl = int(1.5 * sr); o[-fl:] *= np.linspace(1, 0, fl)
    o = o / np.abs(o).max() * 0.6; pcm = (o * 32767).astype("<i2")
    w = wave.open(str(path), "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes(np.column_stack([pcm, pcm]).ravel().tobytes()); w.close()


def main():
    # Owner's choice (21 Dec 2026): every Reel has a Hindi voice-over and moving numbers (scripts/voice_reel.py).
    # The old slideshow is only a fallback: add --slides at the end if the voice version cannot be made.
    slides = "--slides" in sys.argv
    if slides:
        sys.argv.remove("--slides")
    folder = Path(sys.argv[1]); args = sys.argv[2:8]
    if not slides:
        if not (folder / "reel.json").exists():
            sys.exit(f"Write {folder}/reel.json first (format: docstring of scripts/voice_reel.py), then run this again. "
                     "Fallback without voice: add --slides")
        subprocess.run([sys.executable, str(ROOT / "scripts" / "voice_reel.py"), str(folder)], check=True)
        return
    tmp = Path(tempfile.mkdtemp())
    n = frames(folder, *args, tmp)
    durs = [3.0] + [4.2] * n; X = 0.4
    for i, dsec in enumerate(durs):
        k = int(dsec * 30)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(tmp / f"f{i}.png"), "-vf",
                        f"scale=2160:3840,zoompan=z='1+0.06*on/{k}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={k}:s=1080x1920:fps=30,format=yuv420p",
                        "-frames:v", str(k), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", str(tmp / f"c{i}.mp4")], check=True)
    total = sum(durs) - X * n
    music(tmp / "m.wav", total + 1)
    inputs = sum([["-i", str(tmp / f"c{i}.mp4")] for i in range(len(durs))], []) + ["-i", str(tmp / "m.wav")]
    fc, off, prev = [], 0.0, "0"
    for i in range(1, len(durs)):
        off += durs[i - 1] - X
        fc.append(f"[{prev}][{i}]xfade=transition=fade:duration={X}:offset={off:.2f}[a{i}]"); prev = f"a{i}"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(fc), "-map", f"[{prev}]",
                    "-map", f"{len(durs)}:a", "-shortest", "-c:v", "libx264", "-profile:v", "high", "-pix_fmt", "yuv420p",
                    "-r", "30", "-preset", "veryfast", "-crf", "21", "-c:a", "aac", "-ar", "48000", "-b:a", "128k",
                    "-movflags", "+faststart", str(folder / "short.mp4")], check=True)
    print(folder / "short.mp4", f"{total:.1f}s")


if __name__ == "__main__":
    main()
