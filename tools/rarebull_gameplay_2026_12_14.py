"""RareBull "gameplay" reel 2026-12-14: guess-the-points run, pixel-art screen recording, chiptune + SFX baked in.
Data (Day 19, final answers from Supabase): prompt 5/8 meme stock: 35 players, 21 correct,
GameStop 9 (tier 1), D-Wave 1 (tier 5). Prompt 6/8 Fed bank city: New York 6 (tier 1), Richmond 2 (tier 4).
Usage: python3 rarebull_gameplay_2026_12_14.py out.mp4   (PREVIEW=1.0,5.0 for PNG frames)
Renders at 270x480 and upscales 4x (nearest) to 1080x1920 @ 30 fps.
"""
import numpy as np, subprocess, sys, wave, math, os

LW, LH, S, FPS = 270, 480, 4, 30
DUR = 14.5
NF = int(DUR * FPS)
OUT = sys.argv[1] if len(sys.argv) > 1 else "rarebull.mp4"
SR = 44100

# ---------------------------------------------------------------- font 5x7
G = {
'A':[" ### ","#   #","#   #","#####","#   #","#   #","#   #"],
'B':["#### ","#   #","#   #","#### ","#   #","#   #","#### "],
'C':[" ####","#    ","#    ","#    ","#    ","#    "," ####"],
'D':["#### ","#   #","#   #","#   #","#   #","#   #","#### "],
'E':["#####","#    ","#    ","#### ","#    ","#    ","#####"],
'F':["#####","#    ","#    ","#### ","#    ","#    ","#    "],
'G':[" ####","#    ","#    ","#  ##","#   #","#   #"," ####"],
'H':["#   #","#   #","#   #","#####","#   #","#   #","#   #"],
'I':["#####","  #  ","  #  ","  #  ","  #  ","  #  ","#####"],
'J':["  ###","   # ","   # ","   # ","#  # ","#  # "," ##  "],
'K':["#   #","#  # ","# #  ","##   ","# #  ","#  # ","#   #"],
'L':["#    ","#    ","#    ","#    ","#    ","#    ","#####"],
'M':["#   #","## ##","# # #","# # #","#   #","#   #","#   #"],
'N':["#   #","##  #","# # #","#  ##","#   #","#   #","#   #"],
'O':[" ### ","#   #","#   #","#   #","#   #","#   #"," ### "],
'P':["#### ","#   #","#   #","#### ","#    ","#    ","#    "],
'Q':[" ### ","#   #","#   #","#   #","# # #","#  # "," ## #"],
'R':["#### ","#   #","#   #","#### ","# #  ","#  # ","#   #"],
'S':[" ####","#    ","#    "," ### ","    #","    #","#### "],
'T':["#####","  #  ","  #  ","  #  ","  #  ","  #  ","  #  "],
'U':["#   #","#   #","#   #","#   #","#   #","#   #"," ### "],
'V':["#   #","#   #","#   #","#   #","#   #"," # # ","  #  "],
'W':["#   #","#   #","#   #","# # #","# # #","## ##","#   #"],
'X':["#   #","#   #"," # # ","  #  "," # # ","#   #","#   #"],
'Y':["#   #","#   #"," # # ","  #  ","  #  ","  #  ","  #  "],
'Z':["#####","    #","   # ","  #  "," #   ","#    ","#####"],
'0':[" ### ","#   #","#  ##","# # #","##  #","#   #"," ### "],
'1':["  #  "," ##  ","  #  ","  #  ","  #  ","  #  "," ### "],
'2':[" ### ","#   #","    #","   # ","  #  "," #   ","#####"],
'3':["#### ","    #","    #"," ### ","    #","    #","#### "],
'4':["   # ","  ## "," # # ","#  # ","#####","   # ","   # "],
'5':["#####","#    ","#### ","    #","    #","#   #"," ### "],
'6':[" ### ","#    ","#    ","#### ","#   #","#   #"," ### "],
'7':["#####","    #","   # ","  #  "," #   "," #   "," #   "],
'8':[" ### ","#   #","#   #"," ### ","#   #","#   #"," ### "],
'9':[" ### ","#   #","#   #"," ####","    #","    #"," ### "],
' ':["     "]*7,
'+':["     ","  #  ","  #  ","#####","  #  ","  #  ","     "],
'-':["     ","     ","     "," ### ","     ","     ","     "],
'.':["     ","     ","     ","     ","     "," ##  "," ##  "],
'*':["     ","     "," ##  "," ##  ","     ","     ","     "],
':':["     "," ##  "," ##  ","     "," ##  "," ##  ","     "],
'!':["  #  ","  #  ","  #  ","  #  ","  #  ","     ","  #  "],
'?':[" ### ","#   #","    #","   # ","  #  ","     ","  #  "],
'/':["    #","    #","   # ","  #  "," #   ","#    ","#    "],
'=':["     ","     ","#####","     ","#####","     ","     "],
'<':["    #","   ##"," ####","#####"," ####","   ##","    #"],
'^':["     ","  #  "," ### ","#####","     ","     ","     "],
'v':["     ","     ","#####"," ### ","  #  ","     ","     "],
'>':["#    "," #   ","  #  ","   # ","  #  "," #   ","#    "],
"'":["  #  ","  #  "," #   ","     ","     ","     ","     "],
'$':["  #  "," ####","# #  "," ### ","  # #","#### ","  #  "],
}
GM = {k: np.array([[c == '#' for c in row] for row in v], bool) for k, v in G.items()}

