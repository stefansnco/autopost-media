"""RareBull "Can you name...?" challenge reel: question, 3-sec countdown, tier-ladder reveal.
Reuses the pixel world/font/bull/audio helpers from rarebull_gameplay.py.
Usage: python3 rarebull_challenge.py out.mp4   (PREVIEW=1.0,5.0 for PNG frames)
Data (Day 21, prompt 1/8 spirits brand, final answers from Supabase):
38 players; Johnnie Walker 3 (tier 1), Don Julio 2 (tier 2), Green Spot 2 (tier 3),
New Amsterdam 2 (tier 4), Fleischmann's 1 (tier 5).
"""
import sys, os, math, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_argv = sys.argv; sys.argv = [sys.argv[0]]
import rarebull_gameplay as rg
sys.argv = _argv
rg.GM["'"] = np.array([[c == '#' for c in r] for r in ["  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "]], bool)
from rarebull_gameplay import (LW, LH, S, FPS, SR, put, blend, text, text_w, draw_bull, draw_world,
                               draw_ticker, draw_meter, draw_stamp, confetti, TIERS, GROUND,
                               env, sq, tri, noise, mtof, add, write_wav)

OUT = sys.argv[1] if len(sys.argv) > 1 else "rarebull_challenge.mp4"
DUR = 16.5
NF = int(DUR * FPS)

DAY, PNUM, PLAYERS = 21, 1, 38
PROMPT = ["NAME A", "SPIRITS BRAND"]
HOOK = "JOHNNIE WALKER"
HOOK_TS, HOOK_ENTER = 0.15, 1.5           # hook answer typed in
CD0, CD1 = 2.6, 5.6                       # countdown 3-2-1
TIME_T = CD1                              # "TIME!" flash
LAD0 = CD1 + 0.35                         # ladder panel appears
# ladder rows, bottom (tier 1) to top (tier 5): (tier, answer, players, reveal time)
ROWS = [(1, "JOHNNIE WALKER", 3, LAD0),
        (2, "DON JULIO", 2, 6.95),
        (3, "GREEN SPOT", 2, 8.05),
        (4, "NEW AMSTERDAM", 2, 9.15),
        (5, "FLEISCHMANN'S", 1, 10.35)]
CTA0 = 11.8
END0 = 13.3

EV = [(HOOK_ENTER + 0.05, 10, 1)] + [(r[3], TIERS[r[0]][1], r[0]) for r in ROWS[1:]]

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

CAPS = [(0.0, CD0, ["NAME ONE RARER THAN", "JOHNNIE WALKER"]),
        (CD0, CD1, ["PAUSE AND", "TYPE YOUR GUESS"]),
        (LAD0, 9.15, ["WHAT %d PLAYERS" % PLAYERS, "ACTUALLY SAID"]),
        (9.15, 10.35, ["NEW AMSTERDAM?", "TENDIES +85"]),
        (10.35, CTA0, ["BOTTOM SHELF.", "TOP SCORE. +100"]),
        (CTA0, END0, ["WHAT WOULD YOU POUR?", "DROP IT BELOW"])]

