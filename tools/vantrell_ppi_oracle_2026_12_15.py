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
    text(c, "TUESDAY, DEC 15, 2026 · PRE-MARKET", W / 2, 150, 34, MUTED, "Bold")


def footer(c):
    text(c, "Sources: BLS, CNBC, Oracle Q2 FY27 release (SEC)", W / 2, H - 140, 28, MUTED, "Regular")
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


def arrow(c, cx, cy, size, up, col, alpha=1):
    c.set_source_rgba(*col, alpha)
    s = size
    if up:
        c.move_to(cx, cy - s); c.line_to(cx + s * 0.8, cy); c.line_to(cx + s * 0.3, cy); c.line_to(cx + s * 0.3, cy + s)
        c.line_to(cx - s * 0.3, cy + s); c.line_to(cx - s * 0.3, cy); c.line_to(cx - s * 0.8, cy)
    else:
        c.move_to(cx, cy + s); c.line_to(cx + s * 0.8, cy); c.line_to(cx + s * 0.3, cy); c.line_to(cx + s * 0.3, cy - s)
        c.line_to(cx - s * 0.3, cy - s); c.line_to(cx - s * 0.3, cy); c.line_to(cx - s * 0.8, cy)
    c.close_path(); c.fill()


def draw(c, t):
    c.set_source_rgb(*BG); c.paint()
    s, lt = scene_of(t)
    header(c)
    if s == 0:
        a = ease(lt / 0.3)
        text(c, "WHOLESALE", W / 2, 700 + (1 - a) * 40, 150, INK, alpha=a)
        text(c, "PRICES", W / 2, 860 + (1 - a) * 40, 150, INK, alpha=a)
        b = ease((lt - 0.9) / 0.3)
        arrow(c, W / 2 - 200, 1040, 70, False, GREEN, b)
        text(c, "FELL", W / 2 + 60, 1090, 150, GREEN, alpha=b)
    elif s == 1:
        text(c, "But inflation", W / 2, 720, 110, INK, alpha=ease(lt / 0.3))
        text(c, "didn't go away.", W / 2, 870, 110, RED, alpha=ease((lt - 0.6) / 0.3))
        pill(c, "NOVEMBER PPI · OUT 8:30 AM ET", W / 2, 1040, 44, INK, alpha=ease((lt - 1.2) / 0.3))
    elif s == 2:
        n = 0.1 * ease(lt / 1.0)
        big_stat(c, lt, "NOVEMBER PPI", f"−{n:.1f}%", "month over month", GREEN)
    elif s == 3:
        n = 0.4 * ease(lt / 1.0)
        big_stat(c, lt, "CORE PPI", f"+{n:.1f}%", "ex food & energy", RED)
        pill(c, "HOTTER THAN EXPECTED", W / 2, 1260, 54, RED, alpha=ease((lt - 2.9) / 0.3))
    elif s == 4:
        aa = ease(lt / 0.4)
        text(c, "PRODUCER PRICES", W / 2, 520, 64, MUTED)
        y = 600 + (1 - aa) * 60
        card(c, 110, y, 860, 560, aa)
        n = 5.7 * ease(lt / 1.2)
        text(c, f"+{n:.1f}%", W / 2, y + 300, 220, RED, alpha=aa)
        text(c, "from a year ago", W / 2, y + 430, 56, INK, "Regular", alpha=ease((lt - 0.8) / 0.4))
    elif s == 5:
        a = ease(lt / 0.3)
        text(c, "ORACLE", W / 2, 520 + (1 - a) * 30, 150, INK, alpha=a)
        pill(c, "BEAT ESTIMATES", W / 2, 580, 50, GREEN, alpha=ease((lt - 0.5) / 0.3))
        ab = ease((lt - 1.6) / 0.4)
        y = 760 + (1 - ab) * 60
        card(c, 110, y, 860, 480, ab)
        text(c, "FISCAL Q2 REVENUE", W / 2, y + 100, 46, MUTED, alpha=ab)
        n = 22.1 * ease((lt - 1.6) / 1.2)
        text(c, f"${n:.1f}B", W / 2, y + 300, 190, INK, alpha=ab)
        text(c, "up 38% from a year ago", W / 2, y + 410, 50, GREEN, "Regular", alpha=ease((lt - 2.6) / 0.4))
    elif s == 6:
        text(c, "ORACLE CLOUD", W / 2, 520, 64, MUTED)
        aa = ease(lt / 0.35)
        y = 600 + (1 - aa) * 60
        card(c, 110, y, 860, 480, aa)
        n = 80 * ease(lt / 1.0)
        text(c, f"+{n:.0f}%", W / 2, y + 270, 220, GREEN, alpha=aa)
        text(c, "to $14.3B", W / 2, y + 390, 56, INK, "Regular", alpha=ease((lt - 0.5) / 0.4))
        bb = ease((lt - 1.7) / 0.3)
        pill(c, "STOCK JUMPED PREMARKET", W / 2, 1200, 50, INK, alpha=bb)
    elif s == 7:
        text(c, "Hot data + earnings gap", W / 2, 470, 66, INK)
        text(c, "= fast moves in NQ", W / 2, 560, 66, RED, alpha=ease((lt - 1.3) / 0.3))
        x0, y0, cw, ch = 130, 720, 820, 640
        card(c, x0 - 40, y0 - 40, cw + 80, ch + 80)
        text(c, "NQ · illustrative", x0, y0 + 10, 30, MUTED, "Regular", align="left")
        rnd = random.Random(7)
        pts = []; v = 0.5
        for i in range(61):
            v += rnd.uniform(-0.09, 0.09)
            v = max(0.12, min(0.88, v)); pts.append(v)
        p = ease(lt / 2.6)
        k = int(60 * p)
        c.set_line_width(7); c.set_source_rgb(*INK); c.set_line_join(cairo.LINE_JOIN_ROUND)
        for i in range(k + 1):
            xx = x0 + cw * i / 60; yy = y0 + 60 + (ch - 80) * (1 - pts[i])
            (c.move_to if i == 0 else c.line_to)(xx, yy)
        c.stroke()
        if k > 0:
            xx = x0 + cw * k / 60; yy = y0 + 60 + (ch - 80) * (1 - pts[k])
            c.set_source_rgb(*RED); c.arc(xx, yy, 14, 0, 2 * math.pi); c.fill()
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
