"""Illustration kit for the Bright Mind Kids manners Shorts.

Everything is flat vector SVG in the brand palette, drawn in code so every video
looks consistent. A scene is 1080 x 1920 (vertical Short).

    from kit import scene_svg
    svg = scene_svg({"bg": "kitchen",
                     "chars": [{"id": "sami", "x": 0.35, "expr": "sad", "pose": "down"}],
                     "props": [{"id": "cookies", "x": 0.7, "y": 0.74}]})

Characters (id): sami (boy, 7), lina (girl, 5), mama, baba, teta (grandma),
omar (friend), ms_sara (teacher), jad (little brother, 3).
Expressions: happy, big_smile, sad, cry, surprised, upset, thinking, shy, proud.
Poses: down, wave, open (arms wide), point, hold (arms forward), hug (arms forward, low),
       hands_up (cheering), cover (hands over mouth).
Backgrounds: home, kitchen, bedroom (night), classroom, park, street, garden, bus.
Props: ball, book, cookies, gift, toy_car, teddy, cup, flowers, backpack, apple,
       blocks, crayons, broken_toy, trash, heart, star, plate, sandwich.
"""
import math

W, H = 1080, 1920
GROUND = 1500          # y of the characters' feet
NAVY, YELLOW, CREAM, TEAL = "#1F2A4A", "#FFC94A", "#FFF8EC", "#236A78"
CORAL, PINK, ORANGE, MINT, SKY = "#E8604C", "#C2547A", "#E0943A", "#DFF3EC", "#BFE3F5"
INK = "#2B2B3A"

# ---------------------------------------------------------------- characters

CAST = {
    # kind: child / adult / toddler. hair: style name. outfit colours.
    "sami":    dict(kind="child", skin="#C68B59", hair="short", hair_c="#2B1B12", top=YELLOW, bottom=NAVY, shoe="#E8604C"),
    "lina":    dict(kind="child", skin="#C68B59", hair="puffs", hair_c="#2B1B12", top=CORAL, bottom=CORAL, shoe=NAVY, dress=True, scale=0.92),
    "jad":     dict(kind="toddler", skin="#C68B59", hair="tuft", hair_c="#2B1B12", top="#7BC4A8", bottom=NAVY, shoe=YELLOW),
    "omar":    dict(kind="child", skin="#E2B48C", hair="curly", hair_c="#6B3E1F", top=TEAL, bottom="#3D4A6B", shoe="#FFFFFF"),
    "mama":    dict(kind="adult", skin="#C68B59", hair="scarf", hair_c="#2F8F9D", top="#F4D9A6", bottom="#F4D9A6", shoe=NAVY, dress=True),
    "baba":    dict(kind="adult", skin="#B87A4B", hair="short", hair_c="#1E140E", top="#3C6FB0", bottom="#3B3B4F", shoe="#2B2B3A", beard=True),
    "teta":    dict(kind="adult", skin="#C99470", hair="scarf", hair_c="#FFFFFF", top="#A77BC8", bottom="#A77BC8", shoe="#6B5B7B", dress=True, glasses=True, scale=0.93),
    "ms_sara": dict(kind="adult", skin="#8D5A3B", hair="bun", hair_c="#1E140E", top="#6A5ACD", bottom="#2B2B3A", shoe="#2B2B3A", glasses=True, dress=True),
}

PROPORTIONS = {
    #          head_r, head_y, torso_top, torso_bot, torso_w, leg_len, arm_len
    "child":   (80, -352, -268, -118, 150, 118, 120),
    "toddler": (74, -282, -206, -92, 128, 90, 92),
    "adult":   (78, -520, -432, -196, 168, 196, 170),
}


def _eyes(expr, ex=30, ey=-6):
    """Eyes and brows around the face centre (0,0)."""
    out = []
    if expr in ("shy", "big_smile", "proud"):
        for s in (-1, 1):  # closed happy arcs
            out.append(f'<path d="M{s*ex-12},{ey} q12,-13 24,0" stroke="{INK}" stroke-width="6" fill="none" stroke-linecap="round"/>')
    elif expr == "cry":
        for s in (-1, 1):
            out.append(f'<path d="M{s*ex-12},{ey-2} q12,10 24,0" stroke="{INK}" stroke-width="6" fill="none" stroke-linecap="round"/>')
            out.append(f'<path d="M{s*ex+(-4 if s<0 else 4)},{ey+10} q-7,18 0,26 q7,-8 0,-26z" fill="#7CC7F0"/>')
    else:
        r = 11 if expr == "surprised" else 9
        dy = -6 if expr == "thinking" else 0
        for s in (-1, 1):
            out.append(f'<ellipse cx="{s*ex}" cy="{ey}" rx="{r}" ry="{r+3}" fill="{INK}"/>')
            out.append(f'<circle cx="{s*ex+3}" cy="{ey-4+dy}" r="3.4" fill="#fff"/>')
    # brows
    bro = {"sad": (8, -8), "cry": (8, -8), "upset": (-9, 9), "surprised": (0, 0), "thinking": (0, 0)}
    if expr in bro:
        a, b = bro[expr]
        lift = -12 if expr == "surprised" else (-6 if expr == "thinking" else 0)
        for s in (-1, 1):
            x1, x2 = s*ex - 14, s*ex + 14
            y1 = ey - 26 + lift + (a if s < 0 else b)
            y2 = ey - 26 + lift + (b if s < 0 else a)
            out.append(f'<path d="M{x1},{y1} L{x2},{y2}" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>')
    return "".join(out)


