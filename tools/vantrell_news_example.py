import cairocffi as cairo, subprocess, sys, json, math, random

W, H, FPS = 1080, 1920, 30
cfg = json.load(open(sys.argv[1]))
CUES = cfg["cues"]          # start times (s) of scenes 1..6
DUR = cfg["duration"]
OUT = cfg["out"]

BG = (0.965, 0.961, 0.945)
INK = (0.07, 0.07, 0.08)
MUTED = (0.45, 0.45, 0.47)
RED = (0.84, 0.20, 0.17)
CARD = (1, 1, 1)
LINE = (0.86, 0.85, 0.82)

def ease(t):
    t = max(0, min(1, t)); return 1 - (1 - t) ** 3

def font(c, w="Bold", size=60):
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if w == "Bold" else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)

def text(c, s, x, y, size, col=INK, w="Bold", align="center", alpha=1.0):
    font(c, w, size)
    xb, yb, tw, th, xa, ya = c.text_extents(s)
    if align == "center": x = x - tw / 2 - xb
    elif align == "right": x = x - tw - xb
    c.set_source_rgba(*col, alpha); c.move_to(x, y); c.show_text(s)

def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()

def card(c, x, y, w, h, alpha=1):
    rrect(c, x, y, w, h, 28); c.set_source_rgba(*CARD, alpha); c.fill_preserve()
    c.set_source_rgba(*LINE, alpha); c.set_line_width(2); c.stroke()

random.seed(7)
# fake-free path: a stylised intraday drop, not real tick data
pts = []
v = 0.0
for i in range(120):
    v += random.uniform(-0.6, 0.35) - (0.25 if i > 40 else 0)
    pts.append(v)
mn, mx = min(pts), max(pts)

def scene_of(t):
    s = 0
    for i, cu in enumerate(CUES):
        if t >= cu: s = i
    return s, t - CUES[s]

def header(c):
    text(c, "MARKET RECAP · DEC 10, 2026", W / 2, 150, 34, MUTED, "Bold")

def footer(c):
    text(c, "Sources: AP, CNBC", W / 2, H - 110, 28, MUTED, "Regular")

def draw(c, t):
    c.set_source_rgb(*BG); c.paint()
    s, lt = scene_of(t)
    a = ease(lt / 0.35)
    header(c)
    if s == 0:
        text(c, "DOW JONES", W / 2, 520, 64, MUTED)
        n = int(1587 * ease(lt / 1.2))
        text(c, f"−{n:,}", W / 2, 720, 210, RED)
        text(c, "points  (−3.13%)", W / 2, 810, 54, INK, "Regular", alpha=a)
        text(c, "Worst day since Nov 5", W / 2, 900, 48, MUTED, "Regular", alpha=ease((lt - 0.8) / 0.4))
        # chart
        x0, y0, cw, ch = 110, 1040, 860, 520
        card(c, x0 - 30, y0 - 40, cw + 60, ch + 80)
        k = int(len(pts) * ease(lt / 2.0))
        c.set_line_width(7); c.set_source_rgb(*RED)
        for i in range(max(k, 2)):
            px = x0 + cw * i / (len(pts) - 1)
            py = y0 + ch * (1 - (pts[i] - mn) / (mx - mn))
            (c.move_to if i == 0 else c.line_to)(px, py)
        c.stroke()
    elif s == 1:
        text(c, "Not just the Dow", W / 2, 470, 60, INK)
        for i, (name, chg, lvl) in enumerate([("S&P 500", "−2.91%", "7,046.57"), ("NASDAQ", "−3.03%", "23,334.34")]):
            aa = ease((lt - 0.25 * i) / 0.35)
            y = 600 + i * 360 + (1 - aa) * 60
            card(c, 110, y, 860, 300, aa)
            text(c, name, 170, y + 110, 52, MUTED, align="left", alpha=aa)
            text(c, lvl, 170, y + 220, 64, INK, align="left", alpha=aa)
            text(c, chg, 910, y + 220, 96, RED, align="right", alpha=aa)
        text(c, "S&P now 9.9% below its all-time high", W / 2, 1420, 44, MUTED, "Regular", alpha=ease((lt - 0.8) / 0.4))
    elif s == 2:
        text(c, "~95%", W / 2, 560, 200, RED)
        text(c, "of S&P 500 stocks closed red", W / 2, 650, 52, INK, "Regular")
        gx, gy, cell = 190, 780, 70
        lit = int(95 * ease(lt / 1.6))
        for i in range(100):
            r_, cc = divmod(i, 10)
            col = RED if i < lit else (0.80, 0.86, 0.80)
            rrect(c, gx + cc * cell, gy + r_ * cell, cell - 14, cell - 14, 10)
            c.set_source_rgb(*col); c.fill()
    elif s == 3:
        text(c, "Why?", W / 2, 480, 90, INK)
        items = [("01", "Sticky inflation"), ("02", "Fed hiked rates +0.25%"), ("03", "AI funding worries")]
        span = max(0.1, (CUES[4] - CUES[3]) / 3.2)
        for i, (num, lab) in enumerate(items):
            aa = ease((lt - span * i) / 0.3)
            y = 600 + i * 240 + (1 - aa) * 50
            card(c, 110, y, 860, 190, aa)
            text(c, num, 180, y + 120, 56, RED, align="left", alpha=aa)
            text(c, lab, 300, y + 120, 54, INK, align="left", alpha=aa)
    elif s == 4:
        text(c, "Days like this", W / 2, 470, 70, INK)
        text(c, "blow prop accounts", W / 2, 560, 70, RED)
        x0, y0, cw, ch = 130, 720, 820, 640
        card(c, x0 - 40, y0 - 40, cw + 80, ch + 80)
        lim = y0 + ch * 0.78
        c.set_dash([18, 14]); c.set_line_width(4); c.set_source_rgb(*RED)
        c.move_to(x0, lim); c.line_to(x0 + cw, lim); c.stroke(); c.set_dash([])
        text(c, "MAX LOSS", x0 + cw, lim - 18, 30, RED, align="right")
        p = ease(lt / 1.6)
        n = 60; c.set_line_width(7); c.set_source_rgb(*INK)
        for i in range(int(n * p) + 1):
            f = i / n
            yy = y0 + ch * (0.25 + 0.6 * f ** 1.6 + 0.04 * math.sin(f * 18))
            xx = x0 + cw * f
            (c.move_to if i == 0 else c.line_to)(xx, yy)
        c.stroke()
        if p > 0.95:
            text(c, "ACCOUNT BLOWN", W / 2, y0 + ch + 140, 64, RED, alpha=ease((lt - 1.6) / 0.3))
    else:
        text(c, "Know your", W / 2, 760, 96, INK)
        text(c, "max loss", W / 2, 880, 96, RED)
        text(c, "before the open.", W / 2, 1000, 96, INK)
        aa = ease((lt - 0.8) / 0.4)
        rrect(c, W / 2 - 300, 1180, 600, 130, 65); c.set_source_rgba(*INK, aa); c.fill()
        text(c, "vantrell.app", W / 2, 1268, 66, (1, 1, 1), alpha=aa)
    if s < 5: footer(c)

surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(surf)
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
if cfg.get("audio"):
    cmd += ["-i", cfg["audio"], "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-shortest"]
cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT]
ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for f in range(int(DUR * FPS)):
    draw(ctx, f / FPS); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
ff.stdin.close(); ff.wait()
print("done", OUT)
