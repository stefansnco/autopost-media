# Vantrell carousel 2026-12-13 — week ahead (Dec 14–18, 2026), dark "market update" style (like the NVDA carousel).
# 1080x1350 slides for Instagram + TikTok photo mode. Facts: Reuters, FXEmpire, TradingKey, Schaeffer's.
import cairocffi as cairo, sys, math, os, random

W, H = 1080, 1350
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
BG = (0.043, 0.043, 0.047); WHITE = (0.95, 0.95, 0.95); GRAY = (0.55, 0.55, 0.57); DIM = (0.33, 0.33, 0.35)
RED = (0.88, 0.29, 0.25); ORANGE = (0.91, 0.47, 0.23); GREEN = (0.36, 0.72, 0.36); PAPER = (0.93, 0.92, 0.89)
GRID = (0.12, 0.12, 0.13)
TILE = [(0.78, 0.25, 0.22), (0.58, 0.18, 0.17), (0.70, 0.22, 0.20), (0.46, 0.14, 0.14), (0.82, 0.28, 0.24)]

def font(c, w, size):
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if w == "Bold" else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)

def text(c, s, x, y, size, col=WHITE, w="Bold", align="left"):
    font(c, w, size)
    xb, yb, tw, th, xa, ya = c.text_extents(s)
    if align == "center": x = x - tw / 2 - xb
    elif align == "right": x = x - tw - xb
    c.set_source_rgb(*col); c.move_to(x, y); c.show_text(s)
    return tw

def rich(c, parts, x, y, size, maxw, lh=1.18):
    """parts: list of (text, color). Word-wrapped, mixed colours."""
    font(c, "Bold", size)
    words = []
    for s, col in parts:
        for wd in s.split(" "):
            if wd: words.append((wd, col))
    space = c.text_extents(" ")[4]
    cx, cy = x, y
    for wd, col in words:
        tw = c.text_extents(wd)[4]
        if cx > x and cx + tw > x + maxw:
            cx, cy = x, cy + size * lh
        c.set_source_rgb(*col); c.move_to(cx, cy); c.show_text(wd)
        cx += tw + space
    return cy

def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()

def counter(c, n, total):
    rrect(c, W - 170, 40, 120, 64, 32); c.set_source_rgb(0.18, 0.18, 0.19); c.fill()
    text(c, f"{n}/{total}", W - 110, 84, 30, WHITE, "Regular", "center")

def logo(c, x, y, s=1.0):
    pts = [(0, 0), (14, 34), (26, 14), (38, 44), (60, -6)]
    c.set_line_width(7 * s); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgb(*ORANGE)
    for i, (px, py) in enumerate(pts):
        (c.move_to if i == 0 else c.line_to)(x + px * s, y + py * s)
    c.stroke()

def sticker(c, cx, cy, w, h, label, size, col=RED, angle=-0.03, seed=1):
    rnd = random.Random(seed)
    c.save(); c.translate(cx, cy); c.rotate(angle)
    x0, y0 = -w / 2, -h / 2
    c.move_to(x0, y0)
    for i in range(1, 21): c.line_to(x0 + w * i / 20, y0 + rnd.uniform(-5, 5))
    for i in range(1, 11): c.line_to(x0 + w + rnd.uniform(-5, 5), y0 + h * i / 10)
    for i in range(1, 21): c.line_to(x0 + w - w * i / 20, y0 + h + rnd.uniform(-5, 5))
    for i in range(1, 10): c.line_to(x0 + rnd.uniform(-5, 5), y0 + h - h * i / 10)
    c.close_path(); c.set_source_rgb(*PAPER); c.fill()
    font(c, "Bold", size); e = c.text_extents(label)
    c.set_source_rgb(*col); c.move_to(-e[2] / 2 - e[0], e[3] / 2 - 4); c.show_text(label)
    c.restore()

def jagged_line(c, x0, y0, x1, y1, seed, amp=26, n=46, spike=None, width=7):
    rnd = random.Random(seed)
    c.set_line_width(width); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgb(*ORANGE)
    pts = []
    for i in range(n + 1):
        f = i / n
        y = y0 + (y1 - y0) * f + (rnd.uniform(-amp, amp) if 0 < i < n else 0)
        if spike and abs(f - spike) < 0.011: y -= 190
        pts.append((x0 + (x1 - x0) * f, y))
    for i, (px, py) in enumerate(pts):
        (c.move_to if i == 0 else c.line_to)(px, py)
    c.stroke()
    return pts

def grid(c, top, bottom):
    c.set_line_width(2); c.set_source_rgb(*GRID)
    y = top
    while y < bottom:
        c.move_to(0, y); c.line_to(W, y); c.stroke(); y += 130

def base(c, n, total):
    c.set_source_rgb(*BG); c.paint()
    pass

def overlay(c, n, total):
    counter(c, n, total)
    logo(c, W - 140, H - 105, 1.2)

DAYS = ["MON 14", "TUE 15", "WED 16", "THU 17", "FRI 18"]
SHORT = ["ORCL", "PPI", "RETAIL", "MU · NKE", "OPEX"]

