# Vantrell Short 2026-12-13 14:30 — week ahead (Dec 14–18, 2026)
# Calendar: Reuters "Wall St Week Ahead" (Dec 11), FXEmpire + TradingKey week-ahead (Dec 13), Schaeffer's (Dec 10).
# S&P "nearly 10% below Oct 6 record": Reuters.
import cairocffi as cairo, subprocess, sys, math

W, H, FPS = 1080, 1920, 30
CUES = [0, 3.84, 6.8, 8.96, 11.04, 14.24, 16.2, 19.6]
DUR = 25.6
OUT = sys.argv[1] if len(sys.argv) > 1 else "out.mp4"

BG = (0.965, 0.961, 0.945); INK = (0.07, 0.07, 0.08); MUTED = (0.45, 0.45, 0.47)
RED = (0.84, 0.20, 0.17); CARD = (1, 1, 1); LINE = (0.86, 0.85, 0.82)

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

def card(c, x, y, w, h, alpha=1, fill=CARD):
    rrect(c, x, y, w, h, 28); c.set_source_rgba(*fill, alpha); c.fill_preserve()
    c.set_source_rgba(*LINE, alpha); c.set_line_width(2); c.stroke()

def scene_of(t):
    s = 0
    for i, cu in enumerate(CUES):
        if t >= cu: s = i
    return s, t - CUES[s]

DAYS = [("MON", "14"), ("TUE", "15"), ("WED", "16"), ("THU", "17"), ("FRI", "18")]
EVENTS = [
    ("Oracle earnings", "After the close", "Cloud + AI spending in focus"),
    ("Producer prices", "PPI · 8:30 a.m. ET", "November wholesale inflation"),
    ("Retail sales", "8:30 a.m. ET", "November consumer spending"),
    ("Micron + Nike", "Earnings after the close", "AI chips meet the consumer"),
    ("Triple witching", "Quarterly options + futures expiry", "Expect heavy volume"),
]

def week_strip(c, y, active=None, reveal=1.0, t=0):
    bw, gap = 168, 18
    x0 = (W - (5 * bw + 4 * gap)) / 2
    for i, (d, n) in enumerate(DAYS):
        aa = ease((reveal - i * 0.12) / 0.3)
        x = x0 + i * (bw + gap)
        on = active == i
        if on:
            rrect(c, x, y, bw, 190, 26); c.set_source_rgba(*RED, aa); c.fill()
            col, col2 = (1, 1, 1), (1, 1, 1)
        else:
            card(c, x, y, bw, 190, aa)
            col, col2 = MUTED, INK
        text(c, d, x + bw / 2, y + 70, 36, col, alpha=aa)
        text(c, n, x + bw / 2, y + 150, 64, col2, alpha=aa)

def mine(c, cx, cy, r, alpha):
    # simple "landmine" warning dot
    c.set_source_rgba(*RED, alpha); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill()
    text(c, "!", cx, cy + r * 0.38, r * 1.1, (1, 1, 1), alpha=alpha)

