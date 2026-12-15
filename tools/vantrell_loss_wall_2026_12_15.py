import cairocffi as cairo, subprocess, sys, json, math

# Vantrell Short 2026-12-15 20:30 - journal promo: retail sales tomorrow, see the loss wall coming (demo data only)
W, H, FPS = 1080, 1920, 30
cfg = json.load(open(sys.argv[1]))
CUES = cfg["cues"]
DUR = cfg["duration"]
OUT = cfg["out"]

BG = (0.965, 0.961, 0.945)
INK = (0.07, 0.07, 0.08)
MUTED = (0.45, 0.45, 0.47)
RED = (0.84, 0.20, 0.17)
GREEN = (0.13, 0.55, 0.33)
CARD = (1, 1, 1)
LINE = (0.86, 0.85, 0.82)
SOFT_RED = (0.99, 0.92, 0.91)
SOFT_GREEN = (0.90, 0.96, 0.92)
WHITE = (1, 1, 1)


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
    return tw


def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()


def card(c, x, y, w, h, alpha=1, fill=CARD, r=28):
    c.new_path(); rrect(c, x, y, w, h, r); c.set_source_rgba(*fill, alpha); c.fill_preserve()
    c.set_source_rgba(*LINE, alpha); c.set_line_width(2); c.stroke()


def scene_of(t):
    s = 0
    for i, cu in enumerate(CUES):
        if t >= cu: s = i
    return s, t - CUES[s]


def footer(c, s):
    text(c, s, W / 2, H - 110, 28, MUTED, "Regular")


# deterministic "volatile" candles
CANDLES = []
p = 0.0
seed = 7
for i in range(14):
    seed = (seed * 1103515245 + 12345) % (2 ** 31)
    r = (seed / 2 ** 31 - 0.5)
    mv = r * (3.2 if i > 6 else 1.0)
    if i == 9: mv = -2.6
    if i == 10: mv = 2.1
    if i == 11: mv = -1.9
    o, cl = p, p + mv
    hi = max(o, cl) + abs(mv) * 0.35 + 0.15
    lo = min(o, cl) - abs(mv) * 0.35 - 0.15
    CANDLES.append((o, cl, hi, lo)); p = cl


def draw_candles(c, x0, y0, w, h, n_vis, alpha=1.0):
    vals = [v for cd in CANDLES for v in cd[2:]]
    mx, mn = max(vals), min(vals)
    sy = lambda v: y0 + h - (v - mn) / (mx - mn) * h
    cw = w / len(CANDLES)
    for i, (o, cl, hi, lo) in enumerate(CANDLES):
        if i >= n_vis: break
        col = GREEN if cl >= o else RED
        x = x0 + i * cw + cw / 2
        c.set_source_rgba(*col, alpha); c.set_line_width(5)
        c.move_to(x, sy(hi)); c.line_to(x, sy(lo)); c.stroke()
        top, bot = sy(max(o, cl)), sy(min(o, cl))
        c.rectangle(x - cw * 0.32, top, cw * 0.64, max(6, bot - top)); c.fill()


TRADES = [("09:31", "NQ", "Long", "+$120", GREEN), ("09:44", "NQ", "Short", "−$180", RED), ("10:02", "ES", "Long", "−$220", RED)]


def trade_log(c, y0, lt, alpha=1.0, shown=3, total=True):
    card(c, 90, y0, 900, 640, alpha)
    text(c, "TODAY · 50K EVAL", 140, y0 + 75, 32, MUTED, align="left", alpha=alpha)
    for i, (tm, sym, side, pnl, col) in enumerate(TRADES):
        if i >= shown: break
        ra = alpha * ease((lt - 0.35 * i) / 0.3)
        y = y0 + 110 + i * 130
        c.set_source_rgba(*LINE, ra); c.set_line_width(2); c.move_to(130, y); c.line_to(950, y); c.stroke()
        text(c, tm, 140, y + 85, 40, MUTED, "Regular", align="left", alpha=ra)
        text(c, sym, 320, y + 85, 46, INK, align="left", alpha=ra)
        rrect(c, 440, y + 38, 150, 64, 32); c.set_source_rgba(*(SOFT_GREEN if side == "Long" else SOFT_RED), ra); c.fill()
        text(c, side, 515, y + 83, 34, GREEN if side == "Long" else RED, alpha=ra)
        text(c, pnl, 940, y + 87, 52, col, align="right", alpha=ra)
    if total:
        ta = alpha * ease((lt - 1.1) / 0.3)
        y = y0 + 110 + 3 * 130
        c.set_source_rgba(*INK, ta); c.set_line_width(3); c.move_to(130, y); c.line_to(950, y); c.stroke()
        text(c, "Day P&L", 140, y + 90, 46, INK, align="left", alpha=ta)
        text(c, "−$280", 940, y + 92, 60, RED, align="right", alpha=ta)


