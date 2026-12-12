# Vantrell Short 2026-12-12 20:30 — weekly market recap (week ending Dec 11, 2026)
# Numbers: AP "How major US stock indexes fared Friday 12/11/2026" + Reuters/MarketScreener.
import cairocffi as cairo, subprocess, sys, math, random

W, H, FPS = 1080, 1920, 30
CUES = [0, 3.56, 8.4, 10.76, 15.84, 20.8, 23.92]
DUR = 27.9
OUT = sys.argv[1] if len(sys.argv) > 1 else "out.mp4"

BG = (0.965, 0.961, 0.945); INK = (0.07, 0.07, 0.08); MUTED = (0.45, 0.45, 0.47)
RED = (0.84, 0.20, 0.17); GREEN = (0.13, 0.55, 0.33); CARD = (1, 1, 1); LINE = (0.86, 0.85, 0.82)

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

def scene_of(t):
    s = 0
    for i, cu in enumerate(CUES):
        if t >= cu: s = i
    return s, t - CUES[s]

DAYS = ["MON", "TUE", "WED", "THU", "FRI"]

def big_index(c, lt, name, pct, level, note):
    a = ease(lt / 0.35)
    text(c, name, W / 2, 500, 70, MUTED)
    p = float(pct)
    shown = p * ease(lt / 1.0)
    text(c, f"−{shown:.1f}%", W / 2, 720, 230, RED)
    text(c, "this week", W / 2, 810, 54, INK, "Regular", alpha=a)
    card(c, 110, 930, 860, 260, a)
    text(c, "FRIDAY CLOSE", 170, 1020, 36, MUTED, align="left", alpha=a)
    text(c, level, 170, 1130, 84, INK, align="left", alpha=a)
    if note:
        text(c, note, W / 2, 1320, 46, MUTED, "Regular", alpha=ease((lt - 0.6) / 0.4))

def draw(c, t):
    c.set_source_rgb(*BG); c.paint()
    s, lt = scene_of(t)
    a = ease(lt / 0.35)
    text(c, "WEEKLY RECAP · DEC 7–11, 2026", W / 2, 150, 34, MUTED)
    if s == 0:
        text(c, "Wall Street", W / 2, 520, 96, INK)
        text(c, "lost 3%+", W / 2, 650, 130, RED)
        text(c, "in one week", W / 2, 760, 96, INK, alpha=a)
        # stylised scoreboard: all three red
        rows = [("S&P 500", "−3.2%"), ("DOW", "−3.5%"), ("NASDAQ", "−2.5%")]
        for i, (n, v) in enumerate(rows):
            aa = ease((lt - 0.6 - 0.25 * i) / 0.35)
            y = 920 + i * 210 + (1 - aa) * 40
            card(c, 160, y, 760, 170, aa)
            text(c, n, 220, y + 108, 54, INK, align="left", alpha=aa)
            text(c, v, 860, y + 108, 66, RED, align="right", alpha=aa)
    elif s == 1:
        big_index(c, lt, "S&P 500", "3.2", "7,066.17", "Weekly drop: −230.90 points")
    elif s == 2:
        big_index(c, lt, "DOW JONES", "3.5", "48,993.88", "Weekly drop: −1,766.91 points")
    elif s == 3:
        big_index(c, lt, "NASDAQ", "2.5", "23,587.96", None)
        aa = ease((lt - 2.3) / 0.4)
        y = 1290 + (1 - aa) * 40
        rrect(c, 210, y, 660, 130, 65); c.set_source_rgba(*GREEN, aa * 0.12); c.fill()
        text(c, "Friday: +1.1% bounce", W / 2, y + 86, 54, GREEN, alpha=aa)
    elif s == 4:
        text(c, "The trigger", W / 2, 480, 90, INK)
        items = [("01", "Fed hiked rates (Wed)"), ("02", "AI funding fears hit tech")]
        for i, (num, lab) in enumerate(items):
            aa = ease((lt - (0.9 if i == 0 else 2.9)) / 0.3)
            y = 640 + i * 260 + (1 - aa) * 50
            card(c, 110, y, 860, 200, aa)
            text(c, num, 170, y + 125, 58, RED, align="left", alpha=aa)
            text(c, lab, 280, y + 125, 52, INK, align="left", alpha=aa)
        text(c, "Fed: +0.25% · Chair Warsh: inflation still “too high”", W / 2, 1260, 36, MUTED, "Regular",
             alpha=ease((lt - 1.6) / 0.4))
    elif s == 5:
        text(c, "Weeks like this", W / 2, 470, 70, INK)
        text(c, "burn loss limits", W / 2, 560, 70, RED)
        x0, y0, cw, ch = 130, 720, 820, 600
        card(c, x0 - 40, y0 - 40, cw + 80, ch + 80)
        lim = y0 + ch * 0.80
        c.set_dash([18, 14]); c.set_line_width(4); c.set_source_rgb(*RED)
        c.move_to(x0, lim); c.line_to(x0 + cw, lim); c.stroke(); c.set_dash([])
        text(c, "DAILY LOSS LIMIT", x0 + 20, lim + 46, 30, RED, align="left")
        for i, d in enumerate(DAYS):
            text(c, d, x0 + cw * (i + 0.5) / 5, y0 + ch + 30, 28, MUTED, "Regular")
        p = ease(lt / 1.8)
        n = 80; c.set_line_width(7); c.set_source_rgb(*INK)
        for i in range(int(n * p) + 1):
            f = i / n
            yy = y0 + ch * (0.2 + 0.68 * f ** 1.5 + 0.05 * math.sin(f * 20))
            (c.move_to if i == 0 else c.line_to)(x0 + cw * f, yy)
        c.stroke()
        text(c, "Illustration", W / 2, y0 + ch + 120, 30, MUTED, "Regular")
    else:
        text(c, "Know your", W / 2, 760, 96, INK)
        text(c, "max loss", W / 2, 880, 96, RED)
        text(c, "before the open.", W / 2, 1000, 96, INK)
        aa = ease((lt - 2.1) / 0.4)
        rrect(c, W / 2 - 300, 1180, 600, 130, 65); c.set_source_rgba(*INK, aa); c.fill()
        text(c, "vantrell.app", W / 2, 1268, 66, (1, 1, 1), alpha=aa)
        text(c, "Free trading journal for prop traders", W / 2, 1400, 40, MUTED, "Regular", alpha=aa)
    if s < 6:
        text(c, "Sources: AP, Reuters · Not financial advice", W / 2, H - 110, 28, MUTED, "Regular")

surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(surf)
if len(sys.argv) > 2:  # preview frames: out_dir t1 t2 ...
    for tt in sys.argv[3:]:
        draw(ctx, float(tt)); surf.write_to_png(f"{sys.argv[2]}/f_{tt}.png")
    sys.exit()
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT]
ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
for f in range(int(DUR * FPS)):
    draw(ctx, f / FPS); surf.flush(); ff.stdin.write(bytes(surf.get_data()))
ff.stdin.close(); ff.wait()
print("done", OUT)
