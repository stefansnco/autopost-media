import cairocffi as cairo, subprocess, sys, json, math

# Vantrell Short 2026-12-13 20:30 - Sunday night "3 numbers" Monday plan (journal promo, demo data only)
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


PLAN = [("1", "Max loss", "$400"), ("2", "Max trades", "4"), ("3", "Losses in a row", "2")]


def plan_card(c, y0, filled, alpha=1.0, hi=-1, lt=9.0):
    # Monday plan card with 3 rows; filled = how many rows have values
    card(c, 110, y0, 860, 700, alpha)
    text(c, "MONDAY PLAN · 50K EVAL", 160, y0 + 80, 32, MUTED, align="left", alpha=alpha)
    for i, (n, lab, val) in enumerate(PLAN):
        y = y0 + 140 + i * 180
        ra = alpha * ease((lt - 0.15 * i) / 0.35)
        if i == hi:
            rrect(c, 140, y, 800, 150, 22); c.set_source_rgba(*SOFT_RED, ra); c.fill()
        c.new_path(); c.arc(205, y + 75, 38, 0, 2 * math.pi); c.set_source_rgba(*(RED if i == hi else INK), ra); c.fill()
        text(c, n, 205, y + 92, 44, (1, 1, 1), alpha=ra)
        text(c, lab, 270, y + 92, 52, INK, align="left", alpha=ra)
        if i < filled:
            text(c, val, 900, y + 96, 66, RED if i == hi else INK, align="right", alpha=ra)
        else:
            c.set_source_rgba(*LINE, ra); c.set_line_width(5)
            c.move_to(760, y + 100); c.line_to(900, y + 100); c.stroke()


def footer(c):
    text(c, "Demo data · illustrative journal UI", W / 2, H - 110, 28, MUTED, "Regular")


def big_number(c, lt, num, label, value, sub):
    a = ease(lt / 0.3)
    c.new_path(); c.arc(W / 2, 470, 90, 0, 2 * math.pi); c.set_source_rgba(*RED, a); c.fill()
    text(c, num, W / 2, 505, 100, (1, 1, 1), alpha=a)
    text(c, label, W / 2, 720, 84, INK, alpha=a)
    b = ease((lt - 0.4) / 0.35)
    sc = 1.2 - 0.2 * b
    c.save(); c.translate(W / 2, 1020); c.scale(sc, sc)
    card(c, -300, -170, 600, 260, b)
    text(c, value, 0, 10, 150, RED, alpha=b)
    c.restore()
    d = ease((lt - 0.9) / 0.35)
    text(c, sub, W / 2, 1300, 50, MUTED, "Regular", alpha=d)