def meter(c, y0, frac, alpha=1.0, hit=False):
    # horizontal bar from 0 to −$400 limit (wall on the right)
    x0, w, h = 120, 840, 110
    rrect(c, x0, y0, w, h, 55); c.set_source_rgba(*LINE, alpha); c.fill()
    fw = max(h, w * min(frac, 1))
    rrect(c, x0, y0, fw, h, 55); c.set_source_rgba(*RED, alpha); c.fill()
    # wall
    c.set_source_rgba(*INK, alpha); c.rectangle(x0 + w - 6, y0 - 40, 14, h + 80); c.fill()
    text(c, "$0", x0, y0 + h + 70, 38, MUTED, "Regular", align="left", alpha=alpha)
    text(c, "−$400 limit", x0 + w + 8, y0 + h + 70, 38, INK, align="right", alpha=alpha)


def draw(c, t):
    c.set_source_rgb(*BG); c.paint()
    s, lt = scene_of(t)
    a = ease(lt / 0.3)
    if s == 0:
        text(c, "TOMORROW · WEDNESDAY", W / 2, 260, 36, MUTED)
        b = ease(lt / 0.35)
        text(c, "Retail sales", W / 2, 470, 120, INK, alpha=b)
        d = ease((lt - 0.8) / 0.3)
        sc = 1.25 - 0.25 * d
        c.save(); c.translate(W / 2, 760); c.scale(sc, sc)
        rrect(c, -330, -130, 660, 220, 40); c.set_source_rgba(*RED, d); c.fill()
        text(c, "8:30 AM ET", 0, 20, 110, WHITE, alpha=d)
        c.restore()
        e = ease((lt - 1.5) / 0.4)
        text(c, "November U.S. retail sales report", W / 2, 1010, 44, MUTED, "Regular", alpha=e)
        footer(c, "Source: AP · Educational, not financial advice")
    elif s == 1:
        n = int(min(len(CANDLES), 2 + lt / 2.4 * len(CANDLES)))
        card(c, 90, 330, 900, 760, a)
        text(c, "NQ · 1 MIN", 140, 405, 32, MUTED, align="left", alpha=a)
        draw_candles(c, 130, 450, 820, 590, n, a)
        text(c, "Fast candles.", W / 2, 1260, 100, INK, alpha=a)
        b = ease((lt - 1.3) / 0.3)
        text(c, "Fast losses.", W / 2, 1390, 100, RED, alpha=b)
        footer(c, "Illustrative chart")
    elif s == 2:
        text(c, "How a journal", W / 2, 760, 104, INK, alpha=a)
        b = ease((lt - 0.4) / 0.3)
        text(c, "saves your account", W / 2, 890, 90, RED, alpha=b)
        # little journal icon
        d = ease((lt - 0.2) / 0.4)
        card(c, W / 2 - 110, 400 + (1 - d) * 40, 220, 270, d, r=22)
        for k in range(4):
            c.set_source_rgba(*(RED if k == 0 else LINE), d); c.set_line_width(12)
            c.move_to(W / 2 - 65, 470 + k * 55 + (1 - d) * 40); c.line_to(W / 2 + 65 - (40 if k == 3 else 0), 470 + k * 55 + (1 - d) * 40); c.stroke()
    elif s == 3:
        text(c, "BEFORE THE OPEN", W / 2, 300, 40, MUTED, alpha=a)
        text(c, "Write your max loss", W / 2, 410, 76, INK, alpha=a)
        b = ease((lt - 0.4) / 0.4)
        y = 560 + (1 - b) * 60
        card(c, 140, y, 800, 560, b, SOFT_RED)
        rrect(c, 140, y, 800, 560, 28); c.set_source_rgba(*RED, b); c.set_line_width(6); c.stroke()
        text(c, "MAX LOSS TODAY", 200, y + 110, 40, RED, align="left", alpha=b)
        d = ease((lt - 2.9) / 0.35)
        sc = 1.2 - 0.2 * d
        c.save(); c.translate(W / 2, y + 330); c.scale(sc, sc)
        text(c, "$400", 0, 0, 210, RED, alpha=d)
        c.restore()
        e = ease((lt - 3.9) / 0.3)
        text(c, "on a $50K eval", W / 2, y + 470, 54, INK, "Regular", alpha=e)
        footer(c, "Demo data · illustrative journal UI")
    elif s == 4:
        text(c, "Log every trade", W / 2, 300, 84, INK, alpha=a)
        text(c, "as you take it", W / 2, 400, 70, RED, alpha=ease((lt - 0.3) / 0.3))
        b = ease((lt - 0.2) / 0.4)
        trade_log(c, 520 + (1 - b) * 60, lt - 0.3, b, total=False)
        footer(c, "Demo data · illustrative journal UI")
    elif s == 5:
        text(c, "Your day vs. your limit", W / 2, 260, 68, INK, alpha=a)
        trade_log(c, 360, 9, a, total=True)
        b = ease((lt - 0.4) / 0.4)
        prog = ease((lt - 0.6) / 1.4) * 0.70
        meter(c, 1150, prog, b)
        d = ease((lt - 2.5) / 0.35)
        rrect(c, W / 2 - 300, 1400, 600, 120, 60); c.set_source_rgba(*INK, d); c.fill()
        text(c, "$120 left", W / 2, 1482, 60, WHITE, alpha=d)
        footer(c, "Demo data · illustrative journal UI")
    elif s == 6:
        text(c, "Hit the limit?", W / 2, 360, 96, INK, alpha=a)
        b = ease((lt - 0.3) / 0.4)
        meter(c, 560, 0.70 + 0.30 * b, a, hit=True)
        d = ease((lt - 1.0) / 0.4)
        card(c, 140, 880, 800, 420, d)
        # lock icon
        cx, cy = W / 2, 1010
        c.set_source_rgba(*RED, d); c.set_line_width(16)
        c.new_path(); c.arc(cx, cy - 10, 48, math.pi, 2 * math.pi); c.stroke()
        rrect(c, cx - 75, cy - 10, 150, 110, 18); c.set_source_rgba(*RED, d); c.fill()
        text(c, "Close the platform.", W / 2, 1210, 62, INK, alpha=d)
        e = ease((lt - 2.2) / 0.3)
        text(c, "Done for the day.", W / 2, 1450, 90, RED, alpha=e)
        footer(c, "Demo data · illustrative journal UI")
    else:
        text(c, "Know your", W / 2, 760, 96, INK)
        text(c, "max loss", W / 2, 880, 96, RED)
        text(c, "before the open.", W / 2, 1000, 96, INK)
        aa = ease((lt - 2.5) / 0.35)
        rrect(c, W / 2 - 300, 1180, 600, 130, 65); c.set_source_rgba(*INK, aa); c.fill()
        text(c, "vantrell.app", W / 2, 1268, 66, WHITE, alpha=aa)
        text(c, "Free trading journal for prop traders", W / 2, 1400, 40, MUTED, "Regular", alpha=aa)


surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(surf)
if cfg.get("frames"):
    for ft in cfg["frames"]:
        draw(ctx, ft); surf.flush(); surf.write_to_png(f"{cfg['frames_dir']}/f_{ft:05.2f}.png")
    sys.exit(0)
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT]
ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for f in range(int(DUR * FPS)):
    draw(ctx, f / FPS); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
ff.stdin.close(); ff.wait()
print("done", OUT)
