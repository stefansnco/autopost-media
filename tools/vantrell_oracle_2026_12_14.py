import cairocffi as cairo, subprocess, sys, json, math, random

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


def pill(c, s, cx, y, size, bg, fg=(1, 1, 1), alpha=1, padx=44, h=None):
    font(c, "Bold", size)
    xb, yb, tw, th, xa, ya = c.text_extents(s)
    h = h or size * 1.9
    rrect(c, cx - tw / 2 - padx, y, tw + 2 * padx, h, h / 2); c.set_source_rgba(*bg, alpha); c.fill()
    text(c, s, cx, y + h / 2 + size * 0.36, size, fg, alpha=alpha)


def scene_of(t):
    s = 0
    for i, cu in enumerate(CUES):
        if t >= cu: s = i
    return s, t - CUES[s]


def header(c):
    text(c, "PRE-MARKET · MONDAY, DEC 14, 2026", W / 2, 150, 34, MUTED, "Bold")


def footer(c):
    text(c, "Sources: AP, Yahoo Finance, Morningstar", W / 2, H - 140, 28, MUTED, "Regular")
    text(c, "Charts are illustrative · Not financial advice", W / 2, H - 98, 26, MUTED, "Regular")


def big_stat(c, lt, label, value, sub, col):
    aa = ease(lt / 0.4)
    text(c, label, W / 2, 520, 64, MUTED)
    y = 600 + (1 - aa) * 60
    card(c, 110, y, 860, 560, aa)
    text(c, value, W / 2, y + 300, 220, col, alpha=aa)
    text(c, sub, W / 2, y + 430, 56, INK, "Regular", alpha=ease((lt - 0.4) / 0.4))


def clock(c, cx, cy, r, prog):
    c.new_path(); c.set_source_rgb(*CARD); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill_preserve()
    c.set_source_rgb(*INK); c.set_line_width(12); c.stroke()
    for i in range(12):
        a = i * math.pi / 6
        c.move_to(cx + math.cos(a) * r * 0.82, cy + math.sin(a) * r * 0.82)
        c.line_to(cx + math.cos(a) * r * 0.92, cy + math.sin(a) * r * 0.92)
        c.set_line_width(6); c.stroke()
    # 4:00 position, minute hand sweeps in
    ah = -math.pi / 2 + (4 / 12) * 2 * math.pi
    am = -math.pi / 2 + 2 * math.pi * (1 - prog)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_width(16); c.move_to(cx, cy); c.line_to(cx + math.cos(ah) * r * 0.5, cy + math.sin(ah) * r * 0.5); c.stroke()
    c.set_source_rgb(*RED); c.set_line_width(10)
    c.move_to(cx, cy); c.line_to(cx + math.cos(am) * r * 0.75, cy + math.sin(am) * r * 0.75); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_BUTT)


