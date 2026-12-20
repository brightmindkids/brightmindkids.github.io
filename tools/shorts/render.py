#!/usr/bin/env python3
"""Render a Bright Mind Kids manners Short (1080x1920, ~45-60 s) from a story JSON.

    python3 tools/shorts/render.py story.json out.mp4

Needs: python3, ffmpeg, Playwright with Chromium (pip install playwright && python3 -m playwright install chromium),
kokoro-onnx + soundfile + numpy (pip install kokoro-onnx soundfile). The voice model files are downloaded once
into ~/.cache/kokoro from the kokoro-onnx GitHub release.

Story JSON:
{
  "slug": "sami-says-sorry",
  "title": "Sami broke Lina's tower...",            # on-screen hook banner, max ~45 characters
  "manner": "Saying sorry",                         # small label on the banner
  "scenes": [
    {"bg": "home",
     "chars": [{"id": "sami", "x": 0.32, "expr": "surprised", "pose": "cover"}, ...],
     "props": [{"id": "blocks", "x": 0.6, "y": 0.77}],
     "sparkle": false,
     "lines": [{"who": "narrator", "text": "..."}, {"who": "lina", "text": "..."}]}
  ],
  "chant": ["I'm sorry", "Are you okay?"],         # end card words, said by the narrator ("Say it with me!")
  "youtube": {"title": "...", "description": "...", "tags": ["..."]}
}
"""
import json, os, sys, math, random, subprocess, tempfile, pathlib, html, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kit  # noqa: E402

FPS = 30
SR = 24000
VOICES = {  # who -> (kokoro voice, speed, pitch factor)
    "narrator": ("af_heart", 0.95, 1.0),
    "sami": ("am_puck", 1.0, 1.24), "omar": ("am_echo", 1.0, 1.26), "jad": ("af_nicole", 1.0, 1.32),
    "lina": ("af_sky", 1.0, 1.2),
    "mama": ("af_bella", 0.97, 1.0), "baba": ("am_michael", 0.95, 1.0),
    "teta": ("bf_emma", 0.9, 1.0), "ms_sara": ("af_sarah", 0.97, 1.0),
}
NAMES = {"sami": "Sami", "lina": "Lina", "jad": "Jad", "omar": "Omar", "mama": "Mama", "baba": "Baba",
         "teta": "Teta", "ms_sara": "Ms. Sara"}
NAME_COL = {"sami": "#E0943A", "lina": "#E8604C", "jad": "#3C8D5A", "omar": "#236A78", "mama": "#2F8F9D",
            "baba": "#3C6FB0", "teta": "#8A5FB0", "ms_sara": "#6A5ACD"}
MODEL_URLS = {
    "kokoro-v1.0.int8.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx",
    "voices-v1.0.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin",
}


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


# ------------------------------------------------------------------ voice
_tts = None


def tts():
    global _tts
    if _tts is None:
        from kokoro_onnx import Kokoro
        cache = pathlib.Path.home() / ".cache" / "kokoro"
        cache.mkdir(parents=True, exist_ok=True)
        for name, url in MODEL_URLS.items():
            if not (cache / name).exists():
                print("downloading", name)
                urllib.request.urlretrieve(url, cache / name)
        _tts = Kokoro(str(cache / "kokoro-v1.0.int8.onnx"), str(cache / "voices-v1.0.bin"))
    return _tts


def speak(text, who, path):
    """Write a mono 24 kHz wav for one line; returns its duration in seconds."""
    import numpy as np, soundfile as sf
    voice, speed, pitch = VOICES.get(who, VOICES["narrator"])
    lang = "en-gb" if voice.startswith("b") else "en-us"
    samples, sr = tts().create(text, voice=voice, speed=speed, lang=lang)
    samples = np.asarray(samples, dtype="float32")
    raw = str(path) + ".raw.wav"
    sf.write(raw, samples, sr)
    if pitch != 1.0:  # raise the pitch for children's voices, keep the speed
        run(["ffmpeg", "-y", "-i", raw, "-af", f"asetrate={int(sr*pitch)},aresample={SR},atempo={1/pitch:.4f}", "-ar", str(SR), "-ac", "1", str(path)])
    else:
        run(["ffmpeg", "-y", "-i", raw, "-ar", str(SR), "-ac", "1", str(path)])
    os.remove(raw)
    d, _ = sf.read(str(path))
    return len(d) / SR


# ------------------------------------------------------------------ music bed (generated, so no copyright issues)

