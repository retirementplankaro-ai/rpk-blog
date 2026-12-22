"""Real Reel/Short with a Hindi voice-over, moving numbers and captions (owner's choice, 21 Dec 2026).

Usage:  python3 scripts/voice_reel.py public/social/<folder>
Needs:  <folder>/thumb.json already rendered by thumbs.py (cover.jpg = first frame, same colour theme)
        <folder>/reel.json (below)
        pip install --break-system-packages kokoro-onnx soundfile numpy pillow
Writes: <folder>/short.mp4  1080x1920 H.264 High yuv420p 30fps, AAC 48 kHz

Voice: Kokoro v1.0 (Apache 2.0), free, runs here; the model (about 350 MB) is downloaded from GitHub once
per session. Voices: hm_omega (male, default), hm_psi, hf_alpha, hf_beta (female). No paid credits.

reel.json = {"voice":"hm_omega", "speed":1.2, "scenes":[ ... 5-7 scenes ... ]}
Every scene: "say" = what is spoken, in DEVANAGARI, numbers written in words
             ("सत्तर हज़ार दो सौ रुपये"), abbreviations as sounds ("एच आर", "आई टी आर");
             "cap" = the same line in Hinglish for the on-screen caption ("₹70,200");
             "type":
  cover : cover.jpg with a slow zoom (always scene 1; the answer number is already on it)
  count : {"title","value":70200,"prefix":"₹","suffix":"","note"}   number counts up
  bars  : {"title","items":[["New regime",0,"₹0"],["Old regime",70200,"₹70,200"]]}   bars grow (2-4)
  rows  : {"title","items":["...","..."]}   lines slide in one by one (2-4, short)
  cta   : {"title","tool"}   last scene, the send prompt
Keep the total 18-28 s (about 55-65 spoken words, speed 1.2). No emoji, no arrows, no fund names, no guarantees.
"""
import json
import math
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import thumbs as TH
import reel as OLD

W, H, FPS, SR = 1080, 1920, 30, 48000
CACHE = Path.home() / ".cache" / "rpk-tts"
BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
WHITE = (255, 255, 255)


def voice_model():
    from kokoro_onnx import Kokoro
    CACHE.mkdir(parents=True, exist_ok=True)
    for n in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        p = CACHE / n
        if not p.exists():
            print("downloading", n)
            tmp = p.with_suffix(".part")
            urllib.request.urlretrieve(BASE + n, tmp)
            tmp.rename(p)
    return Kokoro(str(CACHE / "kokoro-v1.0.onnx"), str(CACHE / "voices-v1.0.bin"))


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def pop(x):
    """0 -> 1 with a small overshoot."""
    x = max(0.0, min(1.0, x))
    return 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


def paste(im, layer, cx, cy, scale=1.0, alpha=1.0):
    if scale <= 0.02 or alpha <= 0:
        return
    if abs(scale - 1) > 0.004:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BILINEAR)
    if alpha < 1:
        layer = layer.copy()
        layer.putalpha(layer.split()[3].point(lambda v: int(v * alpha)))
    x, y = int(cx - layer.width / 2), int(cy - layer.height / 2)
    im.paste(layer, (x, y), layer)


def lines(text, size, maxw):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if TH.F(size).getlength(t) > maxw and cur:
            out.append(cur); cur = w
        else:
            cur = t
    return out + [cur]