def _mouth(expr, my=30):
    if expr in ("happy", "shy"):
        return f'<path d="M-16,{my-4} q16,16 32,0" stroke="{INK}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    if expr in ("big_smile", "proud"):
        return f'<path d="M-22,{my-8} q22,34 44,0 z" fill="#8E2F2F"/><path d="M-14,{my+8} q14,8 28,0" stroke="#F28B82" stroke-width="7" stroke-linecap="round" fill="none"/>'
    if expr in ("sad", "cry"):
        return f'<path d="M-16,{my+8} q16,-14 32,0" stroke="{INK}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    if expr == "surprised":
        return f'<ellipse cx="0" cy="{my+2}" rx="11" ry="14" fill="#8E2F2F"/>'
    if expr == "upset":
        return f'<path d="M-15,{my+4} l30,-2" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
    if expr == "thinking":
        return f'<path d="M-6,{my+2} q12,-6 22,2" stroke="{INK}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    return f'<path d="M-12,{my} q12,8 24,0" stroke="{INK}" stroke-width="6" fill="none" stroke-linecap="round"/>'


def _hair_back(c, r):
    if c["hair"] == "scarf":
        # headscarf: large rounded shape behind and around the face, falling to the shoulders
        return (f'<path d="M{-r-22},{10} C{-r-30},{-r-40} {r+30},{-r-40} {r+22},{10} L{r+40},{r+70} '
                f'Q0,{r+110} {-r-40},{r+70} Z" fill="{c["hair_c"]}"/>')
    if c["hair"] == "puffs":
        return (f'<circle cx="{-r-6}" cy="{-r+22}" r="34" fill="{c["hair_c"]}"/>'
                f'<circle cx="{r+6}" cy="{-r+22}" r="34" fill="{c["hair_c"]}"/>')
    if c["hair"] == "bun":
        return f'<circle cx="0" cy="{-r-16}" r="34" fill="{c["hair_c"]}"/>'
    return ""


def _hair_front(c, r):
    h = c["hair"]
    col = c["hair_c"]
    if h == "short":
        return f'<path d="M{-r+2},-8 C{-r-4},{-r-22} {r+4},{-r-22} {r-2},-8 C{r-20},{-r+18} {-r+30},{-r+6} {-r+2},-8Z" fill="{col}"/>'
    if h == "curly":
        bumps = "".join(f'<circle cx="{x}" cy="{y}" r="24" fill="{col}"/>' for x, y in
                        [(-r+14, -r+40), (-r+40, -r+10), (-8, -r), (28, -r+4), (r-22, -r+24), (r-6, -r+52)])
        return bumps
    if h == "puffs":
        return f'<path d="M{-r+4},-10 C{-r},{-r-14} {r},{-r-14} {r-4},-10 C{r-24},{-r+24} {-r+24},{-r+24} {-r+4},-10Z" fill="{col}"/>'
    if h == "bun":
        return f'<path d="M{-r+2},-2 C{-r-6},{-r-18} {r+6},{-r-18} {r-2},-2 C{r-14},{-r+28} {-r+14},{-r+28} {-r+2},-2Z" fill="{col}"/>'
    if h == "tuft":
        return f'<path d="M-30,{-r+12} q10,-40 30,-18 q8,-30 30,-6 q-28,6 -60,24z" fill="{col}"/>'
    if h == "scarf":
        # front edge of the scarf framing the face
        return (f'<path d="M{-r-10},{14} C{-r-14},{-r-26} {r+14},{-r-26} {r+10},{14} '
                f'C{r-6},{-r+6} {-r+6},{-r+6} {-r-10},{14}Z" fill="{col}"/>'
                f'<path d="M{-r+6},{-r+30} C{-r+30},{-r+6} {r-30},{-r+6} {r-6},{-r+30}" stroke="#00000018" stroke-width="5" fill="none"/>')
    return ""