def music(seconds, path, seed=7):
    import numpy as np, soundfile as sf
    rnd = random.Random(seed)
    sr = 44100
    n = int(seconds * sr) + sr
    out = np.zeros(n, dtype="float32")
    bpm = 96
    beat = 60 / bpm
    keys = [261.63, 293.66, 329.63, 392.0, 440.0, 523.25, 587.33, 659.25]  # C major pentatonic, 2 octaves
    chords = [[130.81, 196.0, 261.63], [110.0, 164.81, 220.0], [87.31, 130.81, 174.61], [98.0, 146.83, 196.0]]

    def note(freq, start, dur, vol, bright=3):
        i0 = int(start * sr)
        L = int(dur * sr)
        if i0 >= n:
            return
        L = min(L, n - i0)
        t = np.arange(L) / sr
        env = np.exp(-t * (4.5 if bright else 1.2)) * np.minimum(1, t * 200)
        w = sum(np.sin(2 * np.pi * freq * k * t) / (k ** 1.6) for k in range(1, bright + 2))
        out[i0:i0 + L] += (vol * env * w).astype("float32")

    t = 0.0
    bar = 0
    while t < seconds:
        ch = chords[bar % 4]
        for f in ch:  # soft pad
            note(f, t, beat * 4.2, 0.035, bright=0)
        for b in range(8):  # marimba-like melody in eighths, sparse
            if rnd.random() < 0.62:
                note(rnd.choice(keys), t + b * beat / 2, 0.6, 0.06)
        t += beat * 4
        bar += 1
    fade = int(1.5 * sr)
    out[:int(0.5 * sr)] *= np.linspace(0, 1, int(0.5 * sr))
    end = int(seconds * sr)
    out[end - fade:end] *= np.linspace(1, 0, fade)
    out[end:] = 0
    out /= max(1e-6, np.abs(out).max())
    sf.write(path, out[:end] * 0.9, sr)


# ------------------------------------------------------------------ images

def font_css():
    import base64
    def src(name):
        return "data:font/woff2;base64," + base64.b64encode((HERE / "fonts" / name).read_bytes()).decode()
    return ("<style>"
            f"@font-face{{font-family:Fredoka;font-weight:600;src:url({src('fredoka-latin-600-normal.woff2')})}}"
            f"@font-face{{font-family:Fredoka;font-weight:700;src:url({src('fredoka-latin-700-normal.woff2')})}}"
            f"@font-face{{font-family:Nunito;font-weight:800;src:url({src('nunito-latin-800-normal.woff2')})}}"
            "html,body{margin:0;background:transparent}</style>")


def banner_html(title, manner):
    return f"""<div style="position:absolute;left:0;top:0;width:1080px;height:1920px">
<div style="position:absolute;top:120px;left:60px;right:60px;text-align:center">
<div style="display:inline-block;background:#1F2A4A;color:#FFC94A;font:700 34px Fredoka;letter-spacing:2px;padding:12px 30px;border-radius:999px;text-transform:uppercase">{html.escape(manner)}</div>
<div style="margin-top:22px;background:#FFFFFF;border-radius:40px;padding:30px 36px;box-shadow:0 14px 0 #1F2A4A22;font:700 70px/1.12 Fredoka;color:#1F2A4A">{html.escape(title)}</div>
</div></div>"""


def caption_html(text, who):
    tag = ""
    if who != "narrator":
        tag = (f'<div style="display:inline-block;background:{NAME_COL.get(who, "#236A78")};color:#fff;font:700 36px Fredoka;'
               f'padding:8px 26px;border-radius:999px;margin-bottom:-18px;position:relative;z-index:2">{html.escape(NAMES.get(who, who))}</div><br>')
    quote = f"“{html.escape(text)}”" if who != "narrator" else html.escape(text)
    size = 58 if len(text) < 70 else 50 if len(text) < 110 else 44
    return f"""<div style="position:absolute;left:0;top:0;width:1080px;height:1920px">
<div style="position:absolute;left:56px;right:56px;bottom:150px;text-align:center">{tag}
<div style="background:#FFFFFFF2;border:6px solid #1F2A4A;border-radius:36px;padding:34px 36px;font:700 {size}px/1.22 Fredoka;color:#1F2A4A;box-shadow:0 12px 0 #1F2A4A33">{quote}</div>
</div></div>"""