def draw(c, t):
    c.set_source_rgb(*BG); c.paint()
    s, lt = scene_of(t)
    a = ease(lt / 0.3)
    if s == 0:
        text(c, "SUNDAY NIGHT", W / 2, 150, 34, MUTED)
        # clock
        cx, cy, r = W / 2, 620, 210
        c.new_path(); c.arc(cx, cy, r, 0, 2 * math.pi); c.set_source_rgba(*CARD, a); c.fill_preserve()
        c.set_source_rgba(*INK, a); c.set_line_width(10); c.stroke()
        for k in range(12):
            ang = k * math.pi / 6
            c.move_to(cx + math.sin(ang) * (r - 20), cy - math.cos(ang) * (r - 20))
            c.line_to(cx + math.sin(ang) * (r - 45), cy - math.cos(ang) * (r - 45))
            c.set_source_rgba(*INK, a); c.set_line_width(6); c.stroke()
        # hands sweeping toward 6:00
        p = ease(lt / 1.2)
        mang = (1 - p) * -2 * math.pi
        hang = math.pi - (1 - p) * 0.5
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(cx, cy); c.line_to(cx + math.sin(mang) * 160, cy - math.cos(mang) * 160)
        c.set_source_rgba(*INK, a); c.set_line_width(12); c.stroke()
        c.move_to(cx, cy); c.line_to(cx + math.sin(hang) * 110, cy - math.cos(hang) * 110)
        c.set_source_rgba(*RED, a); c.set_line_width(16); c.stroke()
        c.set_line_cap(cairo.LINE_CAP_BUTT)
        c.new_path(); c.arc(cx, cy, 16, 0, 2 * math.pi); c.set_source_rgba(*INK, a); c.fill()
        b = ease((lt - 0.2) / 0.3)
        text(c, "Futures reopen", W / 2, 1040, 104, INK, alpha=b)
        text(c, "tonight.", W / 2, 1160, 104, RED, alpha=b)
        text(c, "Sunday 6:00 PM ET", W / 2, 1270, 46, MUTED, "Regular", alpha=b)
    elif s == 1:
        text(c, "Before your first trade", W / 2, 300, 62, INK, alpha=a)
        text(c, "write down 3 numbers", W / 2, 390, 62, RED, alpha=ease((lt - 0.3) / 0.3))
        b = ease((lt - 0.5) / 0.4)
        plan_card(c, 520 + (1 - b) * 60, 0, b, lt=lt - 0.5)
    elif s == 2:
        big_number(c, lt, "1", "Max loss for Monday", "$400", "Your number. Written before the open.")
    elif s == 3:
        text(c, "Not the firm's limit.", W / 2, 360, 76, INK, alpha=a)
        # firm limit card (struck)
        card(c, 140, 470, 800, 280, a)
        text(c, "Firm daily loss limit", 190, 560, 42, MUTED, "Regular", align="left", alpha=a)
        text(c, "$1,000", 190, 690, 100, MUTED, align="left", alpha=a)
        st = ease((lt - 0.35) / 0.35)
        c.set_source_rgba(*RED, a); c.set_line_width(10)
        c.move_to(180, 655); c.line_to(180 + 360 * st, 655); c.stroke()
        b = ease((lt - 0.75) / 0.35)
        y = 830 + (1 - b) * 50
        card(c, 140, y, 800, 300, b, SOFT_RED)
        rrect(c, 140, y, 800, 300, 28); c.set_source_rgba(*RED, b); c.set_line_width(6); c.stroke()
        text(c, "YOURS", 190, y + 90, 42, RED, align="left", alpha=b)
        text(c, "$400", 190, y + 230, 130, RED, align="left", alpha=b)
        text(c, "Stop here.", 890, y + 220, 50, INK, "Regular", align="right", alpha=b)
        d = ease((lt - 1.2) / 0.3)
        text(c, "Yours.", W / 2, 1330, 100, RED, alpha=d)
    elif s == 4:
        big_number(c, lt, "2", "Max trades", "4", "Trade #5 doesn't exist.")
    elif s == 5:
        big_number(c, lt, "3", "Losses in a row", "2", "Two red trades. Then you stop.")
    elif s == 6:
        text(c, "Put it in your journal", W / 2, 300, 66, INK, alpha=a)
        text(c, "before the open", W / 2, 390, 66, RED, alpha=a)
        b = ease((lt - 0.2) / 0.4)
        plan_card(c, 500 + (1 - b) * 60, 3, b)
        d = ease((lt - 0.8) / 0.3)
        rrect(c, W / 2 - 220, 1260, 440, 110, 55); c.set_source_rgba(*INK, d); c.fill()
        text(c, "Plan saved", W / 2, 1332, 46, (1, 1, 1), alpha=d)
    elif s == 7:
        text(c, "Check it", W / 2, 300, 80, INK, alpha=a)
        text(c, "after the close", W / 2, 400, 80, RED, alpha=a)
        rows = [("Max loss", "$400", "−$260", True), ("Trades", "4", "3", True), ("Losses in a row", "2", "2", True)]
        card(c, 90, 500, 900, 800, a)
        text(c, "PLAN", 640, 580, 30, MUTED, align="right", alpha=a)
        text(c, "ACTUAL", 860, 580, 30, MUTED, align="right", alpha=a)
        for i, (lab, plan, act, ok) in enumerate(rows):
            ra = ease((lt - 0.2 - 0.2 * i) / 0.3)
            y = 620 + i * 150
            c.set_source_rgba(*LINE, a); c.set_line_width(2); c.move_to(130, y); c.line_to(950, y); c.stroke()
            text(c, lab, 130, y + 100, 44, INK, align="left", alpha=a)
            text(c, plan, 640, y + 100, 48, MUTED, align="right", alpha=a)
            text(c, act, 860, y + 100, 48, INK, align="right", alpha=ra)
            c.new_path(); c.arc(920, y + 85, 24, 0, 2 * math.pi); c.set_source_rgba(*GREEN, ra); c.fill()
            c.set_source_rgba(1, 1, 1, ra); c.set_line_width(6)
            c.move_to(908, y + 86); c.line_to(917, y + 96); c.line_to(933, y + 74); c.stroke()
        d = ease((lt - 0.9) / 0.3)
        c.new_path(); rrect(c, 140, 1120, 800, 120, 24); c.set_source_rgba(*SOFT_GREEN, d); c.fill()
        text(c, "Rules kept: 3 / 3", W / 2, 1200, 54, GREEN, alpha=d)
    else:
        text(c, "Know your", W / 2, 760, 96, INK)
        text(c, "max loss", W / 2, 880, 96, RED)
        text(c, "before the open.", W / 2, 1000, 96, INK)
        aa = ease((lt - 2.4) / 0.4)
        rrect(c, W / 2 - 300, 1180, 600, 130, 65); c.set_source_rgba(*INK, aa); c.fill()
        text(c, "vantrell.app", W / 2, 1268, 66, (1, 1, 1), alpha=aa)
        text(c, "Free trading journal for prop traders", W / 2, 1400, 40, MUTED, "Regular", alpha=aa)
    if s not in (0, 8): footer(c)
    if s == 0: text(c, "Educational · not financial advice", W / 2, H - 110, 28, MUTED, "Regular")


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