def text_w(s, sc):
    return len(s) * 6 * sc - sc

def put(img, x, y, w, h, col):
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(LW, int(x + w)), min(LH, int(y + h))
    if x1 > x0 and y1 > y0:
        img[y0:y1, x0:x1] = col

def blend(img, x, y, w, h, col, a):
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(LW, int(x + w)), min(LH, int(y + h))
    if x1 > x0 and y1 > y0:
        img[y0:y1, x0:x1] = (img[y0:y1, x0:x1] * (1 - a) + np.array(col) * a).astype(np.uint8)

def draw_glyphs(img, s, x, y, sc, col):
    for i, ch in enumerate(s):
        m = GM.get(ch, GM[' '])
        gx = x + i * 6 * sc
        ys, xs = np.nonzero(m)
        for yy, xx in zip(ys, xs):
            put(img, gx + xx * sc, y + yy * sc, sc, sc, col)

def text(img, s, x, y, sc, col, align='l', outline=None, shadow=None):
    w = text_w(s, sc)
    if align == 'c': x = x - w // 2
    elif align == 'r': x = x - w
    x, y = int(x), int(y)
    if outline is not None:
        for dx, dy in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,1),(-1,1),(1,-1)):
            draw_glyphs(img, s, x + dx, y + dy, sc, outline)
    if shadow is not None:
        draw_glyphs(img, s, x + max(1, sc // 2), y + max(1, sc // 2), sc, shadow)
    draw_glyphs(img, s, x, y, sc, col)
    return w

# ---------------------------------------------------------------- bull sprite
BULL = [
"H............H",
"HH..........HH",
".HHKKKKKKKKHH.",
"...KBBBBBBK...",
"..KBBBBBBBBK..",
"..KBWKBBWKBK..",
"..KBBBBBBBBK..",
"..KBNNNNNNBK..",
"..KNNKNNKNNK..",
"...KNNNNNNK...",
"....KKKKKK....",
"..SSLWRRWLSS..",
".SSSLWRRWLSSS.",
".SSSSLRRLSSSS.",
".SSSSSWWSSSSS.",
"..SSSSSSSSSS..",
"..KK......KK..",
]
SHADES_ROW = "..KKKKKKKKKK.."  # replaces eye row when wearing shades
PAL = {'K':(22,14,10),'B':(150,88,46),'H':(242,232,200),'W':(255,255,255),
       'N':(226,172,140),'S':(30,36,62),'L':(64,76,112),'R':(210,32,44)}
for r in BULL: assert len(r) == 14, r

def draw_bull(img, cx, feet_y, sc, shades=False, squash=0):
    rows = list(BULL)
    if shades: rows[5] = SHADES_ROW
    h = len(rows)
    x0 = int(cx - 7 * sc)
    y0 = int(feet_y - h * sc + squash)
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c == '.': continue
            put(img, x0 + i * sc, y0 + j * sc, sc, sc, PAL[c])
    if shades:  # glint
        put(img, x0 + 4 * sc, y0 + 5 * sc, sc, sc, (120,220,255))

# ---------------------------------------------------------------- timeline
TIERS = {1:("PRICED IN",10,(120,124,132)), 2:("STONKS",30,(40,170,90)),
         3:("DIAMOND HANDS",60,(60,190,230)), 4:("TENDIES",85,(240,160,30)),
         5:("BLACK SWAN",100,(150,70,230))}
TYPE = 0.085
SEGS = [
 dict(prompt="NAME A MEME STOCK", num=5, start=0.0, ts=0.2, word="GAMESTOP", enter=0.95, reveal=1.0, tier=1, end=2.4),
 dict(prompt="NAME A MEME STOCK", num=5, start=3.0, ts=3.15, word="D-WAVE", enter=3.75, reveal=4.5, tier=5, end=6.4),
 dict(prompt="NAME A FED BANK CITY", num=6, start=6.4, ts=6.75, word="RICHMOND", enter=7.5, reveal=8.1, tier=4, end=10.0),
]
REW0, REW1 = 2.4, 3.0
END0 = 10.0
BASE = 245
CAPTIONS = [(0.0, 1.0, ["EVERYONE SAYS", "GAMESTOP"]),
            (1.0, 2.4, ["THAT'S ONLY", "10 POINTS"]),
            (3.0, 3.75, ["TRY A RARER", "MEME STOCK"]),
            (3.75, 4.5, ["GUESS THE", "POINTS..."]),
            (4.5, 6.4, ["ONLY 1 PLAYER", "SAID D-WAVE"]),
            (6.4, 7.5, ["6 PLAYERS SAID", "NEW YORK"]),
            (7.5, 8.1, ["AND RICHMOND?", "GUESS..."]),
            (8.1, 10.0, ["RICHMOND =", "TENDIES +85"])]

# score events: (time, delta, tier)
EV = []
for sg in SEGS:
    EV.append((sg['reveal'] + 0.05, TIERS[sg['tier']][1], sg['tier']))

def ease(u):
    u = min(1, max(0, u)); return 1 - (1 - u) ** 3

def score_at(t):
    s = BASE
    for (te, d, tier) in EV:
        if t >= te:
            if te < REW0 and t >= REW0:   # undone by rewind
                s += d * (1 - ease((t - REW0) / (REW1 - REW0 - 0.1)))
            else:
                s += d * ease((t - te) / 0.45)
    return s

def alt_of(score): return 30 + score * 0.8
GROUND = 400

def hop_at(t):
    h = 0; sq = 0
    for (te, d, tier) in EV:
        u = (t - te) / 0.55
        if 0 <= u <= 1:
            h += math.sin(math.pi * u) * (6 + tier * 5)
        if -0.08 <= t - te < 0:
            sq = 2
    return h, sq

# ---------------------------------------------------------------- world
rng = np.random.default_rng(7)
BUILD = []
x = -4
while x < LW + 4:
    w = int(rng.integers(18, 38)); h = int(rng.integers(60, 230))
    BUILD.append((x, w, h, int(rng.integers(0, 1000))))
    x += w + int(rng.integers(0, 4))
STARS = [(int(rng.integers(0, LW)), int(rng.integers(220, 1400)), int(rng.integers(0, 3))) for _ in range(260)]
TICK = "  IBM ^2.1  GE v0.4  KO ^1.3  XON ^0.8  GM v1.2  T ^0.6  MO ^1.9  DIS v0.3  "

def sky_col(a):
    stops = [(0, (20, 26, 64)), (260, (44, 22, 78)), (520, (10, 8, 26))]
    for (a0, c0), (a1, c1) in zip(stops, stops[1:]):
        if a <= a1:
            u = max(0, (a - a0) / (a1 - a0)); u = round(u * 6) / 6
            return tuple(int(c0[i] + (c1[i] - c0[i]) * u) for i in range(3))
    return stops[-1][1]

def draw_world(img, cam, t, candle_top):
    for y in range(0, LH, 4):
        a = cam + (GROUND - y)
        img[y:y+4] = sky_col(a)
    for sx, sa, k in STARS:
        sy = GROUND - (sa - cam)
        if 0 <= sy < GROUND - 40:
            tw = (math.sin(t * 3 + sx) > 0.6)
            c = (255, 255, 220) if (k == 0 or tw) else (150, 150, 190)
            put(img, sx, sy, 1, 1, c)
    # chart gridlines
    for ga in range(0, 1600, 48):
        gy = GROUND - (ga - cam)
        if 0 <= gy < GROUND:
            for gx in range(0, LW, 6):
                blend(img, gx, gy, 3, 1, (90, 110, 170), 0.35)
    # skyline
    for bx, bw, bh, seed in BUILD:
        top = GROUND - (bh - cam)
        put(img, bx, top, bw, GROUND - top, (12, 14, 34))
        r = np.random.default_rng(seed)
        for wy in range(int(top) + 6, GROUND - 4, 7):
            for wx in range(bx + 3, bx + bw - 3, 5):
                if r.random() < 0.35:
                    put(img, wx, wy, 2, 3, (230, 205, 100))
    # floor
    gy = GROUND + cam
    put(img, 0, gy, LW, LH - gy, (34, 28, 26))
    for fx in range(0, LW, 16):
        put(img, fx, gy, 8, 2, (60, 50, 44))
    # main candle
    ctop = GROUND - (candle_top - cam)
    put(img, 127, ctop, 18, gy - ctop, (18, 60, 30))
    put(img, 128, ctop + 1, 16, gy - ctop - 1, (44, 200, 92))
    put(img, 128, ctop + 1, 3, gy - ctop - 1, (130, 240, 160))
    put(img, 141, ctop + 1, 3, gy - ctop - 1, (28, 150, 66))
    put(img, 135, gy, 2, 16, (28, 150, 66))
    return ctop

def draw_ticker(img, t):
    put(img, 0, 452, LW, 13, (8, 8, 10))
    put(img, 0, 452, LW, 1, (60, 60, 60))
    s = TICK * 4
    off = int(t * 40) % (len(TICK) * 6)
    for i, ch in enumerate(s):
        x = i * 6 - off
        if -6 < x < LW:
            col = (60, 220, 100) if ch in "^" else (230, 70, 60) if ch == 'v' else (240, 200, 80)
            draw_glyphs(img, ch, x, 455, 1, col)

def draw_header(img, score, t):
    blend(img, 0, 34, LW, 24, (6, 6, 14), 0.75)
    text(img, "RAREBULL", 8, 38, 2, (70, 230, 110), shadow=(10, 40, 20))
    sc = "%04d" % int(round(score))
    text(img, sc, LW - 34, 38, 2, (255, 210, 70), align='r', shadow=(60, 40, 0))
    text(img, "PTS", LW - 8, 44, 1, (255, 210, 70), align='r')

def draw_meter(img, score):
    x, y0, y1 = 6, 112, 292
    put(img, x - 1, y0 - 1, 6, y1 - y0 + 2, (8, 8, 16))
    put(img, x, y0, 4, y1 - y0, (40, 40, 60))
    f = min(1, score / 800)
    fy = int(y1 - (y1 - y0) * f)
    put(img, x, fy, 4, y1 - fy, (60, 220, 100))
    # moon
    put(img, x - 1, y0 - 12, 6, 8, (245, 240, 200)); put(img, x + 2, y0 - 11, 2, 2, (200, 195, 160))
    text(img, "MOON", x + 8, y0 - 11, 1, (245, 240, 200), outline=(8, 8, 16))

def draw_card(img, sg, t, typed, cursor_on, flash):
    y0 = 300
    put(img, 10, y0, LW - 20, 76, (8, 22, 12))
    border = (255, 255, 255) if flash else (44, 200, 92)
    put(img, 10, y0, LW - 20, 2, border); put(img, 10, y0 + 74, LW - 20, 2, border)
    put(img, 10, y0, 2, 76, border); put(img, LW - 12, y0, 2, 76, border)
    text(img, "PROMPT %d/8" % sg['num'], 18, y0 + 7, 1, (255, 190, 60))
    text(img, "DAY 19", LW - 18, y0 + 7, 1, (150, 150, 170), align='r')
    text(img, sg['prompt'], LW // 2, y0 + 19, 2, (255, 255, 255), align='c')
    put(img, 20, y0 + 42, LW - 40, 24, (2, 8, 4))
    put(img, 20, y0 + 42, LW - 40, 1, (44, 120, 60)); put(img, 20, y0 + 65, LW - 40, 1, (44, 120, 60))
    w = text(img, "> " + typed, 26, y0 + 48, 2, (90, 255, 130))
    if cursor_on:
        put(img, 26 + w + 3, y0 + 48, 10, 14, (90, 255, 130))

def draw_stamp(img, tier, age, cx, cy):
    name, pts, col = TIERS[tier]
    if age < 0.05: sc = 1
    elif age < 0.12: sc = 3
    else: sc = 2
    s2 = "+%d" % pts
    w = max(text_w(name, sc), text_w(s2, sc + 1)) + 12 * sc // 2 + 8
    h = 7 * sc + 7 * (sc + 1) + 14
    x0, y0 = int(cx - w // 2), int(cy - h // 2)
    put(img, x0 + 2, y0 + 2, w, h, (0, 0, 0))
    put(img, x0, y0, w, h, col)
    dark = tuple(int(c * 0.55) for c in col)
    put(img, x0, y0, w, 2, (255, 255, 255)); put(img, x0, y0 + h - 2, w, 2, dark)
    tc = (255, 255, 255)
    text(img, name, cx, y0 + 5, sc, tc, align='c', shadow=dark)
    text(img, s2, cx, y0 + 9 + 7 * sc, sc + 1, tc, align='c', shadow=dark)

def guess_box(img, t, cx, cy):
    cols = [TIERS[k][2] for k in (1, 2, 3, 4, 5)]
    col = cols[int(t * 14) % 5]
    w, h = 96, 46
    x0, y0 = cx - w // 2, cy - h // 2
    put(img, x0 + 2, y0 + 2, w, h, (0, 0, 0)); put(img, x0, y0, w, h, col)
    dark = tuple(int(c * 0.55) for c in col)
    put(img, x0, y0, w, 2, (255, 255, 255)); put(img, x0, y0 + h - 2, w, 2, dark)
    text(img, "+???", cx, y0 + 12, 4, (255, 255, 255), align='c', shadow=dark)

def confetti(img, t0, t, ox, oy, n, seed):
    age = t - t0
    if age < 0 or age > 1.4: return
    r = np.random.default_rng(seed)
    cols = [(255, 210, 70), (90, 255, 130), (150, 70, 230), (255, 255, 255), (60, 190, 230)]
    for i in range(n):
        vx = r.uniform(-110, 110); vy = r.uniform(-190, -60)
        x = ox + vx * age; y = oy + vy * age + 170 * age * age
        put(img, x, y, 2, 2, cols[i % len(cols)])

def glitch(img, t, amt):
    r = np.random.default_rng(int(t * 1000))
    out = img.copy()
    for _ in range(int(14 * amt)):
        y = int(r.integers(0, LH - 6)); hgt = int(r.integers(2, 10)); sh = int(r.integers(-14, 14))
        out[y:y+hgt] = np.roll(img[y:y+hgt], sh, axis=1)
    out[:, :, 0] = np.roll(out[:, :, 0], 2, axis=1)
    for y in range(int(r.integers(0, 4)), LH, 4):
        out[y] = (out[y] * 0.75).astype(np.uint8)
    nl = int(r.integers(0, LH))
    out[nl:nl+2] = 220
    return out

def caption(img, t):
    for a, b, lines in CAPTIONS:
        if a <= t < b:
            for i, ln in enumerate(lines):
                col = (255, 210, 70) if i == 1 else (255, 255, 255)
                text(img, ln, LW // 2, 70 + i * 19, 2, col, align='c', outline=(0, 0, 0))

# ---------------------------------------------------------------- end card
def end_card(t):
    u = t - END0
    img = np.zeros((LH, LW, 3), np.uint8)
    cam = 520
    draw_world(img, cam, t, -999)
    # big moon
    for yy in range(-14, 15):
        for xx in range(-14, 15):
            if xx * xx + yy * yy <= 196:
                c = (245, 240, 205) if (xx + yy) % 9 else (215, 210, 175)
                put(img, 215 + xx, 190 + yy, 1, 1, c)
    put(img, 219, 182, 4, 3, (205, 200, 165)); put(img, 208, 194, 3, 3, (205, 200, 165))
    # candle + bull
    top = 300
    put(img, 125, top, 22, LH - top, (18, 60, 30)); put(img, 126, top + 1, 20, LH - top, (44, 200, 92))
    put(img, 126, top + 1, 4, LH - top, (130, 240, 160)); put(img, 142, top + 1, 4, LH - top, (28, 150, 66))
    bob = abs(math.sin(u * 5.2)) * 8
    draw_bull(img, 136, top - bob, 3, shades=True)
    text(img, "RAREBULL", LW // 2, 56, 4, (70, 230, 110), align='c', shadow=(10, 50, 20))
    if u > 0.35:
        text(img, "NAME A RARER", LW // 2, 104, 2, (255, 255, 255), align='c', outline=(0, 0, 0))
        text(img, "MEME STOCK?", LW // 2, 123, 2, (200, 150, 255), align='c', outline=(0, 0, 0))
    if u > 0.9:
        blend(img, 0, 330, LW, 70, (0, 0, 0), 0.65)
        text(img, "RAREBULL.APP", LW // 2, 338, 3, (255, 210, 70), align='c', shadow=(60, 40, 0))
        text(img, "NEW PROMPTS", LW // 2, 364, 2, (255, 255, 255), align='c')
        text(img, "EVERY DAY", LW // 2, 382, 2, (255, 255, 255), align='c')
    if u < 0.3:  # pixel dissolve in
        r = np.random.default_rng(3)
        mask = r.random((LH // 6 + 1, LW // 6 + 1)) > (u / 0.3)
        m = np.kron(mask, np.ones((6, 6), bool))[:LH, :LW]
        img[m] = (0, 0, 0)
    return img

# ---------------------------------------------------------------- frame
def frame(t):
    if t >= END0:
        return end_card(t)
    img = np.zeros((LH, LW, 3), np.uint8)
    score = score_at(t)
    ctop_alt = alt_of(score)
    cam = max(0, ctop_alt - 175)
    h, sq = hop_at(t)
    draw_world(img, cam, t, ctop_alt)
    feet = GROUND - (ctop_alt - cam) - h
    shades = t >= SEGS[1]['reveal'] + 0.05 and not (REW0 <= t < REW1)
    draw_bull(img, 136, feet + 1, 3, shades=shades, squash=sq)
    draw_meter(img, score)
    # active segment
    sg = None
    for s_ in SEGS:
        if s_['start'] <= t < s_['end']: sg = s_
    if REW0 <= t < REW1:
        sg = SEGS[0]
    typed = ""; flash = False
    if sg is not None:
        if REW0 <= t < REW1:
            k = len(sg['word']) - int((t - REW0) / 0.05)
            typed = sg['word'][:max(0, k)]
        else:
            k = int((t - sg['ts']) / TYPE) + 1 if t >= sg['ts'] else 0
            typed = sg['word'][:max(0, min(len(sg['word']), k))]
            flash = 0 <= t - sg['enter'] < 0.1
        cursor_on = (int(t * 4) % 2 == 0) or (t < sg['enter'] and t >= sg['ts'])
        cursor_on = cursor_on and t < sg['enter']
        draw_card(img, sg, t, typed, cursor_on, flash)
        age = t - (sg['reveal'] + 0.05)
        if age >= 0 and not (REW0 <= t < REW1):
            draw_stamp(img, sg['tier'], age, LW // 2, 262)
            if sg['tier'] >= 4:
                confetti(img, sg['reveal'] + 0.05, t, 136, feet - 20, 50 if sg['tier'] == 5 else 30, int(sg['reveal'] * 10))
        elif sg['enter'] <= t < sg['reveal'] + 0.05 and not (REW0 <= t < REW1):
            guess_box(img, t, LW // 2, 262)
    draw_header(img, score, t)
    caption(img, t)
    draw_ticker(img, t)
    # new prompt wipe
    for s_ in SEGS[2:]:
        u = (t - s_['start']) / 0.18
        if 0 <= u < 1:
            put(img, 10, 300, int((LW - 20) * (1 - u)), 76, (44, 200, 92))
    if REW0 <= t < REW1:
        img = glitch(img, t, 1.0)
        if int(t * 8) % 2 == 0:
            text(img, "< < REWIND", LW // 2, 200, 3, (255, 255, 255), align='c', outline=(0, 0, 0))
    # shake on black swan
    for (te, d, tier) in EV:
        if tier == 5 and 0 <= t - te < 0.3:
            dx = int(round(math.sin((t - te) * 90) * 3))
            img = np.roll(img, dx, axis=1)
    return img

# ---------------------------------------------------------------- audio
def env(n, a=0.002, r=0.05):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr)
    return e

def sq(freq, dur, duty=0.25, vol=0.3):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = np.broadcast_to(freq, (n,)) if np.ndim(freq) else np.full(n, freq)
    ph = np.cumsum(f) / SR
    return np.where((ph % 1) < duty, 1.0, -1.0) * vol

def tri(freq, dur, vol=0.3):
    n = int(dur * SR); ph = (np.arange(n) * freq / SR) % 1
    return (4 * np.abs(ph - 0.5) - 1) * vol

def noise(dur, vol=0.2, seed=0):
    return np.random.default_rng(seed).uniform(-1, 1, int(dur * SR)) * vol

def mtof(m): return 440 * 2 ** ((m - 69) / 12)

def add(buf, sig, t):
    i = int(t * SR); j = min(len(buf), i + len(sig))
    if i < len(buf): buf[i:j] += sig[:j - i]

def build_audio():
    n = int(DUR * SR)
    mus = np.zeros(n); sfx = np.zeros(n)
    bpm = 132; beat = 60 / bpm; st = beat / 4
    prog = [(57, [0, 3, 7, 12]), (53, [0, 4, 7, 12]), (48, [0, 4, 7, 12]), (55, [0, 4, 7, 11])]  # Am F C G
    lead = [76, 74, 72, 74, 76, 76, 76, 0, 74, 74, 74, 0, 76, 79, 79, 0]
    t = 0.0; bar = 0
    while t < END0:
        root, chord = prog[bar % 4]
        for s16 in range(16):
            tt = t + s16 * st
            if tt >= END0: break
            if REW0 - 0.05 <= tt < REW1: continue
            nn = root + 12 + chord[s16 % 4]
            add(mus, sq(mtof(nn), st * 0.9, 0.125, 0.05) * env(int(st * 0.9 * SR), r=0.02), tt)
            if s16 % 2 == 0:
                add(mus, tri(mtof(root - 12 + (7 if s16 % 8 == 4 else 0)), st * 1.8, 0.22) * env(int(st * 1.8 * SR), r=0.03), tt)
            if s16 % 4 == 2:
                add(mus, noise(0.03, 0.08, s16) * env(int(0.03 * SR), r=0.02), tt)
            if s16 % 4 == 0:
                kk = int(0.12 * SR); f = np.linspace(150, 40, kk)
                add(mus, np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35 * np.linspace(1, 0, kk), tt)
            ln = lead[(s16 + bar * 5) % 16] if bar % 2 == 1 else 0
            if ln and s16 % 2 == 0:
                add(mus, sq(mtof(ln - 12 + (0 if bar % 4 < 2 else -2)), st * 1.7, 0.5, 0.035) * env(int(st * 1.7 * SR), r=0.04), tt)
        t += 16 * st; bar += 1
    # end jingle (C major fanfare) + soft pad
    for i, m in enumerate([72, 76, 79, 84, 79, 84]):
        d = 0.11 if i < 5 else 0.9
        add(mus, sq(mtof(m), d, 0.25, 0.09) * env(int(d * SR), r=0.08 if i < 5 else 0.6), END0 + 0.1 + i * 0.11)
    for m in [48, 55, 60, 64]:
        add(mus, tri(mtof(m), 3.2, 0.08) * env(int(3.2 * SR), a=0.2, r=1.2), END0 + 0.75)
    # SFX
    for sg in SEGS:
        for i in range(len(sg['word'])):
            if sg['word'][i] == ' ': continue
            add(sfx, sq(1800 + (i % 3) * 150, 0.022, 0.5, 0.10) * env(int(0.022 * SR), r=0.01), sg['ts'] + i * TYPE)
        add(sfx, sq(880, 0.05, 0.5, 0.12) * env(int(0.05 * SR)), sg['enter'])
        add(sfx, sq(1320, 0.07, 0.5, 0.12) * env(int(0.07 * SR)), sg['enter'] + 0.05)
        te = sg['reveal'] + 0.05; tier = sg['tier']
        gd = sg['reveal'] - sg['enter']
        if gd > 0.2:  # drumroll + rising blips while guessing
            k = 0
            while k * 0.045 < gd:
                add(sfx, noise(0.03, 0.10, 20 + k) * env(int(0.03 * SR), r=0.02), sg['enter'] + 0.08 + k * 0.045)
                add(sfx, sq(mtof(60 + (k % 12) * 2), 0.03, 0.5, 0.05) * env(int(0.03 * SR), r=0.02), sg["enter"] + 0.08 + k * 0.045)
                k += 1
        if tier == 1:
            for k, m in enumerate([67, 66, 65]):
                add(sfx, sq(mtof(m), 0.16 if k < 2 else 0.4, 0.5, 0.11) * env(int((0.16 if k < 2 else 0.4) * SR), r=0.1), te + 0.1 + k * 0.17)
        else:
            notes = [72, 76, 79, 84, 88, 91][:2 + tier]
            for k, m in enumerate(notes):
                add(sfx, sq(mtof(m), 0.06, 0.25, 0.12) * env(int(0.06 * SR), r=0.02), te + k * 0.05)
            if tier == 5:
                add(sfx, noise(0.5, 0.08, 9) * np.linspace(1, 0, int(0.5 * SR)) ** 2, te)
                add(sfx, sq(mtof(96), 0.3, 0.125, 0.06) * env(int(0.3 * SR), r=0.25), te + 0.3)
        # jump sweep
        jd = 0.28; f = np.linspace(260, 900 + tier * 120, int(jd * SR))
        add(sfx, sq(f, jd, 0.5, 0.06) * env(int(jd * SR), r=0.08), te)
    # rewind sweep
    rd = REW1 - REW0; f = np.linspace(1400, 90, int(rd * SR)) * (1 + 0.08 * np.sin(np.arange(int(rd * SR)) / SR * 2 * np.pi * 18))
    add(sfx, sq(f, rd, 0.5, 0.09) * env(int(rd * SR), r=0.05), REW0)
    add(sfx, noise(rd, 0.05, 4) * env(int(rd * SR)), REW0)
    # end whoosh
    add(sfx, noise(0.35, 0.07, 11) * np.linspace(0, 1, int(0.35 * SR)) ** 2, END0 - 0.3)
    mix = mus * 0.8 + sfx
    mix[-int(0.6 * SR):] *= np.linspace(1, 0, int(0.6 * SR))
    mix = np.tanh(mix * 1.2)
    mix = mix / np.max(np.abs(mix)) * 0.89
    return mix

def write_wav(path, mono):
    st = np.stack([mono, mono], 1)
    data = (st * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes())

if __name__ == "__main__":
    wav = OUT + ".wav"
    write_wav(wav, build_audio())
    if os.environ.get("PREVIEW"):
        from PIL import Image
        for ts in map(float, os.environ["PREVIEW"].split(",")):
            f = frame(ts)
            Image.fromarray(np.repeat(np.repeat(f, S, 0), S, 1)).save(f"{OUT}_{ts:05.2f}.png")
        sys.exit(0)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{LW*S}x{LH*S}",
           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(NF):
        f = frame(i / FPS)
        p.stdin.write(np.repeat(np.repeat(f, S, 0), S, 1).tobytes())
    p.stdin.close(); p.wait()
    os.remove(wav)
    print("done", OUT)