def _arm(x0, y0, angle, length, sleeve, skin, w=34, bend=None):
    """An arm from the shoulder (x0,y0) at angle (deg, 0 = straight down, positive = outwards right)."""
    a = math.radians(angle)
    x1, y1 = x0 + math.sin(a) * length, y0 + math.cos(a) * length
    xm, ym = x0 + math.sin(a) * length * 0.45, y0 + math.cos(a) * length * 0.45
    return (f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{skin}" stroke-width="{w}" stroke-linecap="round"/>'
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{xm:.1f}" y2="{ym:.1f}" stroke="{sleeve}" stroke-width="{w+8}" stroke-linecap="round"/>'
            f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="{w*0.62:.1f}" fill="{skin}"/>')


POSES = {  # (left arm angle, right arm angle), measured from straight down; left uses negative = outwards
    "down": (-12, 12), "wave": (-12, 158), "open": (-118, 118), "point": (-12, 95),
    "hold": (-38, 38), "hug": (-62, 62), "hands_up": (-160, 160), "cover": (-150, 150),
}


CLOSED_EYES = ("shy", "big_smile", "proud", "cry")


def _mouth_open(level=2):
    ry = 16 if level >= 2 else 9
    return (f'<ellipse cx="0" cy="34" rx="{15 if level >= 2 else 13}" ry="{ry}" fill="#8E2F2F"/>'
            f'<ellipse cx="0" cy="{34+ry*0.45:.0f}" rx="9" ry="{ry*0.4:.0f}" fill="#F28B82"/>')


def character_svg(cid, expr="happy", pose="down", pid=None):
    """One character, feet at (0,0). With pid, the parts get ids so render.py can animate them:
    {pid}_up (everything above the legs), {pid}_al / {pid}_ar (arms, pivot at the shoulders),
    {pid}_head (pivot at the neck), {pid}_eyes, {pid}_mc (mouth closed), {pid}_mo1 / {pid}_mo2 (mouth open)."""
    c = CAST[cid]
    hr, hy, tt, tb, tw, leg, arm = PROPORTIONS[c["kind"]]
    skin = c["skin"]
    i = (lambda k: f' id="{pid}_{k}"') if pid else (lambda k: "")
    legs, up = [], []
    for s_ in (-1, 1):
        lx = s_ * tw * 0.22
        legs.append(f'<rect x="{lx-17}" y="{-leg-6}" width="34" height="{leg}" rx="16" fill="{skin if c.get("dress") else c["bottom"]}"/>')
        legs.append(f'<ellipse cx="{lx + s_*8}" cy="-8" rx="30" ry="16" fill="{c["shoe"]}"/>')
    if c.get("dress"):
        bot = tb + (40 if c["kind"] == "adult" else 22)
        up.append(f'<path d="M{-tw/2+8},{tt+10} Q0,{tt-18} {tw/2-8},{tt+10} L{tw/2+34},{bot} Q0,{bot+18} {-tw/2-34},{bot} Z" fill="{c["top"]}"/>')
    else:
        legs.append(f'<rect x="{-tw/2+18}" y="{tb-20}" width="{tw-36}" height="44" rx="14" fill="{c["bottom"]}"/>')
        up.append(f'<rect x="{-tw/2}" y="{tt}" width="{tw}" height="{tb-tt}" rx="{tw*0.32}" fill="{c["top"]}"/>')
    la, ra = POSES.get(pose, POSES["down"])
    sy = tt + 30
    al = arm
    if pose == "cover":
        for s_, k in ((-1, "al"), (1, "ar")):
            ex_, ey_ = s_ * (tw / 2 + 6), sy + al * 0.5
            hx_, hy_ = s_ * 20, hy + 40
            up.append(f'<g{i(k)}><path d="M{s_*(tw/2-12)},{sy} L{ex_},{ey_} L{hx_},{hy_}" stroke="{skin}" stroke-width="34" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
                      f'<line x1="{s_*(tw/2-12)}" y1="{sy}" x2="{s_*(tw/2-12)+(ex_-s_*(tw/2-12))*0.5}" y2="{sy+(ey_-sy)*0.5}" stroke="{c["top"]}" stroke-width="42" stroke-linecap="round"/></g>')
    else:
        up.append(f'<g{i("al")}>{_arm(-tw/2 + 12, sy, la, al, c["top"], skin)}</g>')
        up.append(f'<g{i("ar")}>{_arm(tw/2 - 12, sy, ra, al, c["top"], skin)}</g>')
    up.append(f'<rect x="-16" y="{tt-26}" width="32" height="34" rx="10" fill="{skin}"/>')
    blush = 0.75 if expr in ("shy", "big_smile", "proud") else 0.45
    head = [_hair_back(c, hr),
            f'<circle cx="{-hr+2}" cy="8" r="16" fill="{skin}"/><circle cx="{hr-2}" cy="8" r="16" fill="{skin}"/>',
            f'<circle cx="0" cy="0" r="{hr}" fill="{skin}"/>',
            _hair_front(c, hr),
            f'<ellipse cx="-46" cy="22" rx="14" ry="9" fill="#F28B82" opacity="{blush}"/>',
            f'<ellipse cx="46" cy="22" rx="14" ry="9" fill="#F28B82" opacity="{blush}"/>',
            f'<g{i("eyes")}>{_eyes(expr)}</g>']
    if c.get("glasses"):
        head.append(f'<g stroke="{INK}" stroke-width="4" fill="none"><circle cx="-30" cy="-6" r="20"/><circle cx="30" cy="-6" r="20"/><path d="M-10,-8 q10,-6 20,0"/></g>')
    if c.get("beard"):
        head.append(f'<path d="M{-hr+10},22 C{-hr+16},{hr+8} {hr-16},{hr+8} {hr-10},22 C{hr-26},{62} {-hr+26},{62} {-hr+10},22Z" fill="{c["hair_c"]}"/>')
    head.append(f'<g{i("mc")}>{_mouth(expr)}</g>')
    if pid:
        head.append(f'<g{i("mo1")} style="display:none">{_mouth_open(1)}</g><g{i("mo2")} style="display:none">{_mouth_open(2)}</g>')
    up.append(f'<g{i("head")}><g transform="translate(0,{hy})">{"".join(head)}</g></g>')
    if pose == "cover":
        up.append(f'<circle cx="-14" cy="{hy+34}" r="22" fill="{skin}"/><circle cx="14" cy="{hy+34}" r="22" fill="{skin}"/>')
    return "".join(legs) + f'<g{i("up")}>{"".join(up)}</g>'


def rig(cid, pose="down"):
    """Pivot points for animation, in the character's own coordinates."""
    c = CAST[cid]
    hr, hy, tt, tb, tw, leg, arm = PROPORTIONS[c["kind"]]
    return {"shoulderL": [-tw/2 + 12, tt + 30], "shoulderR": [tw/2 - 12, tt + 30], "neck": [0, tt], "eyeY": -6}


def place_character(ch, pid=None):
    """ch: {id, x (0-1), expr, pose, flip, scale, y (optional ground override 0-1)}"""
    c = CAST[ch["id"]]
    x = ch.get("x", 0.5) * W
    y = ch.get("y", GROUND / H) * H
    s = ch.get("scale", 1.0) * c.get("scale", 1.0) * 1.38
    fx = -1 if ch.get("flip") else 1
    shadow = f'<ellipse cx="{x:.0f}" cy="{y+4:.0f}" rx="{100*s:.0f}" ry="{16*s:.0f}" fill="#00000022"/>'
    hop = f' id="{pid}_hop"' if pid else ""
    return (shadow + f'<g{hop}><g transform="translate({x:.0f},{y:.0f}) scale({fx*s:.3f},{s:.3f})">'
            f'{character_svg(ch["id"], ch.get("expr", "happy"), ch.get("pose", "down"), pid)}</g></g>')


# ---------------------------------------------------------------- backgrounds

def _window(x, y, w, h, night=False):
    sky = "#24305E" if night else SKY
    extra = ""
    if night:
        extra = (f'<circle cx="{x+w*0.7}" cy="{y+h*0.3}" r="{w*0.13}" fill="#FFF1B8"/>'
                 f'<circle cx="{x+w*0.76}" cy="{y+h*0.26}" r="{w*0.12}" fill="{sky}"/>'
                 + "".join(f'<circle cx="{x+w*a}" cy="{y+h*b}" r="5" fill="#FFF1B8"/>' for a, b in [(.2,.2),(.35,.55),(.55,.35),(.25,.8),(.8,.75)]))
    else:
        extra = (f'<ellipse cx="{x+w*0.3}" cy="{y+h*0.35}" rx="{w*0.18}" ry="{h*0.07}" fill="#fff"/>'
                 f'<ellipse cx="{x+w*0.7}" cy="{y+h*0.6}" rx="{w*0.15}" ry="{h*0.06}" fill="#fff"/>')
    return (f'<rect x="{x-14}" y="{y-14}" width="{w+28}" height="{h+28}" rx="22" fill="#FFFFFF"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{sky}"/>{extra}'
            f'<rect x="{x+w/2-6}" y="{y}" width="12" height="{h}" fill="#FFFFFF"/>'
            f'<rect x="{x}" y="{y+h/2-6}" width="{w}" height="12" fill="#FFFFFF"/>')


def _floor(col, line="#00000010"):
    lines = "".join(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}" stroke="{line}" stroke-width="4"/>' for y in range(1440, H, 90))
    return f'<rect x="0" y="1380" width="{W}" height="{H-1380}" fill="{col}"/>{lines}'


def _confetti(seed=1, n=26, cols=(YELLOW, TEAL, CORAL, PINK, ORANGE)):
    import random
    r = random.Random(seed)
    return "".join(f'<rect x="{r.randint(0,W)}" y="{r.randint(0,1300)}" width="14" height="14" rx="3" fill="{r.choice(cols)}" '
                   f'opacity="0.35" transform="rotate({r.randint(0,90)} {0} {0})"/>' for _ in range(0))


def bg_home():
    return (f'<rect width="{W}" height="{H}" fill="{CREAM}"/>'
            f'<rect x="0" y="1250" width="{W}" height="140" fill="#F3E6CC"/>'
            + _window(120, 380, 320, 380) +
            f'<rect x="620" y="420" width="300" height="220" rx="18" fill="{TEAL}"/><rect x="640" y="440" width="260" height="180" rx="10" fill="#F6E7D8"/>'
            f'<path d="M660,600 l60,-80 l50,60 l40,-40 l90,60z" fill="#7BC4A8"/><circle cx="840" cy="490" r="26" fill="{YELLOW}"/>'
            # sofa
            f'<rect x="540" y="1000" width="480" height="230" rx="60" fill="{TEAL}"/><rect x="560" y="900" width="440" height="170" rx="50" fill="#2F8F9D"/>'
            f'<rect x="520" y="1040" width="70" height="200" rx="34" fill="#1E5A66"/><rect x="970" y="1040" width="70" height="200" rx="34" fill="#1E5A66"/>'
            f'<rect x="620" y="940" width="140" height="110" rx="30" fill="{YELLOW}"/>'
            # lamp
            f'<rect x="60" y="1000" width="14" height="380" fill="{NAVY}"/><path d="M-10,1000 l70,-140 h14 l70,140z" fill="{CORAL}"/>'
            + _floor("#E9C9A0") +
            f'<ellipse cx="{W/2}" cy="1600" rx="420" ry="110" fill="#F3B3A6" opacity="0.7"/>')


def bg_kitchen():
    return (f'<rect width="{W}" height="{H}" fill="#E6F4EF"/>'
            + "".join(f'<rect x="{x}" y="250" width="200" height="260" rx="16" fill="#FFFFFF" stroke="#CDE7DE" stroke-width="6"/><circle cx="{x+170}" cy="380" r="9" fill="{NAVY}"/>' for x in (40, 260)) +
            _window(560, 300, 420, 340) +
            f'<rect x="0" y="900" width="{W}" height="40" fill="#CDE7DE"/>'
            f'<rect x="0" y="940" width="{W}" height="440" fill="#FFFFFF"/>'
            + "".join(f'<rect x="{x}" y="980" width="230" height="360" rx="16" fill="#F5FBF9" stroke="#CDE7DE" stroke-width="6"/><rect x="{x+90}" y="1010" width="50" height="10" rx="5" fill="{NAVY}"/>' for x in (30, 290, 550, 810)) +
            f'<rect x="300" y="820" width="120" height="80" rx="16" fill="{CORAL}"/><rect x="290" y="806" width="140" height="20" rx="8" fill="#C94B39"/>'
            f'<circle cx="760" cy="850" r="46" fill="{YELLOW}"/><circle cx="820" cy="860" r="36" fill="{ORANGE}"/>'
            + _floor("#F6E7D8", "#E8D5BF"))


def bg_bedroom():
    return (f'<rect width="{W}" height="{H}" fill="#2B3A67"/>'
            + _window(600, 340, 360, 420, night=True) +
            f'<rect x="0" y="1250" width="{W}" height="140" fill="#24305E"/>'
            # bed
            f'<rect x="40" y="980" width="520" height="300" rx="40" fill="#F6E7D8"/><rect x="40" y="900" width="60" height="420" rx="24" fill="#8A5A3B"/>'
            f'<rect x="120" y="1050" width="460" height="230" rx="40" fill="{YELLOW}"/><rect x="110" y="960" width="160" height="90" rx="36" fill="#FFFFFF"/>'
            f'<circle cx="840" cy="1180" r="120" fill="#FFF1B8" opacity="0.18"/><rect x="820" y="1120" width="40" height="160" fill="#8A5A3B"/><path d="M780,1120 l40,-80 h40 l40,80z" fill="{CORAL}"/>'
            + _floor("#3B4C80", "#33437A"))


def bg_classroom():
    letters = "ABCDEF"
    flags = "".join(f'<path d="M{80+i*160},300 l70,0 l-35,60z" fill="{c}"/><text x="{115+i*160}" y="335" font-family="Fredoka" font-weight="700" font-size="30" fill="#fff" text-anchor="middle">{letters[i]}</text>'
                    for i, c in enumerate([CORAL, YELLOW, TEAL, PINK, ORANGE, "#6A5ACD"]))
    return (f'<rect width="{W}" height="{H}" fill="#FFF3DC"/>'
            f'<path d="M40,290 Q540,330 1040,290" stroke="{NAVY}" stroke-width="4" fill="none"/>{flags}'
            f'<rect x="120" y="450" width="840" height="430" rx="24" fill="#8A5A3B"/><rect x="146" y="476" width="788" height="378" rx="14" fill="#2F6B4F"/>'
            f'<text x="540" y="640" font-family="Fredoka" font-weight="700" font-size="64" fill="#FFFFFFDD" text-anchor="middle">Be kind!</text>'
            f'<path d="M420,720 q120,40 240,0" stroke="#FFFFFFAA" stroke-width="8" fill="none" stroke-linecap="round"/>'
            f'<rect x="0" y="1250" width="{W}" height="140" fill="#F5E2BE"/>'
            f'<rect x="760" y="1080" width="280" height="30" rx="10" fill="{ORANGE}"/><rect x="780" y="1110" width="20" height="200" fill="#8A5A3B"/><rect x="1000" y="1110" width="20" height="200" fill="#8A5A3B"/>'
            + _floor("#E9C9A0"))


def bg_park():
    trees = (f'<rect x="120" y="760" width="60" height="420" rx="20" fill="#8A5A3B"/><circle cx="150" cy="720" r="170" fill="#3C8D5A"/><circle cx="60" cy="820" r="110" fill="#4FA36B"/><circle cx="250" cy="820" r="110" fill="#4FA36B"/>')
    slide = (f'<rect x="760" y="820" width="20" height="420" fill="{NAVY}"/><rect x="900" y="820" width="20" height="420" fill="{NAVY}"/>'
             + "".join(f'<rect x="760" y="{y}" width="160" height="12" fill="{NAVY}"/>' for y in (900, 980, 1060, 1140)) +
             f'<path d="M760,830 L560,1220 l50,10 L790,860z" fill="{CORAL}"/>')
    return (f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9ED8F5"/><stop offset="1" stop-color="#E6F6FD"/></linearGradient></defs>'
            f'<rect width="{W}" height="{H}" fill="url(#sky)"/><circle cx="880" cy="300" r="90" fill="{YELLOW}"/>'
            f'<ellipse cx="300" cy="330" rx="130" ry="44" fill="#fff"/><ellipse cx="380" cy="300" rx="90" ry="50" fill="#fff"/>'
            f'<path d="M0,1160 Q300,1060 600,1150 T1080,1120 V{H} H0Z" fill="#9BD07A"/>{trees}{slide}'
            f'<rect x="0" y="1300" width="{W}" height="{H-1300}" fill="#7EC06A"/>'
            + "".join(f'<path d="M{x},1300 l10,-24 l10,24" fill="#6AAE58"/>' for x in range(20, W, 70)))


def bg_garden():
    flowers = "".join(f'<circle cx="{x}" cy="{y}" r="16" fill="{c}"/><circle cx="{x}" cy="{y}" r="6" fill="{YELLOW}"/>'
                      for x, y, c in [(80, 1250, CORAL), (180, 1290, PINK), (900, 1260, "#6A5ACD"), (1000, 1300, CORAL), (820, 1320, PINK)])
    return (f'<rect width="{W}" height="{H}" fill="#E6F6FD"/><circle cx="200" cy="320" r="80" fill="{YELLOW}"/>'
            f'<rect x="0" y="900" width="{W}" height="300" fill="#F6E7D8"/>'
            + "".join(f'<rect x="{x}" y="880" width="40" height="340" rx="16" fill="#FFFFFF"/>' for x in range(20, W, 90)) +
            f'<rect x="0" y="960" width="{W}" height="24" fill="#FFFFFF"/><rect x="0" y="1080" width="{W}" height="24" fill="#FFFFFF"/>'
            f'<rect x="0" y="1220" width="{W}" height="{H-1220}" fill="#8CCB6E"/>{flowers}'
            f'<rect x="0" y="1380" width="{W}" height="{H-1380}" fill="#7EC06A"/>')


def bg_street():
    return (f'<rect width="{W}" height="{H}" fill="#E6F6FD"/>'
            f'<rect x="60" y="360" width="960" height="900" rx="20" fill="#F6E7D8"/>'
            f'<rect x="60" y="360" width="960" height="120" rx="20" fill="{NAVY}"/><text x="540" y="445" font-family="Fredoka" font-weight="700" font-size="64" fill="{YELLOW}" text-anchor="middle">SHOP</text>'
            + "".join(f'<path d="M{60+i*120},480 h120 v70 q-60,40 -120,0z" fill="{CORAL if i%2==0 else "#FFFFFF"}"/>' for i in range(8)) +
            f'<rect x="120" y="620" width="380" height="380" rx="16" fill="{SKY}"/><rect x="600" y="620" width="300" height="640" rx="16" fill="#8A5A3B"/><circle cx="870" cy="950" r="12" fill="{YELLOW}"/>'
            f'<rect x="100" y="1080" width="440" height="80" rx="16" fill="#8A5A3B"/>'
            + "".join(f'<circle cx="{150+i*60}" cy="1070" r="28" fill="{c}"/>' for i, c in enumerate([CORAL, ORANGE, YELLOW, "#7BC4A8", CORAL, ORANGE, YELLOW])) +
            f'<rect x="0" y="1260" width="{W}" height="{H-1260}" fill="#D9D3CB"/>'
            + "".join(f'<line x1="{x}" y1="1260" x2="{x-60}" y2="{H}" stroke="#C9C2B9" stroke-width="5"/>' for x in range(120, W+200, 200)))


def bg_bus():
    return (f'<rect width="{W}" height="{H}" fill="#FFF3DC"/>'
            + "".join(_window(x, 360, 280, 300) for x in (70, 400, 730)) +
            f'<rect x="0" y="760" width="{W}" height="40" fill="{YELLOW}"/>'
            + "".join(f'<rect x="{x}" y="980" width="260" height="300" rx="40" fill="{TEAL}"/><rect x="{x}" y="880" width="260" height="160" rx="40" fill="#2F8F9D"/>' for x in (-40, 820)) +
            f'<rect x="530" y="300" width="20" height="900" fill="#B0B6C3"/><circle cx="540" cy="300" r="22" fill="#B0B6C3"/>'
            + _floor("#C9CED8", "#B8BEC9"))


BACKGROUNDS = {"home": bg_home, "kitchen": bg_kitchen, "bedroom": bg_bedroom, "classroom": bg_classroom,
               "park": bg_park, "garden": bg_garden, "street": bg_street, "bus": bg_bus}

# ---------------------------------------------------------------- props (drawn centred at 0,0, ~180 px wide)

PROPS = {
    "ball": f'<circle r="70" fill="{CORAL}"/><path d="M-70,0 a70,70 0 0 0 140,0" fill="{YELLOW}"/><path d="M-70,0 h140" stroke="#fff" stroke-width="10"/>',
    "book": f'<rect x="-80" y="-56" width="160" height="112" rx="10" fill="{TEAL}"/><rect x="-6" y="-56" width="12" height="112" fill="#1E5A66"/><rect x="-60" y="-34" width="44" height="10" rx="5" fill="#fff"/>',
    "cookies": f'<ellipse rx="110" ry="28" fill="#FFFFFF" stroke="#CDE7DE" stroke-width="6"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="30" fill="#C98B4B"/><circle cx="{x-8}" cy="{y-6}" r="5" fill="#5A3417"/><circle cx="{x+9}" cy="{y+4}" r="5" fill="#5A3417"/>' for x, y in [(-46, -18), (0, -30), (46, -18)]),
    "plate": f'<ellipse rx="110" ry="28" fill="#FFFFFF" stroke="#CDE7DE" stroke-width="6"/><ellipse rx="70" ry="16" fill="#F5FBF9"/>',
    "sandwich": f'<path d="M-80,20 L0,-60 L80,20Z" fill="#F4D9A6"/><path d="M-70,14 L0,-50 L70,14" stroke="#7BC4A8" stroke-width="10" fill="none"/>',
    "gift": f'<rect x="-70" y="-50" width="140" height="110" rx="10" fill="{TEAL}"/><rect x="-80" y="-74" width="160" height="34" rx="8" fill="#2F8F9D"/><rect x="-10" y="-74" width="20" height="134" fill="{YELLOW}"/><path d="M0,-74 c-40,-50 -70,-10 0,0 c70,-10 40,-50 0,0" stroke="{YELLOW}" stroke-width="12" fill="none"/>',
    "toy_car": f'<rect x="-90" y="-30" width="180" height="60" rx="24" fill="{CORAL}"/><path d="M-50,-30 l20,-40 h70 l25,40z" fill="{CORAL}"/><rect x="-24" y="-62" width="34" height="28" rx="6" fill="{SKY}"/><circle cx="-50" cy="34" r="22" fill="{NAVY}"/><circle cx="50" cy="34" r="22" fill="{NAVY}"/>',
    "teddy": f'<circle cx="-46" cy="-74" r="24" fill="#B07A4F"/><circle cx="46" cy="-74" r="24" fill="#B07A4F"/><circle cy="-40" r="56" fill="#B07A4F"/><ellipse cy="50" rx="66" ry="60" fill="#B07A4F"/><ellipse cy="-24" rx="24" ry="18" fill="#E8C9A6"/><circle cx="-20" cy="-50" r="7" fill="{INK}"/><circle cx="20" cy="-50" r="7" fill="{INK}"/><circle cy="-30" r="7" fill="{INK}"/>',
    "cup": f'<path d="M-40,-60 h80 l-10,110 h-60z" fill="#FFFFFF" stroke="#CDE7DE" stroke-width="6"/><path d="M-36,-30 h72 l-7,74 h-58z" fill="{ORANGE}"/><path d="M10,-60 l20,-40" stroke="{CORAL}" stroke-width="8" stroke-linecap="round"/>',
    "flowers": "".join(f'<path d="M0,60 Q{x/2},0 {x},{y}" stroke="#3C8D5A" stroke-width="8" fill="none"/><circle cx="{x}" cy="{y}" r="26" fill="{c}"/><circle cx="{x}" cy="{y}" r="10" fill="{YELLOW}"/>' for x, y, c in [(-40, -70, CORAL), (0, -96, PINK), (42, -66, "#6A5ACD")]) + f'<path d="M-30,40 h60 l-10,40 h-40z" fill="{TEAL}"/>',
    "backpack": f'<rect x="-70" y="-80" width="140" height="170" rx="40" fill="{ORANGE}"/><rect x="-46" y="10" width="92" height="60" rx="16" fill="#C97F2E"/><path d="M-30,-80 q30,-40 60,0" stroke="#C97F2E" stroke-width="14" fill="none"/>',
    "apple": f'<path d="M0,-40 C-70,-80 -90,30 -30,70 Q0,84 30,70 C90,30 70,-80 0,-40Z" fill="{CORAL}"/><path d="M0,-40 q4,-30 18,-40" stroke="#6B3E1F" stroke-width="8" fill="none"/><path d="M10,-62 q30,-20 46,0 q-24,14 -46,0z" fill="#3C8D5A"/>',
    "blocks": f'<rect x="-90" y="-10" width="70" height="70" rx="8" fill="{CORAL}"/><rect x="-14" y="-10" width="70" height="70" rx="8" fill="{TEAL}"/><rect x="-52" y="-84" width="70" height="70" rx="8" fill="{YELLOW}"/>',
    "crayons": "".join(f'<rect x="{x}" y="-60" width="22" height="110" rx="6" fill="{c}" transform="rotate({r} {x} 0)"/>' for x, c, r in [(-50, CORAL, -12), (-18, YELLOW, -4), (12, TEAL, 4), (42, PINK, 12)]),
    "broken_toy": f'<rect x="-90" y="-30" width="80" height="60" rx="20" fill="{CORAL}" transform="rotate(-14)"/><rect x="10" y="-26" width="80" height="60" rx="20" fill="{CORAL}" transform="rotate(18)"/><circle cx="-50" cy="42" r="20" fill="{NAVY}"/><path d="M-6,-40 l10,20 l-12,12 l12,16" stroke="{INK}" stroke-width="6" fill="none"/>',
    "trash": f'<path d="M-60,-60 h120 l-14,140 h-92z" fill="#7BC4A8"/><rect x="-70" y="-76" width="140" height="22" rx="8" fill="#3C8D5A"/><path d="M-20,-40 v100 M20,-40 v100" stroke="#5FAE8C" stroke-width="8"/>',
    "heart": f'<path d="M0,40 C-90,-20 -60,-90 0,-50 C60,-90 90,-20 0,40Z" fill="{CORAL}"/>',
    "star": f'<path d="M0,-70 L20,-22 L70,-20 L30,12 L44,62 L0,34 L-44,62 L-30,12 L-70,-20 L-20,-22Z" fill="{YELLOW}"/>',
}


