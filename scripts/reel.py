"""Make the 1080x1920 Reel/Short from the carousel (higher retention version).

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


def thumbnail(folder, top, big, unit, pill, bottom, header):
    """Cover built on what top finance thumbnails share (Dec 2026 research):
    ONE big number, 3-6 words of hook text, high contrast, plain background,
    everything inside the centre square so the Instagram grid never cuts it.
    If <pill> contains " vs " (e.g. "₹92 L vs ₹34 L"), a split VERSUS cover is drawn."""
    BG, WHITE_, YEL, MUT = (16, 22, 20), (255, 255, 255), (255, 206, 60), (150, 160, 155)
    im = Image.new("RGB", (1080, 1920), BG); d = ImageDraw.Draw(im)
    # centre square = y 420..1500
    d.rectangle((0, 420, 1080, 432), fill=YEL)
    words = header.split()
    hf = F("b", 96); lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=hf) <= 960 or not cur: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur)
    while len(lines) > 2 and hf.size > 64:
        hf = ImageFont.truetype(hf.path, hf.size - 8); lines, cur = [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if d.textlength(t, font=hf) <= 980 or not cur: cur = t
            else: lines.append(cur); cur = w
        lines.append(cur)
    y = 500
    for ln in lines[:3]:
        center(d, y, ln, hf, WHITE_, 980); y += int(hf.size * 1.12)
    if " vs " in pill.lower():
        a_, b_ = [x.strip() for x in pill.replace(" VS ", " vs ").split(" vs ", 1)]
        top_y = max(y + 60, 800)
        d.rectangle((60, top_y, 520, top_y + 430), fill=YEL)
        d.rectangle((560, top_y, 1020, top_y + 430), fill=(36, 46, 42))
        f1 = F("b", 120)
        for txt, x0, col in ((a_, 60, BG), (b_, 560, WHITE_)):
            f = f1
            while d.textlength(txt, font=f) > 420 and f.size > 50:
                f = ImageFont.truetype(f.path, f.size - 6)
            d.text((x0 + 230 - d.textlength(txt, font=f) / 2, top_y + 150), txt, font=f, fill=col)
        d.ellipse((470, top_y + 160, 610, top_y + 300), fill=BG, outline=YEL, width=6)
        center(d, top_y + 195, "VS", F("b", 56), YEL)
    else:
        top_y = max(y + 40, 780)
        center(d, top_y, big, F("b", 300), YEL, 1000)
        center(d, top_y + 340, unit, F("b", 120), YEL, 1000)
    center(d, 1440, "RETIREMENT PLAN KARO", F("s", 34), MUT)
    im.save(folder / "cover.jpg", "JPEG", quality=92)
    return im


def frames(folder, top, big, unit, pill, bottom, header, out):
    im = thumbnail(folder, top, big, unit, pill, bottom, header)
    im.save(out / "f0.png")
    n = 0
    for i in range(1, 11):
        src = folder / f"ig{i}.jpg"
        if not src.exists():
            break
        c = Image.new("RGB", (1080, 1920), DEEP); d = ImageDraw.Draw(c)
        center(d, 120, header, F("x", 58), GOLD)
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
    folder = Path(sys.argv[1]); args = sys.argv[2:8]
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
