"""RareBull stats reel 2026-12-16: "Guess the #1 answer" board, then the rarest answers.
Reuses the pixel world/font/bull/audio helpers from rarebull_gameplay.py.
Usage: python3 rarebull_stats_2026_12_16.py out.mp4   (PREVIEW=1.0,5.0 for PNG frames)
Data (Day 15, prompt 1/8 "Name a Korean company", final answers from Supabase):
70 players; SK Hynix 12 (tier 2), Samsung 9 (tier 1), Kia 6 (tier 1), Hyundai 5 (tier 1);
rarest: CJ Olive Young 2 (tier 4), Lotteria 1 (tier 4), Seoul Milk 1 (tier 5).
"""
import sys, os, math, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_argv = sys.argv; sys.argv = [sys.argv[0]]
import rarebull_gameplay as rg
sys.argv = _argv
rg.GM['#'] = np.array([[c == '#' for c in r] for r in [" # # ", " # # ", "#####", " # # ", "#####", " # # ", " # # "]], bool)
from rarebull_gameplay import (LW, LH, S, FPS, SR, put, blend, text, text_w, draw_bull, draw_world,
                               draw_ticker, draw_meter, draw_stamp, confetti, TIERS, GROUND,
                               env, sq, tri, noise, mtof, add, write_wav)

OUT = sys.argv[1] if len(sys.argv) > 1 else "rarebull_stats.mp4"
DUR = 18.0
NF = int(DUR * FPS)

DAY, PNUM, PLAYERS = 15, 1, 70
PROMPT = ["NAME A KOREAN", "COMPANY"]
GUESS_TS = 0.9                     # "SAMSUNG?" typed in as the tempting guess
CD0, CD1 = 2.2, 5.2                # countdown 3-2-1
LAD0 = CD1 + 0.35                  # board appears
# board rows (rank, answer, players, tier, reveal time), revealed #4 -> #1
BOARD = [(4, "HYUNDAI", 5, 1, 5.75),
         (3, "KIA", 6, 1, 6.45),
         (2, "SAMSUNG", 9, 1, 7.15),
         (1, "SK HYNIX", 12, 2, 8.15)]
BUT0 = 9.9                         # "BUT..." flash
RARE0 = BUT0 + 0.3
RARE = [(4, "CJ OLIVE YOUNG", 2, RARE0 + 0.2),
        (4, "LOTTERIA", 1, RARE0 + 1.15),
        (5, "SEOUL MILK", 1, RARE0 + 2.2)]
CTA0 = 13.9
END0 = 15.1

EV = [(r[4], TIERS[r[3]][1], r[3]) for r in BOARD] + [(r[3], TIERS[r[0]][1], r[0]) for r in RARE]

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

CAPS = [(0.0, CD0, ["WE ASKED %d PLAYERS" % PLAYERS, "GUESS THE #1 ANSWER"]),
        (CD0, CD1, ["PAUSE AND", "LOCK IN YOUR GUESS"]),
        (LAD0, BOARD[3][4], ["THE TOP 4", "ANSWERS WERE..."]),
        (BOARD[3][4], BUT0, ["NOT SAMSUNG!", "SK HYNIX TOOK #1"]),
        (RARE0, RARE[2][3], ["THE RAREST", "CORRECT ANSWERS"]),
        (RARE[2][3], CTA0, ["ONLY 1 SAID IT", "BLACK SWAN +100"]),
        (CTA0, END0, ["DID YOU GUESS IT?", "TELL US BELOW"])]

def caption(img, t):
    for a, b, lines in CAPS:
        if a <= t < b:
            for i, ln in enumerate(lines):
                col = (255, 210, 70) if i == 1 else (255, 255, 255)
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

