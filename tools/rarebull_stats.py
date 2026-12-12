"""RareBull stats reel: most common vs rarest answers for one past prompt.
Reuses the pixel world/font/bull/audio helpers from rarebull_gameplay.py.
Usage: python3 rarebull_stats.py out.mp4   (PREVIEW=1.0,5.0 for PNG frames)
Data (Day 17, prompt 1 "Name a Nordic company", final answers from Supabase):
45 players, 29 correct; IKEA 10, Spotify 4, LEGO 3, Novo Nordisk 2;
1 player each: Oura (tier 3), Max Hamburgers (tier 3), Ice (tier 5).
"""
import sys, os, math, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_argv = sys.argv; sys.argv = [sys.argv[0]]
import rarebull_gameplay as rg
sys.argv = _argv
rg.GM['#'] = np.array([[c == '#' for c in r] for r in [" # # "," # # ","#####"," # # ","#####"," # # "," # # "]], bool)
from rarebull_gameplay import (LW, LH, S, FPS, SR, put, blend, text, text_w, draw_bull, draw_world,
                               draw_ticker, draw_meter, draw_stamp, confetti, TIERS, GROUND,
                               env, sq, tri, noise, mtof, add, write_wav)

OUT = sys.argv[1] if len(sys.argv) > 1 else "rarebull_stats.mp4"
DUR = 17.5
NF = int(DUR * FPS)

DAY, PNUM, PROMPT = 17, 1, ["NAME A NORDIC", "COMPANY"]
PLAYERS = 45
COMMON = [("IKEA", 10), ("SPOTIFY", 4), ("LEGO", 3), ("NOVO NORDISK", 2)]
RARE = [  # (rank, name, country, tier, start, stamp)
    (3, "OURA", "FINLAND", 3, 7.3, 7.75),
    (2, "MAX HAMBURGERS", "SWEDEN", 3, 8.95, 9.4),
    (1, "ICE", "NORWAY", 5, 10.6, 11.1),
]
HOOK1, COMMON0, COMMON1, RARE1, CTA1 = 2.4, 2.4, 7.0, 12.6, 14.2
END0 = CTA1
IKEA_TS, IKEA_ENTER = 0.3, 0.8
ROW_T = [2.75, 3.3, 3.85, 4.4]

EV = [(IKEA_ENTER + 0.05, 10, 1)] + [(r[5], TIERS[r[3]][1], r[3]) for r in RARE]

def ease(u):
    u = min(1, max(0, u)); return 1 - (1 - u) ** 3

def score_at(t):
    return sum(d * ease((t - te) / 0.45) for te, d, _ in EV if t >= te)

def hop_at(t):
    h = 0; sqh = 0
    for te, d, tier in EV:
        u = (t - te) / 0.55
        if 0 <= u <= 1: h += math.sin(math.pi * u) * (6 + tier * 4)
        if -0.08 <= t - te < 0: sqh = 2
    return h, sqh

CAPS = [(0.0, IKEA_ENTER + 0.05, ["WE ASKED %d" % PLAYERS, "PLAYERS..."]),
        (IKEA_ENTER + 0.05, HOOK1, ["1 IN 3 SAID", "IKEA"]),
        (COMMON0, COMMON1, ["THE SAFE PICKS", "= 10 PTS EACH"]),
        (COMMON1, RARE1, ["THE RAREST", "CORRECT ANSWERS"]),
        (RARE1, CTA1, ["NAME A RARER ONE", "IN THE COMMENTS"])]