def draw(c, t):
    c.set_source_rgb(*BG); c.paint()
    s, lt = scene_of(t)
    header(c)
    if s == 0:
        a = ease(lt / 0.3)
        text(c, "ORACLE", W / 2, 760 + (1 - a) * 40, 200, INK, alpha=a)
        text(c, "reports", W / 2, 900, 110, INK, "Regular", alpha=ease((lt - 0.25) / 0.3))
        text(c, "TONIGHT", W / 2, 1060, 150, RED, alpha=ease((lt - 0.5) / 0.3))
    elif s == 1:
        text(c, "If you trade", W / 2, 640, 80, INK, "Regular")
        aa = ease(lt / 0.35); ab = ease((lt - 0.4) / 0.35)
        card(c, 130, 740, 380, 300, aa); text(c, "ES", 320, 935, 140, INK, alpha=aa)
        card(c, 570, 740, 380, 300, ab); text(c, "NQ", 760, 935, 140, INK, alpha=ab)
        text(c, "this one matters.", W / 2, 1230, 84, RED, alpha=ease((lt - 1.6) / 0.4))
    elif s == 2:
        n = 0.6 * ease(lt / 1.0)
        big_stat(c, lt, "S&P 500 FUTURES", f"+{n:.1f}%", "this morning", GREEN)
    elif s == 3:
        text(c, "After last week:", W / 2, 560, 70, INK)
        aa = ease(lt / 0.4)
        y = 640 + (1 - aa) * 60
        card(c, 110, y, 860, 520, aa)
        text(c, "S&P 500", W / 2, y + 120, 54, MUTED, alpha=aa)
        n = 3.2 * ease(lt / 1.0)
        text(c, f"−{n:.1f}%", W / 2, y + 330, 210, RED, alpha=aa)
        text(c, "week of Dec 7–11", W / 2, y + 440, 50, INK, "Regular", alpha=ease((lt - 0.5) / 0.4))
    elif s == 4:
        aa = ease(lt / 0.4)
        text(c, "OIL (WTI)", W / 2, 520, 64, MUTED)
        y = 600 + (1 - aa) * 60
        card(c, 110, y, 860, 560, aa)
        text(c, "~$78", W / 2, y + 290, 220, INK, alpha=aa)
        text(c, "per barrel", W / 2, y + 380, 50, MUTED, "Regular", alpha=aa)
        text(c, "up ~1%, bouncing", W / 2, y + 470, 60, GREEN, alpha=ease((lt - 1.2) / 0.4))
    elif s == 5:
        text(c, "Oracle =", W / 2, 470, 70, INK, "Regular")
        text(c, "AI bellwether", W / 2, 570, 92, INK)
        clock(c, W / 2, 940, 230, ease(lt / 2.5))
        pill(c, "REPORTS AFTER THE CLOSE", W / 2, 1260, 50, RED, alpha=ease((lt - 2.0) / 0.4))
    elif s == 6:
        text(c, "Futures trade overnight", W / 2, 470, 66, INK)
        text(c, "A gap can skip your stop", W / 2, 560, 66, RED)
        x0, y0, cw, ch = 130, 720, 820, 640
        card(c, x0 - 40, y0 - 40, cw + 80, ch + 80)
        lim = y0 + ch * 0.48
        c.set_dash([18, 14]); c.set_line_width(4); c.set_source_rgb(*RED)
        c.move_to(x0, lim); c.line_to(x0 + cw, lim); c.stroke(); c.set_dash([])
        text(c, "YOUR STOP", x0 + cw, lim - 18, 30, RED, align="right")
        # close line + "4:00 PM" marker
        gx = x0 + cw * 0.5
        c.set_source_rgb(*LINE); c.set_line_width(3); c.move_to(gx, y0); c.line_to(gx, y0 + ch); c.stroke()
        text(c, "CLOSE", gx, y0 + ch - 20, 26, MUTED)
        p1 = ease(lt / 1.4)
        c.set_line_width(7); c.set_source_rgb(*INK)
        n = 40
        for i in range(int(n * p1) + 1):
            f = i / n
            yy = y0 + ch * (0.28 + 0.06 * math.sin(f * 11))
            (c.move_to if i == 0 else c.line_to)(x0 + (gx - x0) * f, yy)
        c.stroke()
        p2 = ease((lt - 1.6) / 1.4)
        if p2 > 0:
            ylo = y0 + ch * 0.78
            for i in range(int(n * p2) + 1):
                f = i / n
                yy = ylo + ch * 0.05 * math.sin(f * 9)
                (c.move_to if i == 0 else c.line_to)(gx + 30 + (x0 + cw - gx - 30) * f, yy)
            c.stroke()
            c.set_dash([10, 10]); c.set_source_rgba(*RED, 0.8); c.set_line_width(4)
            c.move_to(gx, y0 + ch * 0.28); c.line_to(gx + 30, ylo); c.stroke(); c.set_dash([])
            text(c, "GAP", gx + 110, y0 + ch * 0.58, 52, RED)
    elif s == 7:
        text(c, "Holding into", W / 2, 620, 96, INK)
        text(c, "the print?", W / 2, 740, 96, INK)
        pill(c, "SIZE DOWN", W / 2, 900, 70, RED, alpha=ease((lt - 1.3) / 0.3))
        text(c, "or", W / 2, 1150, 60, MUTED, "Regular", alpha=ease((lt - 2.2) / 0.3))
        pill(c, "BE FLAT", W / 2, 1210, 70, INK, alpha=ease((lt - 2.4) / 0.3))
    else:
        text(c, "Know your", W / 2, 760, 96, INK)
        text(c, "max loss", W / 2, 880, 96, RED)
        text(c, "before the open.", W / 2, 1000, 96, INK)
        aa = ease((lt - 2.2) / 0.4)
        rrect(c, W / 2 - 300, 1180, 600, 130, 65); c.set_source_rgba(*INK, aa); c.fill()
        text(c, "vantrell.app", W / 2, 1268, 66, (1, 1, 1), alpha=aa)
        text(c, "Free trading journal for prop traders", W / 2, 1400, 40, MUTED, "Regular", alpha=aa)
    if s < 8: footer(c)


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