def slide_cover(c):
    # heatmap-style week: five red tiles of different sizes
    tiles = [(0, 0, 400, 540), (400, 0, 340, 300), (740, 0, 340, 300), (400, 300, 360, 240), (760, 300, 320, 240)]
    order = [0, 1, 2, 3, 4]
    for k, (x, y, w, h) in enumerate(tiles):
        c.rectangle(x + 2, y + 2, w - 4, h - 4); c.set_source_rgb(*TILE[k]); c.fill()
        i = order[k]
        big = 64 if w >= 360 else 56
        y = y + (35 if y == 0 and x > 0 else 0)
        text(c, SHORT[i], x + w / 2, y + h / 2 - 6, big, WHITE, "Bold", "center")
        text(c, DAYS[i], x + w / 2, y + h / 2 + 52, 34, (1, 0.85, 0.83), "Bold", "center")
    jagged_line(c, -10, 260, W + 10, 610, seed=7, amp=28, spike=0.74)
    text(c, "WEEK AHEAD", 90, 830, 40, RED)
    rich(c, [("5 days.", WHITE), ("5 landmines.", RED), ("Here's your week.", GRAY)], 90, 920, 76, 900)
    text(c, "Dec 14–18, 2026 · Swipe →", 90, 1270, 28, DIM, "Regular")

EVENTS = [
    ("MONDAY · DEC 14", "AFTER THE CLOSE", [("Oracle", RED), ("reports earnings.", WHITE), ("Cloud and AI spending in focus.", GRAY)]),
    ("TUESDAY · DEC 15", "8:30 AM ET", [("Producer prices (PPI)", RED), ("for November.", WHITE), ("Wholesale inflation check.", GRAY)]),
    ("WEDNESDAY · DEC 16", "8:30 AM ET", [("Retail sales", RED), ("for November.", WHITE), ("How hard is the consumer spending?", GRAY)]),
    ("THURSDAY · DEC 17", "AFTER THE CLOSE", [("Micron and Nike", RED), ("report earnings.", WHITE), ("AI chips meet the consumer.", GRAY)]),
    ("FRIDAY · DEC 18", "QUARTERLY OPEX", [("Triple witching.", RED), ("Options and futures expire.", WHITE), ("Expect heavy volume.", GRAY)]),
]

def slide_event(c, i):
    label, stamp, parts = EVENTS[i]
    grid(c, 160, 700)
    # week row, active day lit
    bw, gap, x0 = 186, 12, 45
    for k in range(5):
        x = x0 + k * (bw + gap)
        rrect(c, x, 170, bw, 120, 18)
        c.set_source_rgb(*(RED if k == i else (0.13, 0.13, 0.14))); c.fill()
        d, n = DAYS[k].split(" ")
        text(c, d, x + bw / 2, 215, 28, WHITE if k == i else GRAY, "Bold", "center")
        text(c, n, x + bw / 2, 268, 44, WHITE if k == i else (0.75, 0.75, 0.77), "Bold", "center")
    # line walking down to this day
    pts = jagged_line(c, -10, 380, W + 10, 640, seed=20 + i, amp=24, spike=0.55 if i in (1, 3) else None)
    hx = x0 + i * (bw + gap) + bw / 2
    px, py = min(pts, key=lambda p: abs(p[0] - hx))
    c.set_source_rgb(*RED); c.arc(px, py, 16, 0, 2 * math.pi); c.fill()
    sticker(c, 760 if i < 3 else 330, 470, 460, 130, stamp, 58 if len(stamp) < 11 else 46, RED, -0.03 if i % 2 == 0 else 0.03, seed=i)
    text(c, label, 90, 830, 40, RED)
    rich(c, parts, 90, 920, 76, 900)

def slide_spx(c):
    grid(c, 150, 760)
    text(c, "Oct. 6 record", 45, 205, 48, GREEN)
    pts = jagged_line(c, 40, 330, 980, 690, seed=3, amp=22, n=40, spike=0.68)
    hx, hy = pts[2]
    c.set_source_rgb(*GREEN); c.arc(pts[2][0], pts[2][1], 16, 0, 2 * math.pi); c.fill()
    c.set_source_rgb(*RED); c.arc(pts[-1][0], pts[-1][1], 16, 0, 2 * math.pi); c.fill()
    text(c, "Now", 960, 770, 46, RED, "Bold", "right")
    sticker(c, 740, 330, 600, 150, "NEARLY −10%", 68, RED, -0.04, seed=11)
    text(c, "S&P 500", 90, 870, 40, RED)
    rich(c, [("Still nearly", WHITE), ("10% below", RED), ("its Oct 6 record.", WHITE), ("Volatility isn't done.", GRAY)], 90, 960, 76, 900)
    text(c, "Line is an illustration · Source: Reuters", 90, 1270, 28, DIM, "Regular")

def slide_cta(c):
    jagged_line(c, -10, 200, W + 10, 560, seed=9, amp=30, spike=0.8)
    sticker(c, 540, 380, 560, 150, "vantrell.app", 82, (0.07, 0.07, 0.08), 0.02, seed=5)
    text(c, "BEFORE MONDAY", 90, 760, 40, RED)
    rich(c, [("Mark every release.", GRAY), ("Know your", WHITE), ("max loss", RED), ("before the open.", WHITE)], 90, 850, 80, 900)
    text(c, "Free trading journal for prop traders", 90, 1170, 34, GRAY, "Regular")
    text(c, "Sources: Reuters, FXEmpire, TradingKey · Not financial advice", 90, 1232, 26, DIM, "Regular")

slides = [slide_cover] + [lambda c, i=i: slide_event(c, i) for i in range(5)] + [slide_spx, slide_cta]
os.makedirs(OUT, exist_ok=True)
for n, fn in enumerate(slides, 1):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    base(ctx, n, len(slides)); fn(ctx); overlay(ctx, n, len(slides))
    surf.write_to_png(os.path.join(OUT, f"Vantrell week ahead dark {n:02d}.png"))
print("done", len(slides))