def draw(c, t):
    c.set_source_rgb(*BG); c.paint()
    s, lt = scene_of(t)
    a = ease(lt / 0.35)
    text(c, "WEEK AHEAD · DEC 14–18, 2026", W / 2, 150, 34, MUTED)
    if s == 0:
        text(c, "5 days.", W / 2, 470, 150, INK)
        text(c, "5 landmines.", W / 2, 640, 130, RED, alpha=ease((lt - 1.2) / 0.35))
        week_strip(c, 820, None, lt / 1.2)
        bw, gap = 168, 18
        x0 = (W - (5 * bw + 4 * gap)) / 2
        for i in range(5):
            aa = ease((lt - 1.5 - 0.15 * i) / 0.3)
            mine(c, x0 + i * (bw + gap) + bw / 2, 1110, 40 * (0.6 + 0.4 * aa), aa)
        text(c, "Here's your week.", W / 2, 1330, 64, INK, "Regular", alpha=ease((lt - 2.7) / 0.35))
    elif 1 <= s <= 5:
        i = s - 1
        week_strip(c, 300, i, 5)
        name, when, note = EVENTS[i]
        y = 640 + (1 - a) * 50
        card(c, 90, y, 900, 560, a)
        mine(c, 190, y + 110, 42, a)
        full = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"][i]
        text(c, full, 260, y + 128, 44, RED, align="left", alpha=a)
        fs = 104 if len(name) <= 15 else 92
        text(c, name, W / 2, y + 300, fs, INK, alpha=a)
        aa = ease((lt - 0.4) / 0.35)
        text(c, when, W / 2, y + 400, 48, INK, "Regular", alpha=aa)
        rrect(c, 160, y + 448, 760, 2, 1); c.set_source_rgba(*LINE, aa); c.fill()
        text(c, note, W / 2, y + 515, 40, MUTED, "Regular", alpha=aa)
        # progress dots
        for k in range(5):
            c.set_source_rgba(*(RED if k <= i else LINE), 1)
            c.arc(W / 2 - 100 + k * 50, 1330, 12, 0, 2 * math.pi); c.fill()
    elif s == 6:
        text(c, "Meanwhile", W / 2, 440, 70, MUTED, "Regular")
        text(c, "S&P 500", W / 2, 560, 96, INK)
        shown = 10 * ease(lt / 1.2)
        text(c, f"~{shown:.0f}%", W / 2, 800, 230, RED)
        text(c, "below its Oct 6 record", W / 2, 900, 56, INK, "Regular", alpha=a)
        # drawdown sketch
        x0, y0, cw, ch = 160, 1010, 760, 300
        card(c, x0 - 40, y0 - 30, cw + 80, ch + 90, a)
        p = ease((lt - 0.4) / 1.6)
        pts = 60
        c.set_line_width(7); c.set_source_rgba(*INK, a)
        for k in range(int(pts * p) + 1):
            f = k / pts
            yy = y0 + ch * (0.15 + (0.0 if f < 0.3 else 0.75 * ((f - 0.3) / 0.7) ** 0.9) + 0.04 * math.sin(f * 25))
            (c.move_to if k == 0 else c.line_to)(x0 + f * cw, yy)
        c.stroke()
        c.set_dash([16, 12]); c.set_line_width(3); c.set_source_rgba(*RED, a)
        c.move_to(x0, y0 + ch * 0.15); c.line_to(x0 + cw, y0 + ch * 0.15); c.stroke(); c.set_dash([])
        text(c, "RECORD", x0 + cw, y0 + ch * 0.15 - 14, 26, RED, align="right", alpha=a)
        text(c, "Illustration", W / 2, y0 + ch + 45, 26, MUTED, "Regular", alpha=a)
    else:
        week_strip(c, 300, None, 5)
        text(c, "Mark every release.", W / 2, 640, 70, INK, "Regular", alpha=a)
        aa = ease((lt - 1.7) / 0.35)
        text(c, "Know your", W / 2, 860, 96, INK, alpha=aa)
        text(c, "max loss", W / 2, 980, 96, RED, alpha=aa)
        text(c, "before the open.", W / 2, 1100, 96, INK, alpha=aa)
        ab = ease((lt - 4.0) / 0.4)
        rrect(c, W / 2 - 300, 1260, 600, 130, 65); c.set_source_rgba(*INK, ab); c.fill()
        text(c, "vantrell.app", W / 2, 1348, 66, (1, 1, 1), alpha=ab)
        text(c, "Free trading journal for prop traders", W / 2, 1480, 40, MUTED, "Regular", alpha=ab)
    text(c, "Sources: Reuters, FXEmpire, TradingKey · Not financial advice", W / 2, H - 110, 28, MUTED, "Regular")

surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(surf)
if len(sys.argv) > 2:  # preview frames: out out_dir t1 t2 ...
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