def caption(img, t):
    for a, b, lines in CAPS:
        if a <= t < b:
            pop = 1 if t - a > 0.08 else 0
            for i, ln in enumerate(lines):
                col = (255, 210, 70) if (i == 1 and a == IKEA_ENTER + 0.05) else (255, 255, 255)
                text(img, ln, LW // 2, 68 + i * 19 - (0 if pop else 3), 2, col, align='c', outline=(0, 0, 0))

def header(img, score):
    blend(img, 0, 34, LW, 24, (6, 6, 14), 0.75)
    text(img, "RAREBULL", 8, 38, 2, (70, 230, 110), shadow=(10, 40, 20))
    text(img, "%04d" % int(round(score)), LW - 34, 38, 2, (255, 210, 70), align='r', shadow=(60, 40, 0))
    text(img, "PTS", LW - 8, 44, 1, (255, 210, 70), align='r')

def frame_box(img, y0, h, border=(44, 200, 92), fill=(8, 22, 12)):
    put(img, 10, y0, LW - 20, h, fill)
    put(img, 10, y0, LW - 20, 2, border); put(img, 10, y0 + h - 2, LW - 20, 2, border)
    put(img, 10, y0, 2, h, border); put(img, LW - 12, y0, 2, h, border)

def hook_panel(img, t):
    y0 = 112
    frame_box(img, y0, 100, (255, 255, 255) if 0 <= t - IKEA_ENTER < 0.1 else (44, 200, 92))
    text(img, "PROMPT %d/8" % PNUM, 18, y0 + 7, 1, (255, 190, 60))
    text(img, "DAY %d" % DAY, LW - 18, y0 + 7, 1, (150, 150, 170), align='r')
    text(img, PROMPT[0], LW // 2, y0 + 20, 2, (255, 255, 255), align='c')
    text(img, PROMPT[1], LW // 2, y0 + 38, 2, (255, 255, 255), align='c')
    put(img, 20, y0 + 64, LW - 40, 24, (2, 8, 4))
    put(img, 20, y0 + 64, LW - 40, 1, (44, 120, 60)); put(img, 20, y0 + 87, LW - 40, 1, (44, 120, 60))
    k = int((t - IKEA_TS) / 0.09) + 1 if t >= IKEA_TS else 0
    typed = "IKEA"[:max(0, min(4, k))]
    w = text(img, "> " + typed, 26, y0 + 70, 2, (90, 255, 130))
    if t < IKEA_ENTER and int(t * 6) % 2 == 0:
        put(img, 26 + w + 3, y0 + 70, 10, 14, (90, 255, 130))
    age = t - (IKEA_ENTER + 0.05)
    if age >= 0:
        draw_stamp(img, 1, age, LW // 2, 250)

def common_panel(img, t):
    y0 = 112
    frame_box(img, y0, 186)
    text(img, "MOST COMMON", LW // 2, y0 + 9, 2, (255, 190, 60), align='c')
    text(img, "DAY %d: NORDIC COMPANY" % DAY, LW // 2, y0 + 28, 1, (150, 150, 170), align='c')
    mx = COMMON[0][1]
    for i, (name, n) in enumerate(COMMON):
        ta = ROW_T[i]
        if t < ta: continue
        u = ease((t - ta) / 0.4)
        ry = y0 + 44 + i * 35
        slide = int((1 - ease((t - ta) / 0.18)) * 40)
        text(img, name, 20 - slide, ry, 2, (255, 255, 255))
        bw = int(150 * (n / mx) * u)
        put(img, 20, ry + 17, max(2, bw), 9, (120, 124, 132))
        put(img, 20, ry + 17, max(2, bw), 2, (190, 194, 200))
        text(img, "%d" % round(n * u), 20 + bw + 6, ry + 16, 1, (230, 230, 240))
        if u > 0.95:
            tag = "+10"
            put(img, LW - 54, ry + 13, 38, 15, (120, 124, 132))
            text(img, tag, LW - 35, ry + 17, 1, (255, 255, 255), align='c')

def rare_panel(img, t, feet):
    cur = None
    for r in RARE:
        if r[4] <= t: cur = r
    if cur is None:
        return
    rank, name, country, tier, ts, tst = cur
    y0 = 112
    col = TIERS[tier][2]
    frame_box(img, y0, 104, col if 0 <= t - tst < 0.12 else (44, 200, 92))
    text(img, "RAREST #%d" % rank, LW // 2, y0 + 9, 2, (255, 190, 60), align='c')
    u = t - ts
    sc = 3 if text_w(name, 3) <= LW - 30 else 2
    drop = int((1 - ease(u / 0.22)) * 30)
    if u >= 0:
        text(img, name, LW // 2, y0 + 34 - drop, sc, (255, 255, 255), align='c', shadow=(0, 60, 20))
    if u > 0.25:
        text(img, country, LW // 2, y0 + 64, 2, (150, 200, 255), align='c')
    if u > 0.3:
        text(img, "ONLY 1 PLAYER SAID IT", LW // 2, y0 + 86, 1, (200, 200, 210), align='c')
    age = t - tst
    if age >= 0:
        draw_stamp(img, tier, age, LW // 2, 250)
        if tier >= 3:
            confetti(img, tst, t, 136, feet - 20, 60 if tier == 5 else 26, int(tst * 10))
    # wipe in
    w = (t - ts) / 0.16
    if 0 <= w < 1:
        put(img, 10, y0, int((LW - 20) * (1 - w)), 104, col)

def zzz(img, t, x, y):
    for i in range(3):
        ph = (t * 1.2 + i / 3) % 1
        text(img, "Z", x + i * 6 + int(ph * 6), y - int(ph * 22), 1, (200, 200, 230), outline=(0, 0, 0))

def end_card(t):
    u = t - END0
    img = np.zeros((LH, LW, 3), np.uint8)
    draw_world(img, 520, t, -999)
    for yy in range(-14, 15):
        for xx in range(-14, 15):
            if xx * xx + yy * yy <= 196:
                c = (245, 240, 205) if (xx + yy) % 9 else (215, 210, 175)
                put(img, 215 + xx, 196 + yy, 1, 1, c)
    put(img, 219, 188, 4, 3, (205, 200, 165)); put(img, 208, 200, 3, 3, (205, 200, 165))
    top = 372
    put(img, 125, top, 22, LH - top, (18, 60, 30)); put(img, 126, top + 1, 20, LH - top, (44, 200, 92))
    put(img, 126, top + 1, 4, LH - top, (130, 240, 160)); put(img, 142, top + 1, 4, LH - top, (28, 150, 66))
    draw_bull(img, 136, top - abs(math.sin(u * 5.2)) * 8, 3, shades=True)
    text(img, "RAREBULL", LW // 2, 60, 4, (70, 230, 110), align='c', shadow=(10, 50, 20))
    if u > 0.35:
        text(img, "RARER ANSWER", LW // 2, 106, 2, (255, 255, 255), align='c', outline=(0, 0, 0))
        text(img, "= MORE POINTS", LW // 2, 125, 2, (200, 150, 255), align='c', outline=(0, 0, 0))
    if u > 0.9:
        blend(img, 0, 236, LW, 66, (0, 0, 0), 0.7)
        text(img, "RAREBULL.APP", LW // 2, 243, 3, (255, 210, 70), align='c', shadow=(60, 40, 0))
        text(img, "NEW PROMPTS EVERY DAY", LW // 2, 272, 1, (255, 255, 255), align='c')
        text(img, "FREE - 8 PROMPTS A DAY", LW // 2, 286, 1, (150, 220, 160), align='c')
    if u < 0.3:
        r = np.random.default_rng(3)
        mask = r.random((LH // 6 + 1, LW // 6 + 1)) > (u / 0.3)
        img[np.kron(mask, np.ones((6, 6), bool))[:LH, :LW]] = (0, 0, 0)
    return img

def frame(t):
    if t >= END0:
        return end_card(t)
    img = np.zeros((LH, LW, 3), np.uint8)
    score = score_at(t)
    alt = 30 + score * 0.8
    cam = max(0, alt - 40)
    h, sqh = hop_at(t)
    draw_world(img, cam, t, alt)
    feet = GROUND - (alt - cam) - h
    shades = t >= RARE[2][5]
    draw_bull(img, 136, feet + 1, 3, shades=shades, squash=sqh)
    if IKEA_ENTER < t < COMMON1:
        zzz(img, t, 160, int(feet) - 40)
    draw_meter(img, score)
    if t < HOOK1:
        hook_panel(img, t)
    elif t < COMMON1:
        common_panel(img, t)
    elif t < RARE1:
        rare_panel(img, t, feet)
    else:
        u = t - RARE1
        blend(img, 10, 150, LW - 20, 60, (0, 0, 0), 0.6)
        text(img, "1 PLAYER = 100 PTS", LW // 2, 162, 2, (200, 150, 255), align='c', outline=(0, 0, 0))
        text(img, "10 PLAYERS = 10 PTS", LW // 2, 186, 2, (190, 190, 200), align='c', outline=(0, 0, 0))
    header(img, score)
    caption(img, t)
    draw_ticker(img, t)
    if COMMON1 <= t < COMMON1 + 0.3:   # "BUT..." flash transition
        blend(img, 0, 0, LW, LH, (0, 0, 0), 0.6)
        text(img, "BUT...", LW // 2, 200, 4, (255, 255, 255), align='c', outline=(0, 0, 0))
    for te, d, tier in EV:
        if tier == 5 and 0 <= t - te < 0.35:
            img = np.roll(img, int(round(math.sin((t - te) * 90) * 3)), axis=1)
            if t - te < 0.06: img = np.clip(img.astype(int) + 90, 0, 255).astype(np.uint8)
    return img

# ---------------------------------------------------------------- audio
def tier_sfx(sfx, tier, te):
    if tier == 1:
        for k, m in enumerate([67, 66, 65]):
            d = 0.16 if k < 2 else 0.4
            add(sfx, sq(mtof(m), d, 0.5, 0.11) * env(int(d * SR), r=0.1), te + 0.1 + k * 0.17)
    else:
        for k, m in enumerate([72, 76, 79, 84, 88, 91][:2 + tier]):
            add(sfx, sq(mtof(m), 0.06, 0.25, 0.12) * env(int(0.06 * SR), r=0.02), te + k * 0.05)
        if tier == 5:
            add(sfx, noise(0.6, 0.1, 9) * np.linspace(1, 0, int(0.6 * SR)) ** 2, te)
            add(sfx, sq(mtof(96), 0.35, 0.125, 0.06) * env(int(0.35 * SR), r=0.3), te + 0.3)
    jd = 0.28; f = np.linspace(260, 900 + tier * 120, int(jd * SR))
    add(sfx, sq(f, jd, 0.5, 0.06) * env(int(jd * SR), r=0.08), te)

def build_audio():
    n = int(DUR * SR); mus = np.zeros(n); sfx = np.zeros(n)
    bpm = 128; st = 60 / bpm / 4
    prog = [(57, [0, 3, 7, 12]), (53, [0, 4, 7, 12]), (48, [0, 4, 7, 12]), (55, [0, 4, 7, 11])]
    lead = [76, 0, 79, 76, 74, 0, 72, 74, 76, 76, 0, 79, 81, 0, 79, 0]
    t = 0.0; bar = 0
    while t < END0:
        root, chord = prog[bar % 4]
        for s in range(16):
            tt = t + s * st
            if tt >= END0: break
            if COMMON1 - 0.05 <= tt < COMMON1 + 0.3: continue   # drop-out on "BUT..."
            add(mus, sq(mtof(root + 12 + chord[s % 4]), st * 0.9, 0.125, 0.045) * env(int(st * 0.9 * SR), r=0.02), tt)
            if s % 2 == 0:
                add(mus, tri(mtof(root - 12 + (7 if s % 8 == 4 else 0)), st * 1.8, 0.22) * env(int(st * 1.8 * SR), r=0.03), tt)
            if s % 4 == 2:
                add(mus, noise(0.03, 0.08, s) * env(int(0.03 * SR), r=0.02), tt)
            if s % 4 == 0:
                kk = int(0.12 * SR); f = np.linspace(150, 40, kk)
                add(mus, np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35 * np.linspace(1, 0, kk), tt)
            if tt >= COMMON1 and s % 2 == 0:   # lead joins for the rare section
                ln = lead[s]
                if ln:
                    add(mus, sq(mtof(ln - 12), st * 1.7, 0.5, 0.035) * env(int(st * 1.7 * SR), r=0.04), tt)
        t += 16 * st; bar += 1
    for i, m in enumerate([72, 76, 79, 84, 79, 84]):
        d = 0.11 if i < 5 else 0.9
        add(mus, sq(mtof(m), d, 0.25, 0.09) * env(int(d * SR), r=0.08 if i < 5 else 0.6), END0 + 0.1 + i * 0.11)
    for m in [48, 55, 60, 64]:
        add(mus, tri(mtof(m), 3.0, 0.08) * env(int(3.0 * SR), a=0.2, r=1.2), END0 + 0.75)
    # typing + enter for IKEA
    for i in range(4):
        add(sfx, sq(1800 + (i % 3) * 150, 0.022, 0.5, 0.10) * env(int(0.022 * SR), r=0.01), IKEA_TS + i * 0.09)
    add(sfx, sq(880, 0.05, 0.5, 0.12) * env(int(0.05 * SR)), IKEA_ENTER)
    tier_sfx(sfx, 1, IKEA_ENTER + 0.05)
    # bar blips
    for i, ta in enumerate(ROW_T):
        d = 0.35; f = np.linspace(mtof(60 + i * 3), mtof(67 + i * 3), int(d * SR))
        add(sfx, sq(f, d, 0.25, 0.05) * env(int(d * SR), r=0.1), ta)
    # "BUT..." hit
    add(sfx, sq(mtof(43), 0.3, 0.5, 0.12) * env(int(0.3 * SR), r=0.2), COMMON1)
    add(sfx, noise(0.25, 0.1, 5) * np.linspace(1, 0, int(0.25 * SR)), COMMON1)
    for r in RARE:
        add(sfx, noise(0.18, 0.06, r[0]) * np.linspace(0, 1, int(0.18 * SR)), r[4] - 0.1)
        tier_sfx(sfx, r[3], r[5])
    add(sfx, noise(0.35, 0.07, 11) * np.linspace(0, 1, int(0.35 * SR)) ** 2, END0 - 0.3)
    mix = mus * 0.8 + sfx
    mix[-int(0.6 * SR):] *= np.linspace(1, 0, int(0.6 * SR))
    mix = np.tanh(mix * 1.2)
    return mix / np.max(np.abs(mix)) * 0.89

if __name__ == "__main__":
    if os.environ.get("PREVIEW"):
        from PIL import Image
        for ts in map(float, os.environ["PREVIEW"].split(",")):
            Image.fromarray(np.repeat(np.repeat(frame(ts), 2, 0), 2, 1)).save(f"{OUT}_{ts:05.2f}.png")
        sys.exit(0)
    wav = OUT + ".wav"
    write_wav(wav, build_audio())
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{LW*S}x{LH*S}",
           "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(NF):
        p.stdin.write(np.repeat(np.repeat(frame(i / FPS), S, 0), S, 1).tobytes())
    p.stdin.close(); p.wait()
    os.remove(wav)
    print("done", OUT)
