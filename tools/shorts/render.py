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
NAME_COL = {"sami": "#2E86DE", "lina": "#E8604C", "jad": "#3C8D5A", "omar": "#236A78", "mama": "#2F8F9D",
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


ANIM_JS = r"""
function q(id){ return document.getElementById(id); }
function ease(k){ k = Math.max(0, Math.min(1, k)); return k < .5 ? 2*k*k : 1 - Math.pow(-2*k + 2, 2) / 2; }
window.frame = function(t, f){
  const D = window.ANIM;
  const dur = D.dur;
  const cam = q('cam');
  const p = Math.min(1, t / Math.max(dur, 0.01));
  const dir = D.dir || 1;
  const z = dir > 0 ? 1.05 + 0.06 * ease(p) : 1.11 - 0.06 * ease(p);
  const pan = dir * 16 * (ease(p) - 0.5);
  const shake = D.bg === 'bus' ? Math.sin(t * 19) * 2.2 + Math.sin(t * 7.3) * 1.4 : 0;
  cam.style.transform = `translate(${pan.toFixed(2)}px, ${shake.toFixed(2)}px) scale(${z.toFixed(4)})`;
  const bgl = q('bgl'); if (bgl) bgl.setAttribute('transform', `translate(${(-pan * 0.7).toFixed(2)},0)`);
  if (D.iris) {
    const k = ease(t / 0.5);
    cam.style.clipPath = k >= 1 ? 'none' : `circle(${(k * 1500).toFixed(0)}px at 540px 1100px)`;
    q('fade').style.opacity = (1 - Math.min(1, Math.max(0, dur - t) / 0.2)).toFixed(3);
    document.body.style.background = '#FFF8EC';
  } else {
    const fade = Math.min(1, t / 0.22, Math.max(0, (dur - t)) / 0.22);
    q('fade').style.opacity = (1 - fade).toFixed(3);
  }
  D.chars.forEach((c, i) => {
    const ph = i * 1.7 + 0.4;
    const lv = c.lv[f] || 0;
    const talking = lv > 0 || (c.lv[f-2] || 0) > 0 || (c.lv[f+2] || 0) > 0;
    const bob = Math.sin(2 * Math.PI * t / 1.7 + ph) * 4;
    const br = Math.sin(2 * Math.PI * t / 2.6 + ph);
    const up = q(c.pid + '_up'); if (up) up.setAttribute('transform', `translate(0,${bob.toFixed(2)}) scale(${(1 + 0.006 * br).toFixed(4)},${(1 + 0.016 * br).toFixed(4)})`);
    const nk = c.rig.neck;
    let tilt = Math.sin(t * 0.9 + ph) * 2.2;
    if (talking) tilt += Math.sin(t * 8.5 + ph) * 3;
    if (c.expr === 'thinking') tilt += 6;
    const hd = q(c.pid + '_head'); if (hd) hd.setAttribute('transform', `rotate(${tilt.toFixed(2)} ${nk[0]} ${nk[1]})`);
    const closed = ['shy','big_smile','proud','cry'].includes(c.expr);
    const ey = c.rig.eyeY;
    const blink = !closed && ((t + ph * 0.8) % 3.3) < 0.12;
    const eyes = q(c.pid + '_eyes'); if (eyes) eyes.setAttribute('transform', blink ? `translate(0,${ey}) scale(1,0.12) translate(0,${-ey})` : '');
    if (eyes) {
      const look = c.expr === 'thinking' ? [-3, -6] : [4 + 2 * Math.sin(Math.floor(t / 1.4 + ph) * 2.1), Math.sin(Math.floor(t / 1.9 + ph) * 1.7) * 2];
      eyes.querySelectorAll('.pup').forEach(e => e.setAttribute('transform', `translate(${look[0].toFixed(1)},${look[1].toFixed(1)})`));
    }
    const mc = q(c.pid + '_mc'), m1 = q(c.pid + '_mo1'), m2 = q(c.pid + '_mo2');
    if (mc && m1 && m2) { mc.style.display = lv ? 'none' : ''; m1.style.display = lv === 1 ? '' : 'none'; m2.style.display = lv === 2 ? '' : 'none'; }
    const sL = c.rig.shoulderL, sR = c.rig.shoulderR;
    let aL = Math.sin(t * 2 + ph) * 2.5, aR = -Math.sin(t * 2 + ph) * 2.5;
    if (c.pose === 'wave') aR = Math.sin(t * 7) * 18;
    if (c.pose === 'hands_up') { aL = Math.sin(t * 6) * 9; aR = -Math.sin(t * 6) * 9; }
    if (c.pose === 'open') { aL = Math.sin(t * 3 + ph) * 6; aR = -Math.sin(t * 3 + ph) * 6; }
    if (talking && (c.pose === 'down' || c.pose === 'hold')) aR += Math.sin(t * 5) * 7;
    const al = q(c.pid + '_al'); if (al) al.setAttribute('transform', `rotate(${aL.toFixed(2)} ${sL[0]} ${sL[1]})`);
    const ar = q(c.pid + '_ar'); if (ar) ar.setAttribute('transform', `rotate(${aR.toFixed(2)} ${sR[0]} ${sR[1]})`);
    let hop = 0, wx = 0;
    if (c.pose === 'hands_up') hop = -Math.abs(Math.sin(t * 5.2 + ph)) * 26;
    if (c.expr === 'surprised' && t < 0.5) hop = -Math.sin(t / 0.5 * Math.PI) * 30;
    if (c.enter) {
      const tw = 0.9, k = Math.min(1, t / tw);
      wx = c.enter * 460 * (1 - ease(k));
      if (k < 1) hop -= Math.abs(Math.sin(t * 13)) * 22 * (1 - k * 0.6);
    }
    if (c.pose === 'down' && c.expr === 'sad') hop += 6;
    const hp = q(c.pid + '_hop'); if (hp) hp.setAttribute('transform', `translate(0,${hop.toFixed(1)})`);
    const wk = q(c.pid + '_walk'); if (wk) wk.setAttribute('transform', `translate(${wx.toFixed(1)},0)`);
  });
  document.querySelectorAll('.twinkle').forEach((g, i) => {
    const s = parseFloat(g.dataset.s) * (1 + 0.18 * Math.sin(t * 4 + i));
    g.setAttribute('transform', `translate(${g.dataset.x},${parseFloat(g.dataset.y) - 10 * Math.sin(t * 2 + i)}) rotate(${10 * Math.sin(t * 3 + i)}) scale(${s.toFixed(3)})`);
  });
  const T = t + (D.t0 || 0);
  document.querySelectorAll('.drift').forEach(g => {
    const v = +g.dataset.v, span = +g.dataset.span, base = g.dataset.base !== undefined ? +g.dataset.base : -260;
    const x = base + ((((+g.dataset.x0 - base) + v * T) % span) + span) % span;
    const bob = g.dataset.bob ? Math.sin(T * 2.2 + +g.dataset.x0) * +g.dataset.bob : 0;
    g.setAttribute('transform', `translate(${x.toFixed(1)},${bob.toFixed(1)})`);
  });
  document.querySelectorAll('.flap').forEach((g, i) => g.setAttribute('transform', `scale(1,${(0.35 + 0.65 * Math.abs(Math.sin(T * 9 + i))).toFixed(3)})`));
  document.querySelectorAll('.fly').forEach((g, i) => {
    const sp = +g.dataset.sp, r = +g.dataset.r;
    const x = +g.dataset.cx + Math.sin(T * sp + i) * r * 1.4, y = +g.dataset.cy + Math.sin(T * sp * 2.1 + i * 2) * r * 0.5 - Math.abs(Math.sin(T * 6 + i)) * 10;
    g.setAttribute('transform', `translate(${x.toFixed(1)},${y.toFixed(1)}) rotate(${(Math.cos(T * sp + i) * 18).toFixed(1)})`);
    const w = g.querySelector('.wing'); if (w) w.setAttribute('transform', `scale(${(0.25 + 0.75 * Math.abs(Math.sin(T * 14 + i))).toFixed(3)},1)`);
  });
  document.querySelectorAll('.spin').forEach(g => g.setAttribute('transform', `rotate(${(T * +g.dataset.sp).toFixed(2)})`));
  document.querySelectorAll('.pulse').forEach((g, i) => {
    const s = 1 + +g.dataset.a * Math.sin(T * +g.dataset.sp * 2 + i);
    const bb = g.getBBox(); const cx = bb.x + bb.width / 2, cy = bb.y + bb.height / 2;
    g.setAttribute('transform', `translate(${cx},${cy}) scale(${s.toFixed(4)}) translate(${-cx},${-cy})`);
  });
  document.querySelectorAll('.sway, .swing').forEach((g, i) => {
    const a = +g.dataset.a * Math.sin(T * +g.dataset.sp * 2 + i * 1.3);
    g.setAttribute('transform', `rotate(${a.toFixed(2)} ${g.dataset.px} ${g.dataset.py})`);
  });
  document.querySelectorAll('.mote').forEach(m => {
    const h = +m.dataset.h, sp = +m.dataset.sp, ph = +m.dataset.ph;
    const k = ((T * sp / h) + ph / 6.28) % 1;
    m.setAttribute('cx', (+m.dataset.x + Math.sin(T * 0.8 + ph) * 26).toFixed(1));
    m.setAttribute('cy', (+m.dataset.y + h * (1 - k) - h / 2).toFixed(1));
    m.setAttribute('opacity', (0.55 * Math.sin(k * Math.PI)).toFixed(3));
  });
  document.querySelectorAll('.steam').forEach(m => {
    const k = ((T * 0.45) + +m.dataset.ph / 3) % 1;
    m.setAttribute('cx', (+m.dataset.x + Math.sin(k * 9 + +m.dataset.ph) * 14).toFixed(1));
    m.setAttribute('cy', (+m.dataset.y - k * 220).toFixed(1));
    m.setAttribute('r', (12 + k * 26).toFixed(1));
    m.setAttribute('opacity', (0.7 * Math.sin(k * Math.PI)).toFixed(3));
  });
  document.querySelectorAll('.tw').forEach(m => m.setAttribute('opacity', (0.45 + 0.55 * Math.abs(Math.sin(T * 1.7 + +m.dataset.ph))).toFixed(3)));
  document.querySelectorAll('.scroll').forEach(g => {
    const len = +g.dataset.len, x = +g.dataset.x - ((T * +g.dataset.v) % len);
    g.setAttribute('transform', `translate(${x.toFixed(1)},0)`);
  });
  document.querySelectorAll('.cap').forEach(el => {
    const a = parseFloat(el.dataset.a), b = parseFloat(el.dataset.b);
    const on = t >= a && t <= b;
    el.style.display = on ? '' : 'none';
    if (on) { const k = Math.min(1, (t - a) / 0.15); el.style.transform = `translateY(${(1 - k) * 30}px) scale(${0.94 + 0.06 * k})`; el.style.opacity = k; }
  });
  const bn = q('banner');
  if (bn) { const k = Math.min(1, t / 0.35); bn.style.transform = `translateY(${(1 - k) * -60}px) scale(${0.9 + 0.1 * k + 0.012 * Math.sin(t * 3)})`; bn.style.opacity = k; }
  document.querySelectorAll('.card').forEach((el, i) => {
    const a = D.cards ? D.cards[i] : 0;
    if (t < a) { el.style.opacity = 0; return; }
    const k = Math.min(1, (t - a) / 0.25);
    const pop = k < 1 ? 0.6 + 0.5 * k : 1 + 0.03 * Math.sin((t - a) * 6);
    el.style.opacity = 1; el.style.transform = `scale(${pop.toFixed(3)})`;
  });
  document.querySelectorAll('.conf').forEach((el, i) => {
    const y0 = parseFloat(el.dataset.y);
    el.style.transform = `translateY(${((y0 + t * (60 + i % 5 * 25)) % 2000) - y0}px) rotate(${t * 90 + i * 17}deg)`;
  });
}
"""


def _caption_block(text, who):
    inner = caption_html(text, who)
    return inner.replace('<div style="position:absolute;left:0;top:0;width:1080px;height:1920px">', "", 1).rsplit("</div>", 1)[0]


def scene_page(sc, caps, story, dur, chars, extra=None):
    caps_html = "".join(f'<div class="cap" data-a="{a:.3f}" data-b="{b_:.3f}" style="display:none;position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:50% 85%">{_caption_block(text, who)}</div>'
                        for k, a, b_, who, text in caps)
    banner = ""
    if story:
        banner = f'<div id="banner" style="position:absolute;left:0;top:0;width:1080px;height:600px;transform-origin:50% 20%">{banner_html(story["title"], story.get("manner", "Good manners"))}</div>'
    data = json.dumps(dict({"dur": dur, "chars": chars, "bg": sc.get("bg")}, **(extra or {})))
    return ("<!doctype html><html><head>" + font_css() + "</head><body style='width:1080px;height:1920px;overflow:hidden;position:relative'>"
            f"<div id='cam' style='position:absolute;inset:0;transform-origin:50% 62%'>{kit.scene_svg(sc, animate=True)}</div>"
            f"{caps_html}{banner}<div id='fade' style='position:absolute;inset:0;background:#FFF8EC;opacity:1'></div>"
            f"<script>window.ANIM={data};{ANIM_JS}</script></body></html>")


def end_page(words, times, dur):
    cols = ["#E0943A", "#236A78", "#E8604C", "#C2547A"]
    cards = "".join(f'<div class="card" style="opacity:0;margin:22px auto;width:820px;background:#fff;border:6px solid {cols[i%4]};border-radius:40px;padding:30px;'
                    f'font:700 84px Fredoka;color:{cols[i%4]};box-shadow:0 12px 0 {cols[i%4]}33">{html.escape(w)}</div>' for i, w in enumerate(words))
    rnd = random.Random(3)
    conf = "".join(f'<div class="conf" data-y="{(y := rnd.randint(-200,1900))}" style="position:absolute;left:{rnd.randint(0,1060)}px;top:{y}px;width:18px;height:18px;border-radius:4px;'
                   f'background:{rnd.choice(cols+["#FFC94A"])};opacity:.5"></div>' for _ in range(70))
    data = json.dumps({"dur": dur, "chars": [], "cards": times})
    return ("<!doctype html><html><head>" + font_css() + "</head><body style='width:1080px;height:1920px;overflow:hidden;position:relative;background:#E9F6F2'>"
            f"<div id='cam' style='position:absolute;inset:0'>{conf}"
            "<div style='position:absolute;top:300px;left:0;right:0;text-align:center'>"
            "<div style='display:inline-block;background:#1F2A4A;color:#FFC94A;font:700 44px Fredoka;letter-spacing:2px;padding:16px 40px;border-radius:999px'>SAY IT WITH ME!</div>"
            f"<div style='margin-top:60px'>{cards}</div>"
            "<div style='margin-top:80px;font:700 54px Fredoka;color:#1F2A4A'>A new kindness story every day 💛</div></div></div>"
            "<div id='fade' style='position:absolute;inset:0;background:#FFF8EC;opacity:1'></div>"
            f"<script>window.ANIM={data};{ANIM_JS}</script></body></html>")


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

    # 3) animated frames, rendered one by one in Chromium and piped into ffmpeg
    chant_times = [st - e0 for si_, st, en, who, text, wav in timeline if si_ == -1][1:1 + len(chant)]
    levels = {}  # (scene, char index) -> per-frame mouth level for lines that character speaks
    for si, sc in enumerate(story["scenes"]):
        s0, s1 = scene_spans[si]
        nfr = int(round((s1 - s0) * FPS))
        for ci, ch in enumerate(sc.get("chars", [])):
            arr = np.zeros(nfr, dtype="int8")
            for tsi, st, en, who, text, wav in timeline:
                if tsi == si and who == ch["id"]:
                    d, _ = sf.read(str(wav), dtype="float32")
                    hop = SR // FPS
                    rms = np.array([np.sqrt(np.mean(d[k:k + hop] ** 2)) if k < len(d) else 0 for k in range(0, len(d), hop)])
                    if rms.max() > 0:
                        rms /= rms.max()
                    f0 = int((st - s0) * FPS)
                    for k, r in enumerate(rms):
                        if 0 <= f0 + k < nfr:
                            arr[f0 + k] = 2 if r > 0.45 else 1 if r > 0.14 else 0
            levels[(si, ci)] = arr.tolist()
            if os.environ.get("SHORTS_DEBUG"): print("levels", si, ci, ch["id"], int((arr > 0).sum()), "of", nfr)

    from playwright.sync_api import sync_playwright
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                            "-i", str(tmp / "mix.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
                            "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(out_path)],
                           stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        for si, sc in enumerate(story["scenes"]):
            s0, s1 = scene_spans[si]
            caps = [(k, st - s0 - 0.08, en - s0 + 0.25, who, text) for k, (tsi, st, en, who, text, wav) in enumerate(timeline) if tsi == si and text]
            prev_ids = {c["id"] for c in story["scenes"][si - 1].get("chars", [])} if si > 0 else set()
            chars = [{"pid": f"c{ci}", "pose": ch.get("pose", "down"), "expr": ch.get("expr", "happy"), "rig": kit.rig(ch["id"]),
                      "lv": levels[(si, ci)],
                      "enter": 0 if ch["id"] in prev_ids else (1 if ch.get("x", 0.5) >= 0.5 else -1)}
                     for ci, ch in enumerate(sc.get("chars", []))]
            extra = {"dir": 1 if si % 2 == 0 else -1, "iris": si > 0, "t0": s0}
            page.set_content(scene_page(sc, caps, story if si == 0 else None, s1 - s0, chars, extra))
            if os.environ.get("SHORTS_DEBUG"):
                print("page", si, [(c["pid"], sum(1 for v in c["lv"] if v)) for c in chars],
                      page.evaluate("window.ANIM.chars.map(c => [c.pid, c.lv.filter(v => v > 0).length])"))
            page.evaluate("document.fonts.ready.then(() => 1)")
            for f in range(int(round((s1 - s0) * FPS))):
                page.evaluate(f"frame({f / FPS:.4f}, {f})")
                if os.environ.get("SHORTS_DEBUG") and f % 15 == 0:
                    print("dbg", si, f, page.evaluate("Array.from(document.querySelectorAll('[id$=_mo1],[id$=_mo2]')).filter(e => e.style.display !== 'none').map(e => e.id)"))
                enc.stdin.write(page.screenshot(type="jpeg", quality=88))
        page.set_content(end_page(chant or ["Be kind!"], chant_times, end_span[1] - end_span[0]))
        page.evaluate("document.fonts.ready.then(() => 1)")
        for f in range(int(round((end_span[1] - end_span[0]) * FPS))):
            page.evaluate(f"frame({f / FPS:.4f}, {f})")
            enc.stdin.write(page.screenshot(type="jpeg", quality=88))
        b.close()
    enc.stdin.close()
    if enc.wait() != 0:
        raise SystemExit("ffmpeg failed")
    run(["ffmpeg", "-y", "-ss", "1.5", "-i", str(out_path), "-frames:v", "1", str(pathlib.Path(out_path).with_suffix(".jpg"))])
    print("wrote", out_path, f"{os.path.getsize(out_path)/1e6:.1f} MB, {total:.1f}s")
    return total


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    render(sys.argv[1], sys.argv[2])