def endcard_html(words):
    cols = ["#E0943A", "#236A78", "#E8604C", "#C2547A"]
    cards = "".join(f'<div style="margin:22px auto;width:820px;background:#fff;border:6px solid {cols[i%4]};border-radius:40px;padding:30px;'
                    f'font:700 84px Fredoka;color:{cols[i%4]}">{html.escape(w)}</div>' for i, w in enumerate(words))
    rnd = random.Random(3)
    conf = "".join(f'<div style="position:absolute;left:{rnd.randint(0,1060)}px;top:{rnd.randint(0,1900)}px;width:18px;height:18px;border-radius:4px;'
                   f'background:{rnd.choice(cols+["#FFC94A"])};opacity:.45;transform:rotate({rnd.randint(0,90)}deg)"></div>' for _ in range(70))
    return f"""<div style="position:absolute;left:0;top:0;width:1080px;height:1920px;background:#E9F6F2;overflow:hidden">{conf}
<div style="position:absolute;top:300px;left:0;right:0;text-align:center">
<div style="display:inline-block;background:#1F2A4A;color:#FFC94A;font:700 44px Fredoka;letter-spacing:2px;padding:16px 40px;border-radius:999px">SAY IT WITH ME!</div>
<div style="margin-top:60px">{cards}</div>
<div style="margin-top:80px;font:700 54px Fredoka;color:#1F2A4A">A new kindness story every day 💛</div>
</div></div>"""


def shoot(page, body, path, transparent=False):
    page.set_content("<!doctype html><html><head>" + font_css() + "</head><body>" + body + "</body></html>")
    page.evaluate("document.fonts.ready.then(() => document.fonts.size)")
    page.wait_for_timeout(120)
    page.screenshot(path=str(path), omit_background=transparent)


# ------------------------------------------------------------------ main

def validate(story):
    """Return a list of problems (empty when the story can be rendered)."""
    errs = []
    for k in ("slug", "title", "scenes", "youtube"):
        if k not in story:
            errs.append(f"missing {k}")
    words = 0
    for i, sc in enumerate(story.get("scenes", [])):
        if sc.get("bg") not in kit.BACKGROUNDS:
            errs.append(f"scene {i+1}: unknown bg {sc.get('bg')!r} (use {', '.join(kit.BACKGROUNDS)})")
        for ch in sc.get("chars", []):
            if ch.get("id") not in kit.CAST:
                errs.append(f"scene {i+1}: unknown character {ch.get('id')!r}")
            if ch.get("pose", "down") not in kit.POSES:
                errs.append(f"scene {i+1}: unknown pose {ch.get('pose')!r}")
            if ch.get("expr", "happy") not in ("happy", "big_smile", "sad", "cry", "surprised", "upset", "thinking", "shy", "proud", "neutral"):
                errs.append(f"scene {i+1}: unknown expr {ch.get('expr')!r}")
        for pr in sc.get("props", []):
            if pr.get("id") not in kit.PROPS:
                errs.append(f"scene {i+1}: unknown prop {pr.get('id')!r}")
        if not sc.get("lines"):
            errs.append(f"scene {i+1}: no lines")
        for ln in sc.get("lines", []):
            if ln.get("who", "narrator") not in VOICES:
                errs.append(f"scene {i+1}: unknown speaker {ln.get('who')!r}")
            words += len(ln.get("text", "").split())
            if len(ln.get("text", "")) > 150:
                errs.append(f"scene {i+1}: a line is over 150 characters; split it")
    if len(story.get("title", "")) > 48:
        errs.append("title (on-screen hook) is over 48 characters")
    yt = story.get("youtube", {})
    if len(yt.get("title", "")) > 100 or not yt.get("title"):
        errs.append("youtube.title missing or over 100 characters")
    if not 90 <= words <= 140:
        errs.append(f"story has {words} spoken words; aim for 100-130 (about 45-60 s)")
    return errs


