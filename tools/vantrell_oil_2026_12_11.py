import cairocffi as cairo, subprocess, sys, json, math, random

W, H, FPS = 1080, 1920, 30
cfg = json.load(open(sys.argv[1]))
CUES = cfg["cues"]          # start times (s) of scenes 0..6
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


random.seed(11)
# stylised drop path (illustration only, not real tick data)
pts = []
v = 0.0
for i in range(120):
    v += random.uniform(-0.55, 0.4) - (0.3 if 30 < i < 90 else 0.02)
    pts.append(v)
mn, mx = min(pts), max(pts)


def scene_of(t):
    s = 0
    for i, cu in enumerate(CUES):
        if t >= cu: s = i
    return s, t - CUES[s]


def header(c):
    text(c, "OIL · FRIDAY, DEC 11, 2026", W / 2, 150, 34, MUTED, "Bold")


def footer(c):
    text(c, "Sources: AP, CNBC · Illustrative chart", W / 2, H - 110, 28, MUTED, "Regular")


def chart(c, x0, y0, cw, ch, prog, col=RED):
    card(c, x0 - 30, y0 - 40, cw + 60, ch + 80)
    k = int(len(pts) * prog)
    c.set_line_width(7); c.set_source_rgb(*col)
    for i in range(max(k, 2)):
        px = x0 + cw * i / (len(pts) - 1)
        py = y0 + ch * (1 - (pts[i] - mn) / (mx - mn))
        (c.move_to if i == 0 else c.line_to)(px, py)
    c.stroke()


def why_card(c, lt, num, lines):
    text(c, "Why?", W / 2, 480, 90, INK)
    aa = ease(lt / 0.35)
    y = 640 + (1 - aa) * 60
    card(c, 110, y, 860, 460, aa)
    text(c, num, 180, y + 130, 64, RED, align="left", alpha=aa)
    for i, ln in enumerate(lines):
        text(c, ln, 180, y + 240 + i * 80, 56, INK, align="left", alpha=ease((lt - 0.15 - 0.15 * i) / 0.35))


def draw(c, t):
    c.set_source_rgb(*BG); c.paint()
    s, lt = scene_of(t)
    a = ease(lt / 0.35)
    header(c)
    if s == 0:
        text(c, "OIL", W / 2, 470, 80, MUTED)
        n = 5.7 * ease(lt / 1.0)
        text(c, f"−{n:.1f}%", W / 2, 690, 230, RED)
        text(c, "in a single day", W / 2, 800, 58, INK, "Regular", alpha=ease((lt - 0.5) / 0.4))
        chart(c, 110, 980, 860, 560, ease(lt / 2.2))
    elif s == 1:
        text(c, "BRENT CRUDE", W / 2, 470, 64, MUTED)
        aa = ease(lt / 0.4)
        y = 560 + (1 - aa) * 60
        card(c, 110, y, 860, 520, aa)
        text(c, "~$85", W / 2, y + 260, 210, INK, alpha=aa)
        text(c, "per barrel", W / 2, y + 360, 54, MUTED, "Regular", alpha=aa)
        text(c, "−5.7% on the day", W / 2, y + 450, 60, RED, alpha=ease((lt - 0.4) / 0.4))
        text(c, "Midday Friday, per AP & CNBC", W / 2, 1230, 42, MUTED, "Regular", alpha=ease((lt - 0.8) / 0.4))
    elif s == 2:
        why_card(c, lt, "01", ["U.S. House narrowly", "passes resolution to", "halt Iran military action"])
    elif s == 3:
        why_card(c, lt, "02", ["Israel's parliament ends", "Netanyahu's run", "as prime minister"])
    elif s == 4:
        text(c, "Traders betting on", W / 2, 640, 74, INK)
        text(c, "de-escalation", W / 2, 750, 96, RED)
        # down arrow
        aa = ease(lt / 0.5)
        cx, top = W / 2, 900
        L = 420 * aa
        c.set_source_rgba(*RED, 1); c.set_line_width(26)
        c.move_to(cx, top); c.line_to(cx, top + L); c.stroke()
        if aa > 0.6:
            c.move_to(cx - 110, top + L - 110); c.line_to(cx, top + L + 10); c.line_to(cx + 110, top + L - 110)
            c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            c.set_line_cap(cairo.LINE_CAP_BUTT)
        text(c, "Supply worries easing", W / 2, 1520, 50, MUTED, "Regular", alpha=ease((lt - 0.6) / 0.4))
    elif s == 5:
        text(c, "Days like this", W / 2, 470, 70, INK)
        text(c, "blow through stops", W / 2, 560, 70, RED)
        x0, y0, cw, ch = 130, 720, 820, 600
        card(c, x0 - 40, y0 - 40, cw + 80, ch + 80)
        lim = y0 + ch * 0.55
        c.set_dash([18, 14]); c.set_line_width(4); c.set_source_rgb(*RED)
        c.move_to(x0, lim); c.line_to(x0 + cw, lim); c.stroke(); c.set_dash([])
        text(c, "YOUR STOP", x0 + cw, lim - 18, 30, RED, align="right")
        p = ease((lt - 0.8) / 2.6)
        n = 60; c.set_line_width(7); c.set_source_rgb(*INK)
        for i in range(int(n * p) + 1):
            f = i / n
            yy = y0 + ch * (0.2 + 0.1 * math.sin(f * 9) + (0.7 * (f - 0.55) / 0.45 if f > 0.55 else 0))
            xx = x0 + cw * f
            (c.move_to if i == 0 else c.line_to)(xx, yy)
        c.stroke()
        aa = ease((lt - 3.85) / 0.3)
        rrect(c, W / 2 - 230, y0 + ch + 90, 460, 120, 60); c.set_source_rgba(*RED, aa); c.fill()
        text(c, "SIZE DOWN", W / 2, y0 + ch + 172, 60, (1, 1, 1), alpha=aa)
    else:
        text(c, "Know your", W / 2, 760, 96, INK)
        text(c, "max loss", W / 2, 880, 96, RED)
        text(c, "before the open.", W / 2, 1000, 96, INK)
        aa = ease((lt - 0.8) / 0.4)
        rrect(c, W / 2 - 300, 1180, 600, 130, 65); c.set_source_rgba(*INK, aa); c.fill()
        text(c, "vantrell.app", W / 2, 1268, 66, (1, 1, 1), alpha=aa)
        text(c, "Free trading journal for prop traders", W / 2, 1400, 40, MUTED, "Regular", alpha=aa)
    if s < 6: footer(c)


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