def block(text, size, maxw=940):
    ls = [TH.white_line(l, TH.fit(l, maxw, size)) for l in lines(text, size, maxw)]
    h = int(size * 1.25)
    L = Image.new("RGBA", (W, h * len(ls) + 40), (0, 0, 0, 0))
    for i, l in enumerate(ls):
        L.alpha_composite(l, ((W - l.width) // 2, i * h))
    return L


def chunks(cap, n=26):
    out, cur = [], ""
    for w in cap.split():
        t = (cur + " " + w).strip()
        if len(t) > n and cur:
            out.append(cur); cur = w
        else:
            cur = t
        if cur.endswith((".", "?", ",")) and len(cur) > 8:
            out.append(cur); cur = ""
    return out + ([cur] if cur else [])


class Scene:
    def __init__(self, sc, T, cover):
        self.s, self.T, self.kind = sc, T, sc["type"]
        self.cover = cover
        if self.kind != "cover":
            self.title = block(sc["title"], 84 if self.kind != "cta" else 96)
        parts = chunks(sc["cap"])
        tot = sum(len(p) + 4 for p in parts)
        self.caps, a = [], 0.0
        for p in parts:
            b = a + (len(p) + 4) / tot
            self.caps.append((a, b, TH.sticker(p, TH.fit(p, 860, 60), T["hl"], T["hlf"], 0, 30, 14)))
            a = b
        if self.kind == "rows":
            self.rows = []
            for i, t in enumerate(sc["items"]):
                L = Image.new("RGBA", (920, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
                d.rounded_rectangle((0, 0, 919, 149), 26, fill=(0, 0, 0, 170), outline=T["num"], width=4)
                d.text((50, 75), str(i + 1), font=TH.F(76), fill=T["num"], anchor="lm")
                d.text((140, 75), t, font=TH.F(TH.fit(t, 740, 56)), fill=WHITE, anchor="lm")
                self.rows.append(L)
        if self.kind == "count" and sc.get("note"):
            self.note = TH.sticker(sc["note"], TH.fit(sc["note"], 820, 54), WHITE, (16, 16, 16), 0, 30, 10)
        if self.kind == "cta":
            self.tool = TH.sticker(sc["tool"], TH.fit(sc["tool"], 800, 60), WHITE, (16, 16, 16), 0, 34, 16)

    def draw(self, bg, t, dur, speech):
        """t = seconds inside the scene, speech = seconds of voice."""
        T, sc = self.T, self.s
        if self.kind == "cover":
            z = 1 + 0.07 * t / dur
            w, h = W / z, H / z
            im = self.cover.resize((W, H), Image.BILINEAR, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
        else:
            z = 40 + 40 * math.sin(t * 0.9)
            im = bg.crop((int(z), int(80 - z), int(z) + W, int(80 - z) + H))
            paste(im, self.title, W / 2, 380 + self.title.height / 2 - 60 * (1 - ease(t / 0.35)), 1, ease(t / 0.3))
            top = 380 + self.title.height + 60
            if self.kind == "count":
                p = ease((t - 0.25) / min(1.3, dur * 0.5))
                txt = sc.get("prefix", "") + OLD_indian(sc["value"] * p) + sc.get("suffix", "")
                full = sc.get("prefix", "") + OLD_indian(sc["value"]) + sc.get("suffix", "")
                size = TH.fit(full, 940, 260)
                k = 1 + 0.05 * math.exp(-max(0, t - 1.5) * 6) * (t > 1.5)
                paste(im, TH.outlined(txt, size, T["num"]), W / 2, top + 190, pop((t - 0.2) / 0.3) * k)
                if sc.get("note"):
                    paste(im, self.note, W / 2, top + 430, pop((t - 1.3) / 0.3))
            elif self.kind == "bars":
                d = ImageDraw.Draw(im, "RGBA")
                n, mx = len(sc["items"]), max(v for _, v, _ in sc["items"]) or 1
                bw, base, full = min(300, 820 // n), 1290, 1290 - top - 130
                for i, (lab, v, show) in enumerate(sc["items"]):
                    p = ease((t - 0.3 - 0.45 * i) / 0.9)
                    cx = W / 2 + (i - (n - 1) / 2) * (bw + 110)
                    h = max(14, full * v / mx * p)
                    col = T["num"] if i == 0 else (235, 60, 60)
                    d.rounded_rectangle((cx - bw / 2, base - h, cx + bw / 2, base), 18, fill=col)
                    d.text((cx, base + 45), lab, font=TH.F(TH.fit(lab, bw + 90, 46)), fill=WHITE, anchor="mm")
                    if p > 0.05:
                        paste(im, TH.outlined(show, TH.fit(show, bw + 90, 100), WHITE), cx, base - h - 65, pop((t - 0.3 - 0.45 * i) / 0.4))
            elif self.kind == "rows":
                step = max(0.35, speech * 0.75 / len(self.rows))
                for i, L in enumerate(self.rows):
                    q = ease((t - 0.2 - i * step) / 0.35)
                    paste(im, L, W / 2 + 500 * (1 - q), top + 90 + i * 185, 1, q)
            elif self.kind == "cta":
                paste(im, self.tool, W / 2, top + 100, pop((t - 0.6) / 0.3) * (1 + 0.025 * math.sin(t * 6)))
                ImageDraw.Draw(im).text((W / 2, top + 220), "retirementplankaro.com", font=TH.F(50, "800ExtraBold"), fill=WHITE, anchor="mm")
            TH.brand(im, 1590, 32)
        x = t / speech
        for a, b, L in self.caps:
            if a <= x < b or (b > 0.999 and x >= b):
                paste(im, L, W / 2, 1740 if self.kind == "cover" else 1450, 0.85 + 0.15 * pop((x - a) * speech / 0.18))
        return im


def OLD_indian(v):
    import slides
    return slides.indian(round(v))


def main():
    folder = Path(sys.argv[1])
    spec = json.loads((folder / "reel.json").read_text())
    th = json.loads((folder / "thumb.json").read_text())
    T = TH.THEMES[th["_theme_used"]]
    k = voice_model()
    voice, speed = spec.get("voice", "hm_omega"), spec.get("speed", 1.2)
    track, times = [], []
    for sc in spec["scenes"]:
        a, sr = k.create(sc["say"], voice=voice, speed=speed, lang="hi")
        n = int(len(a) * SR / sr)
        a = np.interp(np.arange(n) * sr / SR, np.arange(len(a)), a)
        speech = n / SR
        dur = math.ceil((speech + 0.28) * FPS) / FPS
        track.append(np.pad(a, (0, int(round(dur * SR)) - n)))
        times.append((dur, speech))
    v = np.concatenate(track); v = v / np.abs(v).max() * 0.9
    total = len(v) / SR
    tmp = Path(tempfile.mkdtemp())
    OLD.music(tmp / "m.wav", total + 0.5)
    m, _ = sf.read(tmp / "m.wav")
    mix = v + m[:len(v), 0] * 0.13
    sf.write(tmp / "a.wav", np.column_stack([mix, mix]) / max(1, np.abs(mix).max()) * 0.97, SR)
    bg = TH.background(W + 80, H + 80, T, H * 0.42).convert("RGB")
    cover = Image.open(folder / "cover.jpg").convert("RGB")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(tmp / "a.wav"), "-c:v", "libx264", "-profile:v", "high",
                           "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-ar", str(SR),
                           "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(folder / "short.mp4")], stdin=subprocess.PIPE)
    done = 0.0
    for sc, (dur, speech) in zip(spec["scenes"], times):
        S = Scene(sc, T, cover)
        for f in range(round(dur * FPS)):
            im = S.draw(bg, f / FPS, dur, speech)
            ImageDraw.Draw(im).rectangle((0, 0, W * (done + f / FPS) / total, 10), fill=T["num"])
            ff.stdin.write(im.convert("RGB").tobytes())
        done += dur
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg failed")
    print(folder / "short.mp4", f"{total:.1f}s", [round(d, 1) for d, _ in times])


if __name__ == "__main__":
    main()