def render(story_path, out_path):
    story = json.load(open(story_path, encoding="utf-8"))
    problems = validate(story)
    if problems:
        print("STORY PROBLEMS:\n- " + "\n- ".join(problems))
        sys.exit(2)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="short_"))
    GAP, LEAD, TAIL = 0.35, 0.35, 0.45

    # 1) voices and timing
    timeline = []  # (scene_index, start, end, who, text, wav)
    t = 0.0
    scene_spans = []
    for si, sc in enumerate(story["scenes"]):
        s0 = t
        t += LEAD
        for li, ln in enumerate(sc["lines"]):
            wav = tmp / f"s{si}_{li}.wav"
            d = speak(ln["text"], ln.get("who", "narrator"), wav)
            timeline.append((si, t, t + d, ln.get("who", "narrator"), ln["text"], wav))
            t += d + GAP
        t += TAIL - GAP
        scene_spans.append((s0, t))
    # end card: "Say it with me! <word>. <word>."
    chant = story.get("chant") or []
    e0 = t
    t += 0.3
    if chant:
        intro = tmp / "chant_intro.wav"
        d = speak("Say it with me!", "narrator", intro)
        timeline.append((-1, t, t + d, "narrator", "", intro)); t += d + 0.5
        for ci, w in enumerate(chant):
            wav = tmp / f"chant_{ci}.wav"
            d = speak(w + "!", "narrator", wav)
            timeline.append((-1, t, t + d, "narrator", "", wav)); t += d + 0.9
    outro = tmp / "outro.wav"
    d = speak("See you tomorrow for a new story!", "narrator", outro)
    timeline.append((-1, t, t + d, "narrator", "", outro)); t += d + 0.8
    end_span = (e0, t)
    total = t
    print(f"duration {total:.1f}s")

    # 2) audio: voices on a timeline + music bed
    import numpy as np, soundfile as sf
    voice = np.zeros(int(total * SR) + SR, dtype="float32")
    for _, st, en, who, text, wav in timeline:
        d, _ = sf.read(str(wav), dtype="float32")
        i = int(st * SR)
        voice[i:i + len(d)] += d[: len(voice) - i]
    sf.write(tmp / "voice.wav", voice[: int(total * SR)], SR)
    music(total, str(tmp / "music.wav"), seed=sum(map(ord, story.get("slug", "x"))))
    run(["ffmpeg", "-y", "-i", str(tmp / "voice.wav"), "-i", str(tmp / "music.wav"), "-filter_complex",
         "[0:a]aresample=44100,volume=1.6[v];[1:a]volume=0.085[m];[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
         "-map", "[a]", "-ar", "44100", "-ac", "2", str(tmp / "mix.wav")])

    # 3) images
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        for si, sc in enumerate(story["scenes"]):
            shoot(page, kit.scene_svg(sc), tmp / f"scene{si}.png")
        shoot(page, banner_html(story["title"], story.get("manner", "Good manners")), tmp / "banner.png", transparent=True)
        for k, (si, st, en, who, text, wav) in enumerate(timeline):
            if text:
                shoot(page, caption_html(text, who), tmp / f"cap{k}.png", transparent=True)
        shoot(page, endcard_html(chant or ["Be kind!"]), tmp / "end.png")
        b.close()

    # 4) video segments: slow zoom on each scene + captions
    segs = []
    for si, sc in enumerate(story["scenes"]):
        s0, s1 = scene_spans[si]
        dur = s1 - s0
        frames = int(round(dur * FPS))
        z_end = 1.07
        zx = "iw/2-(iw/zoom/2)" + ("" if si % 2 == 0 else "+20")
        inputs = ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", str(tmp / f"scene{si}.png")]
        filt = (f"[0:v]scale=1188:2112,zoompan=z='min(1+{(z_end-1)/max(frames,1):.6f}*on,{z_end})':x='{zx}':y='ih/2-(ih/zoom/2)':"
                f"d=1:s=1080x1920:fps={FPS}[bg]")
        last = "bg"
        idx = 1
        overlays = []
        if si == 0:  # hook banner during the first scene
            overlays.append((tmp / "banner.png", 0.0, dur))
        for k, (tsi, st, en, who, text, wav) in enumerate(timeline):
            if tsi == si and text:
                overlays.append((tmp / f"cap{k}.png", st - s0 - 0.08, en - s0 + 0.25))
        for png, a, z in overlays:
            inputs += ["-i", str(png)]
            filt += f";[{last}][{idx}:v]overlay=0:0:enable='between(t,{max(0,a):.3f},{z:.3f})'[o{idx}]"
            last = f"o{idx}"
            idx += 1
        filt += f";[{last}]fade=t=in:st=0:d=0.25,fade=t=out:st={max(0,dur-0.25):.3f}:d=0.25,format=yuv420p[out]"
        seg = tmp / f"seg{si}.mp4"
        run(["ffmpeg", "-y", *inputs, "-filter_complex", filt, "-map", "[out]", "-t", f"{dur:.3f}", "-r", str(FPS),
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", str(seg)])
        segs.append(seg)
    e0, e1 = end_span
    dur = e1 - e0
    seg = tmp / "seg_end.mp4"
    run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}", "-i", str(tmp / "end.png"), "-vf",
         f"fade=t=in:st=0:d=0.3,fade=t=out:st={dur-0.4:.3f}:d=0.4,format=yuv420p", "-r", str(FPS),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", str(seg)])
    segs.append(seg)
    (tmp / "list.txt").write_text("".join(f"file '{s}'\n" for s in segs))
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(tmp / "list.txt"), "-i", str(tmp / "mix.wav"),
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out_path)])
    # cover frame for checks
    run(["ffmpeg", "-y", "-ss", "1.5", "-i", str(out_path), "-frames:v", "1", str(pathlib.Path(out_path).with_suffix(".jpg"))])
    print("wrote", out_path, f"{os.path.getsize(out_path)/1e6:.1f} MB, {total:.1f}s")
    return total


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    render(sys.argv[1], sys.argv[2])