def question_panel(img, t):
    y0 = 112
    frame_box(img, y0, 104)
    text(img, "PROMPT %d/8" % PNUM, 18, y0 + 7, 1, (255, 190, 60))
    text(img, "DAY %d" % DAY, LW - 18, y0 + 7, 1, (150, 150, 170), align='r')
    text(img, PROMPT[0], LW // 2, y0 + 20, 2, (255, 255, 255), align='c')
    text(img, PROMPT[1], LW // 2, y0 + 38, 3, (255, 255, 255), align='c', shadow=(0, 60, 20))
    put(img, 20, y0 + 68, LW - 40, 24, (2, 8, 4))
    put(img, 20, y0 + 68, LW - 40, 1, (44, 120, 60)); put(img, 20, y0 + 91, LW - 40, 1, (44, 120, 60))
    k = int((t - GUESS_TS) / 0.08) + 1 if t >= GUESS_TS else 0
    typed = "SAMSUNG?"[:max(0, min(8, k))]
    w = text(img, "> " + typed, 26, y0 + 74, 2, (90, 255, 130))
    if int(t * 4) % 2 == 0:
        put(img, 26 + w + 3, y0 + 74, 10, 14, (90, 255, 130))
    if t >= CD0:
        rem = CD1 - t
        n = int(math.ceil(rem))
        frac = rem - (n - 1)
        sc = 9 if frac > 0.85 else 8
        col = (255, 210, 70) if n > 1 else (255, 90, 70)
        text(img, str(max(1, n)), LW // 2, 238 - (sc - 8) * 3, sc, col, align='c', outline=(0, 0, 0))
        bw = int((LW - 60) * max(0, rem) / (CD1 - CD0))
        put(img, 30, 222, LW - 60, 6, (30, 30, 40))
        put(img, 30, 222, bw, 6, col)

def board_panel(img, t):
    y0, rh = 112, 34
    frame_box(img, y0, 26 + rh * 4 + 6, (255, 210, 70) if 0 <= t - BOARD[3][4] < 0.15 else (44, 200, 92))
    text(img, "TOP ANSWERS - %d PLAYERS" % PLAYERS, LW // 2, y0 + 8, 1, (255, 190, 60), align='c')
    mx = BOARD[3][2]
    for rank, name, n, tier, tr in BOARD:
        ry = y0 + 22 + (rank - 1) * rh          # #1 on top
        top = rank == 1
        put(img, 16, ry, LW - 32, rh - 4, (40, 34, 8) if top else (16, 30, 22))
        put(img, 16, ry, 22, rh - 4, (255, 190, 60) if top else (44, 120, 60))
        text(img, str(rank), 27, ry + 9, 2, (10, 10, 10), align='c')
        if t < tr:
            text(img, "? ? ? ? ?", LW // 2 + 14, ry + 9, 2, (70, 90, 80), align='c')
            continue
        u = t - tr
        drop = int((1 - ease(u / 0.2)) * 12)
        text(img, name, 46, ry + 4 - drop, 2, (255, 230, 120) if top else (255, 255, 255), shadow=(0, 0, 0))
        bw = int((LW - 120) * n / mx * ease(u / 0.4))
        put(img, 46, ry + 22, max(2, bw), 5, TIERS[tier][2])
        text(img, "%d" % round(n * ease(u / 0.4)), 46 + bw + 5, ry + 21, 1, (230, 230, 240))
        if u > 0.3:
            put(img, LW - 58, ry + 4, 38, 15, TIERS[tier][2])
            text(img, "+%d" % TIERS[tier][1], LW - 39, ry + 8, 1, (255, 255, 255), align='c')
        if u < 0.12:
            blend(img, 16, ry, LW - 32, rh - 4, (255, 255, 255), 0.6 * (1 - u / 0.12))
    if t >= BOARD[3][4] + 0.5:
        text(img, "SAMSUNG ONLY #2", LW // 2, y0 + 26 + rh * 4 - 4, 1, (200, 200, 210), align='c')

def rare_panel(img, t, feet):
    y0, rh = 112, 40
    frame_box(img, y0, 26 + rh * 3 + 4)
    text(img, "RAREST CORRECT ANSWERS", LW // 2, y0 + 8, 1, (255, 190, 60), align='c')
    for i, (tier, name, n, tr) in enumerate(RARE):
        ry = y0 + 22 + i * rh
        name_t, pts, col = TIERS[tier]
        dark = tuple(int(c * 0.35) for c in col)
        put(img, 16, ry, LW - 32, rh - 4, dark)
        put(img, 16, ry, 4, rh - 4, col)
        if t < tr:
            text(img, "?????", LW // 2, ry + 12, 2, (70, 80, 90), align='c')
            continue
        u = t - tr
        drop = int((1 - ease(u / 0.2)) * 14)
        text(img, name_t, 26, ry + 4, 1, col)
        text(img, "+%d" % pts, LW - 22, ry + 4, 1, (255, 255, 255), align='r')
        text(img, name, 26, ry + 16 - drop, 2, (255, 255, 255), shadow=(0, 0, 0))
        if u > 0.25:
            txt = "%d SAID IT" % n if n > 1 else "ONLY 1!"
            text(img, txt, LW - 54, ry + 4, 1, (200, 200, 210) if n > 1 else (255, 210, 70), align='r')
        if u < 0.12:
            blend(img, 16, ry, LW - 32, rh - 4, (255, 255, 255), 0.6 * (1 - u / 0.12))
    if t >= CTA0 - 0.4:
        text(img, "RARER ANSWER = MORE POINTS", LW // 2, y0 + 26 + rh * 3 - 9, 1, (150, 220, 160), align='c')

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
        text(img, "BE THE ONLY ONE", LW // 2, 106, 2, (255, 255, 255), align='c', outline=(0, 0, 0))
        text(img, "WHO SAID IT", LW // 2, 125, 2, (200, 150, 255), align='c', outline=(0, 0, 0))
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
    cam = max(0, alt - 25)
    h, sqh = hop_at(t)
    draw_world(img, cam, t, alt)
    feet = GROUND - (alt - cam) - h
    shades = t >= RARE[2][3]
    draw_bull(img, 136, feet + 1, 3, shades=shades, squash=sqh)
    draw_meter(img, score)
    if t < CD1:
        question_panel(img, t)
    elif LAD0 <= t < BUT0:
        board_panel(img, t)
    elif t >= RARE0:
        rare_panel(img, t, feet)
    for te, d, tier in EV:
        a = t - te
        if 0 <= a < 0.8:
            text(img, "+%d" % d, 172, int(feet) - 36 - int(a * 24), 2, TIERS[tier][2], outline=(0, 0, 0))
        if tier >= 4:
            confetti(img, te, t, 136, feet - 20, 60 if tier == 5 else 26, int(te * 10))
    header(img, score)
    caption(img, t)
    draw_ticker(img, t)
    if CD1 <= t < LAD0:
        blend(img, 0, 0, LW, LH, (0, 0, 0), 0.55)
        text(img, "TIME!", LW // 2, 196, 5, (255, 90, 70), align='c', outline=(0, 0, 0))
    if BUT0 <= t < RARE0:
        blend(img, 0, 0, LW, LH, (0, 0, 0), 0.6)
        text(img, "BUT...", LW // 2, 200, 4, (255, 255, 255), align='c', outline=(0, 0, 0))
    hits = [(BOARD[3][4], 3)] + [(te, 3) for te, d, tier in EV if tier == 5]
    for te, amp in hits:
        if 0 <= t - te < 0.35:
            img = np.roll(img, int(round(math.sin((t - te) * 90) * amp)), axis=1)
            if t - te < 0.06: img = np.clip(img.astype(int) + 90, 0, 255).astype(np.uint8)
    return img

# ---------------------------------------------------------------- audio
def tier_sfx(sfx, tier, te):
    if tier == 1:
        d = 0.08
        add(sfx, sq(mtof(72), d, 0.5, 0.09) * env(int(d * SR), r=0.03), te)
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
    bpm = 132; st = 60 / bpm / 4
    prog = [(57, [0, 3, 7, 12]), (53, [0, 4, 7, 12]), (48, [0, 4, 7, 12]), (55, [0, 4, 7, 11])]
    lead = [76, 0, 79, 81, 79, 0, 76, 74, 76, 0, 72, 74, 76, 0, 79, 0]
    t = 0.0; bar = 0
    while t < END0:
        root, chord = prog[bar % 4]
        for s in range(16):
            tt = t + s * st
            if tt >= END0: break
            countdown = CD0 <= tt < CD1
            if CD1 - 0.05 <= tt < LAD0 or BUT0 - 0.05 <= tt < RARE0: continue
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
            if tt >= RARE0 and s % 2 == 0 and lead[s]:
                add(mus, sq(mtof(lead[s] - 12), st * 1.7, 0.5, 0.035) * env(int(st * 1.7 * SR), r=0.04), tt)
        t += 16 * st; bar += 1
    for i, m in enumerate([72, 76, 79, 84, 79, 84]):
        d = 0.11 if i < 5 else 0.9
        add(mus, sq(mtof(m), d, 0.25, 0.09) * env(int(d * SR), r=0.08 if i < 5 else 0.6), END0 + 0.1 + i * 0.11)
    for m in [48, 55, 60, 64]:
        add(mus, tri(mtof(m), 3.0, 0.08) * env(int(3.0 * SR), a=0.2, r=1.2), END0 + 0.75)
    # typing "SAMSUNG?"
    for i in range(8):
        add(sfx, sq(1800 + (i % 3) * 150, 0.022, 0.5, 0.10) * env(int(0.022 * SR), r=0.01), GUESS_TS + i * 0.08)
    # countdown ticks + beeps
    k = 0; tt = CD0
    while tt < CD1 - 0.01:
        add(sfx, noise(0.015, 0.12, k) * env(int(0.015 * SR), r=0.01), tt)
        if abs((tt - CD0) % 1.0) < 1e-6:
            add(sfx, sq(mtof(81), 0.09, 0.5, 0.1) * env(int(0.09 * SR), r=0.03), tt)
        tt += 0.5; k += 1
    add(sfx, sq(mtof(45), 0.32, 0.5, 0.12) * env(int(0.32 * SR), r=0.1), CD1)
    add(sfx, sq(mtof(46), 0.32, 0.5, 0.08) * env(int(0.32 * SR), r=0.1), CD1)
    # board reveals: rising blips, big fanfare on #1
    for i, (rank, name, nn, tier, tr) in enumerate(BOARD):
        add(sfx, noise(0.12, 0.05, rank) * np.linspace(0, 1, int(0.12 * SR)), tr - 0.1)
        if rank > 1:
            d = 0.18; f = np.linspace(mtof(60 + i * 4), mtof(67 + i * 4), int(d * SR))
            add(sfx, sq(f, d, 0.25, 0.07) * env(int(d * SR), r=0.05), tr)
        else:
            for kk, m in enumerate([67, 72, 76, 79, 84]):
                add(sfx, sq(mtof(m), 0.09, 0.25, 0.11) * env(int(0.09 * SR), r=0.03), tr + kk * 0.07)
            add(sfx, noise(0.3, 0.08, 7) * np.linspace(1, 0, int(0.3 * SR)) ** 2, tr)
    # BUT... hit
    add(sfx, sq(mtof(43), 0.3, 0.5, 0.12) * env(int(0.3 * SR), r=0.2), BUT0)
    add(sfx, noise(0.25, 0.1, 5) * np.linspace(1, 0, int(0.25 * SR)), BUT0)
    for tier, name, nn, tr in RARE:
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
