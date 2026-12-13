# Vantrell carousel 2026-12-13 — week ahead (Dec 14–18, 2026), 1080x1350 slides for Instagram + TikTok photo mode.
# Same verified facts as the Short: Reuters, FXEmpire, TradingKey, Schaeffer's.
import cairocffi as cairo, sys, math, os

W, H = 1080, 1350
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
BG = (0.965, 0.961, 0.945); INK = (0.07, 0.07, 0.08); MUTED = (0.45, 0.45, 0.47)
RED = (0.84, 0.20, 0.17); CARD = (1, 1, 1); LINE = (0.86, 0.85, 0.82)

def font(c, w, size):
    c.select_font_face("Inter", cairo.FONT_SLANT_NORMAL,
                       cairo.FONT_WEIGHT_BOLD if w == "Bold" else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)

def text(c, s, x, y, size, col=INK, w="Bold", align="center"):
    font(c, w, size)
    xb, yb, tw, th, xa, ya = c.text_extents(s)
    if align == "center": x = x - tw / 2 - xb
    elif align == "right": x = x - tw - xb
    c.set_source_rgb(*col); c.move_to(x, y); c.show_text(s)

def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    c.close_path()

def card(c, x, y, w, h):
    rrect(c, x, y, w, h, 28); c.set_source_rgb(*CARD); c.fill_preserve()
    c.set_source_rgb(*LINE); c.set_line_width(2); c.stroke()

def mine(c, cx, cy, r):
    c.set_source_rgb(*RED); c.arc(cx, cy, r, 0, 2 * math.pi); c.fill()
    text(c, "!", cx, cy + r * 0.38, r * 1.1, (1, 1, 1))

DAYS = [("MON", "14"), ("TUE", "15"), ("WED", "16"), ("THU", "17"), ("FRI", "18")]
FULL = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"]
EVENTS = [
    ("Oracle earnings", "After the close", "Cloud + AI spending in focus"),
    ("Producer prices", "PPI · 8:30 a.m. ET", "November wholesale inflation"),
    ("Retail sales", "8:30 a.m. ET", "November consumer spending"),
    ("Micron + Nike", "Earnings after the close", "AI chips meet the consumer"),
    ("Triple witching", "Quarterly options + futures expiry", "Expect heavy volume"),
]

def week_strip(c, y, active=None):
    bw, gap = 168, 18
    x0 = (W - (5 * bw + 4 * gap)) / 2
    for i, (d, n) in enumerate(DAYS):
        x = x0 + i * (bw + gap)
        if active == i:
            rrect(c, x, y, bw, 190, 26); c.set_source_rgb(*RED); c.fill(); col, col2 = (1, 1, 1), (1, 1, 1)
        else:
            card(c, x, y, bw, 190); col, col2 = MUTED, INK
        text(c, d, x + bw / 2, y + 70, 36, col)
        text(c, n, x + bw / 2, y + 150, 64, col2)
    return x0, bw, gap

def frame(c, idx, total):
    c.set_source_rgb(*BG); c.paint()
    text(c, "WEEK AHEAD · DEC 14–18, 2026", W / 2, 110, 32, MUTED)
    text(c, "vantrell.app", 70, H - 70, 28, MUTED, "Regular", align="left")
    text(c, f"{idx}/{total}", W - 70, H - 70, 28, MUTED, "Regular", align="right")

def slide_cover(c):
    text(c, "5 days.", W / 2, 360, 150, INK)
    text(c, "5 landmines.", W / 2, 530, 130, RED)
    x0, bw, gap = week_strip(c, 680)
    for i in range(5):
        mine(c, x0 + i * (bw + gap) + bw / 2, 960, 40)
    text(c, "Swipe for your week →", W / 2, 1140, 52, INK, "Regular")

def slide_event(c, i):
    week_strip(c, 200, i)
    name, when, note = EVENTS[i]
    y = 500
    card(c, 90, y, 900, 560)
    mine(c, 190, y + 110, 42)
    text(c, FULL[i], 260, y + 128, 44, RED, align="left")
    text(c, name, W / 2, y + 300, 104 if len(name) <= 15 else 92, INK)
    text(c, when, W / 2, y + 400, 48, INK, "Regular")
    rrect(c, 160, y + 448, 760, 2, 1); c.set_source_rgb(*LINE); c.fill()
    text(c, note, W / 2, y + 515, 40, MUTED, "Regular")

def slide_spx(c):
    text(c, "Meanwhile", W / 2, 290, 64, MUTED, "Regular")
    text(c, "S&P 500", W / 2, 400, 96, INK)
    text(c, "~10%", W / 2, 640, 230, RED)
    text(c, "below its Oct 6 record", W / 2, 740, 56, INK, "Regular")
    x0, y0, cw, ch = 160, 840, 760, 280
    card(c, x0 - 40, y0 - 30, cw + 80, ch + 90)
    pts = 60; c.set_line_width(7); c.set_source_rgb(*INK)
    for k in range(pts + 1):
        f = k / pts
        yy = y0 + ch * (0.15 + (0.0 if f < 0.3 else 0.75 * ((f - 0.3) / 0.7) ** 0.9) + 0.04 * math.sin(f * 25))
        (c.move_to if k == 0 else c.line_to)(x0 + f * cw, yy)
    c.stroke()
    c.set_dash([16, 12]); c.set_line_width(3); c.set_source_rgb(*RED)
    c.move_to(x0, y0 + ch * 0.15); c.line_to(x0 + cw, y0 + ch * 0.15); c.stroke(); c.set_dash([])
    text(c, "RECORD", x0 + cw, y0 + ch * 0.15 - 14, 26, RED, align="right")
    text(c, "Illustration · Source: Reuters", W / 2, y0 + ch + 45, 26, MUTED, "Regular")

def slide_cta(c):
    week_strip(c, 200)
    text(c, "Mark every release.", W / 2, 490, 70, INK, "Regular")
    text(c, "Know your", W / 2, 660, 96, INK)
    text(c, "max loss", W / 2, 780, 96, RED)
    text(c, "before the open.", W / 2, 900, 96, INK)
    rrect(c, W / 2 - 300, 970, 600, 120, 60); c.set_source_rgb(*INK); c.fill()
    text(c, "vantrell.app", W / 2, 1051, 62, (1, 1, 1))
    text(c, "Free trading journal for prop traders", W / 2, 1150, 36, MUTED, "Regular")
    text(c, "Sources: Reuters, FXEmpire, TradingKey · Not financial advice", W / 2, 1205, 24, MUTED, "Regular")

slides = [slide_cover] + [lambda c, i=i: slide_event(c, i) for i in range(5)] + [slide_spx, slide_cta]
os.makedirs(OUT, exist_ok=True)
for n, fn in enumerate(slides, 1):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); ctx = cairo.Context(surf)
    frame(ctx, n, len(slides)); fn(ctx)
    surf.write_to_png(os.path.join(OUT, f"Vantrell week ahead {n:02d}.png"))
print("done", len(slides))