def place_prop(p):
    x, y = p.get("x", 0.5) * W, p.get("y", 0.75) * H
    s = p.get("scale", 1.0)
    return f'<g transform="translate({x:.0f},{y:.0f}) scale({s:.2f})">{PROPS[p["id"]]}</g>'


def scene_svg(scene, animate=False):
    """scene: {bg, chars:[...], props:[...], sparkle: bool}. Returns a complete <svg> (1080x1920)."""
    bg = BACKGROUNDS[scene.get("bg", "home")]()
    props_back = "".join(place_prop(p) for p in scene.get("props", []) if p.get("behind"))
    props_front = "".join(place_prop(p) for p in scene.get("props", []) if not p.get("behind"))
    # draw characters further back (smaller y) first
    chars = sorted(enumerate(scene.get("chars", [])), key=lambda ic: ic[1].get("y", GROUND / H))
    people = "".join(place_character(c, f"c{i}" if animate else None) for i, c in chars)
    sparkle = ""
    if scene.get("sparkle"):
        sparkle = "".join(f'<g class="twinkle" data-x="{x}" data-y="{y}" data-s="{s}" transform="translate({x},{y}) scale({s})">{PROPS["star" if i % 2 else "heart"]}</g>'
                          for i, (x, y, s) in enumerate([(170, 640, .45), (910, 600, .55), (220, 980, .35), (880, 960, .4), (540, 560, .35)]))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
            f'{bg}{props_back}{people}{props_front}{sparkle}</svg>')