def caption(img, t):
    for a, b, lines in CAPS:
        if a <= t < b:
            for i, ln in enumerate(lines):
                col = (255, 210, 70) if (a == 0.0 and i == 1) else (255, 255, 255)
                text(img, ln, LW // 2, 68 + i * 19, 2, col, align='c', outline=(0, 0, 0))

def header(img, score):
    blend(img, 0, 34, LW, 24, (6, 6, 14), 0.75)
    text(img, "RAREBULL", 8, 38, 2, (70, 230, 110), shadow=(10, 40, 20))
    text(img, "%04d" % int(round(score)), LW - 34, 38, 2, (255, 210, 70), align='r', shadow=(60, 40, 0))
    text(img, "PTS", LW - 8, 44, 1, (255, 210, 70), align='r')

def frame_box(img, y0, h, border=(44, 200, 92), fill=(8, 22, 12)):
    put(img, 10, y0, LW - 20, h, fill)
    put(img, 10, y0, LW - 20, 2, border); put(img, 10, y0 + h - 2, LW - 20, 2, border)
    put(img, 10, y0, 2, h, border); put(img, LW - 12, y0, 2, h, border)

def zzz(img, t, x, y):
    for i in range(3):
        ph = (t * 1.2 + i / 3) % 1
        text(img, "Z", x + i * 6 + int(ph * 6), y - int(ph * 22), 1, (200, 200, 230), outline=(0, 0, 0))

def question_panel(img, t):
    """Prompt card: Rolex typed in, then 3-2-1 countdown with an empty input."""
    y0 = 112
    flash = 0 <= t - HOOK_ENTER < 0.1
    frame_box(img, y0, 104, (255, 255, 255) if flash else (44, 200, 92))
    text(img, "PROMPT %d/8" % PNUM, 18, y0 + 7, 1, (255, 190, 60))
    text(img, "DAY %d" % DAY, LW - 18, y0 + 7, 1, (150, 150, 170), align='r')
    text(img, PROMPT[0], LW // 2, y0 + 20, 2, (255, 255, 255), align='c')
    text(img, PROMPT[1], LW // 2, y0 + 38, 3, (255, 255, 255), align='c', shadow=(0, 60, 20))
    put(img, 20, y0 + 68, LW - 40, 24, (2, 8, 4))
    put(img, 20, y0 + 68, LW - 40, 1, (44, 120, 60)); put(img, 20, y0 + 91, LW - 40, 1, (44, 120, 60))
    if t < CD0:
        k = int((t - HOOK_TS) / 0.09) + 1 if t >= HOOK_TS else 0
        typed = HOOK[:max(0, min(len(HOOK), k))]
        w = text(img, "> " + typed, 26, y0 + 74, 2, (90, 255, 130))
        if t < HOOK_ENTER and int(t * 6) % 2 == 0:
            put(img, 26 + w + 3, y0 + 74, 10, 14, (90, 255, 130))
        age = t - (HOOK_ENTER + 0.05)
        if age >= 0:
            draw_stamp(img, 1, age, LW // 2, 252)
    else:
        w = text(img, "> ", 26, y0 + 74, 2, (90, 255, 130))
        if int(t * 4) % 2 == 0:
            put(img, 26 + w + 3, y0 + 74, 10, 14, (90, 255, 130))
        # countdown
        rem = CD1 - t
        n = int(math.ceil(rem))
        frac = rem - (n - 1)              # 1 -> 0 within each second
        sc = 9 if frac > 0.85 else 8
        col = (255, 210, 70) if n > 1 else (255, 90, 70)
        text(img, str(max(1, n)), LW // 2, 238 - (sc - 8) * 3, sc, col, align='c', outline=(0, 0, 0))
        # draining timer bar
        bw = int((LW - 60) * max(0, rem) / (CD1 - CD0))
        put(img, 30, 222, LW - 60, 6, (30, 30, 40))
        put(img, 30, 222, bw, 6, col)

def ladder_panel(img, t):
    y0, rh = 112, 32
    frame_box(img, y0, 4 + rh * 5 + 30)
    text(img, "DAY %d: SPIRITS BRAND" % DAY, LW // 2, y0 + 8, 1, (255, 190, 60), align='c')
    for i, (tier, name, n, tr) in enumerate(ROWS):
        ry = y0 + 22 + (4 - i) * rh           # tier 5 on top
        name_t, pts, col = TIERS[tier]
        dark = tuple(int(c * 0.35) for c in col)
        put(img, 16, ry, LW - 32, rh - 4, dark)
        put(img, 16, ry, 4, rh - 4, col)
        if t < tr:
            text(img, "?????", LW // 2 + 10, ry + 9, 2, (70, 80, 90), align='c')
            text(img, name_t, 26, ry + 3, 1, tuple(int(c * 0.6) for c in col))
            continue
        u = t - tr
        drop = int((1 - ease(u / 0.2)) * 14)
        text(img, name_t, 26, ry + 3, 1, col)
        text(img, "+%d" % pts, LW - 22, ry + 3, 1, (255, 255, 255), align='r')
        sc = 2
        text(img, name, 26, ry + 12 - drop, sc, (255, 255, 255), shadow=(0, 0, 0))
        if u > 0.25:
            txt = "%d SAID IT" % n if n > 1 else "ONLY 1!"
            text(img, txt, LW - 54, ry + 3, 1, (200, 200, 210) if n > 1 else (255, 210, 70), align='r')
        if u < 0.12:
            blend(img, 16, ry, LW - 32, rh - 4, (255, 255, 255), 0.6 * (1 - u / 0.12))
    if t >= CTA0 - 0.3:
        text(img, "RARER ANSWER = MORE POINTS", LW // 2, y0 + 22 + rh * 5 + 1, 1, (150, 220, 160), align='c')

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
        text(img, "8 PROMPTS A DAY", LW // 2, 106, 2, (255, 255, 255), align='c', outline=(0, 0, 0))
        text(img, "GO RARE OR GO HOME", LW // 2, 125, 2, (200, 150, 255), align='c', outline=(0, 0, 0))
    if u > 0.9:
        blend(img, 0, 236, LW, 66, (0, 0, 0), 0.7)
        text(img, "RAREBULL.APP", LW // 2, 243, 3, (255, 210, 70), align='c', shadow=(60, 40, 0))
        text(img, "NEW PROMPTS EVERY DAY", LW // 2, 272, 1, (255, 255, 255), align='c')
        text(img, "FREE TO PLAY", LW // 2, 286, 1, (150, 220, 160), align='c')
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
    cam = max(0, alt - 25)
    h, sqh = hop_at(t)
    draw_world(img, cam, t, alt)
    feet = GROUND - (alt - cam) - h
    shades = t >= ROWS[4][3]
    draw_bull(img, 136, feet + 1, 3, shades=shades, squash=sqh)
    if HOOK_ENTER < t < LAD0:
        zzz(img, t, 160, int(feet) - 40)
    draw_meter(img, score)
    if t < TIME_T:
        question_panel(img, t)
    elif t >= LAD0:
        ladder_panel(img, t)
    # floating +pts over the bull
    for te, d, tier in EV[1:]:
        a = t - te
        if 0 <= a < 0.8:
            text(img, "+%d" % d, 172, int(feet) - 36 - int(a * 24), 2, TIERS[tier][2], outline=(0, 0, 0))
        if tier >= 4:
            confetti(img, te, t, 136, feet - 20, 60 if tier == 5 else 26, int(te * 10))
    header(img, score)
    caption(img, t)
    draw_ticker(img, t)
    if TIME_T <= t < LAD0:
        blend(img, 0, 0, LW, LH, (0, 0, 0), 0.55)
        text(img, "TIME!", LW // 2, 196, 5, (255, 90, 70), align='c', outline=(0, 0, 0))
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
    bpm = 136; st = 60 / bpm / 4
    prog = [(57, [0, 3, 7, 12]), (53, [0, 4, 7, 12]), (48, [0, 4, 7, 12]), (55, [0, 4, 7, 11])]
    lead = [76, 0, 76, 79, 81, 0, 79, 76, 74, 0, 72, 74, 76, 0, 0, 0]
    t = 0.0; bar = 0
    while t < END0:
        root, chord = prog[bar % 4]
        for s in range(16):
            tt = t + s * st
            if tt >= END0: break
            countdown = CD0 <= tt < CD1
            if TIME_T - 0.05 <= tt < LAD0: continue        # silence for "TIME!" hit
            if not countdown:
                add(mus, sq(mtof(root + 12 + chord[s % 4]), st * 0.9, 0.125, 0.045) * env(int(st * 0.9 * SR), r=0.02), tt)
            if s % 2 == 0:
                bn = root - 12 + (7 if s % 8 == 4 else 0)
                add(mus, tri(mtof(bn), st * 1.8, 0.22) * env(int(st * 1.8 * SR), r=0.03), tt)
            if s % 4 == 2 and not countdown:
                add(mus, noise(0.03, 0.08, s) * env(int(0.03 * SR), r=0.02), tt)
            if s % 4 == 0:
                kk = int(0.12 * SR); f = np.linspace(150, 40, kk)
                add(mus, np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35 * np.linspace(1, 0, kk), tt)
            if tt >= LAD0 and s % 2 == 0 and lead[s]:
                add(mus, sq(mtof(lead[s] - 12), st * 1.7, 0.5, 0.035) * env(int(st * 1.7 * SR), r=0.04), tt)
        t += 16 * st; bar += 1
    for i, m in enumerate([72, 76, 79, 84, 79, 84]):
        d = 0.11 if i < 5 else 0.9
        add(mus, sq(mtof(m), d, 0.25, 0.09) * env(int(d * SR), r=0.08 if i < 5 else 0.6), END0 + 0.1 + i * 0.11)
    for m in [48, 55, 60, 64]:
        add(mus, tri(mtof(m), 3.0, 0.08) * env(int(3.0 * SR), a=0.2, r=1.2), END0 + 0.75)
    # hook: typing the safe answer + enter + sad trombone
    for i in range(len(HOOK)):
        add(sfx, sq(1800 + (i % 3) * 150, 0.022, 0.5, 0.10) * env(int(0.022 * SR), r=0.01), HOOK_TS + i * 0.09)
    add(sfx, sq(880, 0.05, 0.5, 0.12) * env(int(0.05 * SR)), HOOK_ENTER)
    tier_sfx(sfx, 1, HOOK_ENTER + 0.05)
    # countdown: clock ticks every half second, beeps on each number
    k = 0
    tt = CD0
    while tt < CD1 - 0.01:
        add(sfx, noise(0.015, 0.12, k) * env(int(0.015 * SR), r=0.01), tt)
        if abs((tt - CD0) % 1.0) < 1e-6:
            add(sfx, sq(mtof(81), 0.09, 0.5, 0.1) * env(int(0.09 * SR), r=0.03), tt)
        tt += 0.5; k += 1
    # TIME! buzzer
    add(sfx, sq(mtof(45), 0.32, 0.5, 0.12) * env(int(0.32 * SR), r=0.1), TIME_T)
    add(sfx, sq(mtof(46), 0.32, 0.5, 0.08) * env(int(0.32 * SR), r=0.1), TIME_T)
    # ladder reveals
    add(sfx, sq(np.linspace(mtof(60), mtof(67), int(0.3 * SR)), 0.3, 0.25, 0.05) * env(int(0.3 * SR), r=0.1), LAD0)
    for tier, name, nn, tr in ROWS[1:]:
        add(sfx, noise(0.18, 0.06, tier) * np.linspace(0, 1, int(0.18 * SR)), tr - 0.15)
        tier_sfx(sfx, tier, tr)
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
