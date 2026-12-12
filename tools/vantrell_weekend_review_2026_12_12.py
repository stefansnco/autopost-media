import cairocffi as cairo, subprocess, sys, json, math

# Vantrell Short 2026-12-12 14:30 - weekend review (journal promo, demo data only)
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


def card(c, x, y, w, h, alpha=1, fill=CARD, r=28):
    rrect(c, x, y, w, h, r); c.set_source_rgba(*fill, alpha); c.fill_preserve()
    c.set_source_rgba(*LINE, alpha); c.set_line_width(2); c.stroke()


def scene_of(t):
    s = 0
    for i, cu in enumerate(CUES):
        if t >= cu: s = i
    return s, t - CUES[s]


DAYS = [("MON", 420), ("TUE", -180), ("WED", 310), ("THU", -860), ("FRI", 240)]
WORST = 3


def money(v):
    return ("+$" if v >= 0 else "−$") + f"{abs(v):,}"


def week_grid(c, lt, y0, highlight=0.0, dim=0.0):
    # 5 day cells, demo P&L
    cw, ch, gap = 300, 230, 30
    x0 = (W - (3 * cw + 2 * gap)) / 2
    for i, (d, v) in enumerate(DAYS):
        row, col = (0, i) if i < 3 else (1, i - 3)
        x = x0 + col * (cw + gap) + (0 if row == 0 else (cw + gap) / 2)
        y = y0 + row * (ch + gap)
        a = ease((lt - 0.12 * i) / 0.35)
        if a <= 0: continue
        is_w = i == WORST
        alpha = a * (1 - dim * (0 if is_w else 0.7))
        fill = SOFT_RED if (is_w and highlight > 0) else CARD
        card(c, x, y + (1 - a) * 40, cw, ch, alpha, fill)
        if is_w and highlight > 0:
            rrect(c, x, y, cw, ch, 28); c.set_source_rgba(*RED, highlight); c.set_line_width(7); c.stroke()
        text(c, d, x + 34, y + 70, 36, MUTED, align="left", alpha=alpha)
        text(c, money(v), x + 34, y + 170, 64, GREEN if v >= 0 else RED, align="left", alpha=alpha)


def header(c, s):
    text(c, "SATURDAY REVIEW", W / 2, 150, 34, MUTED)


def footer(c):
    text(c, "Demo data · illustrative journal UI", W / 2, H - 110, 28, MUTED, "Regular")


def draw(c, t):
    c.set_source_rgb(*BG); c.paint()
    s, lt = scene_of(t)
    a = ease(lt / 0.35)
    header(c, s)
    if s == 0:
        # MARKETS CLOSED stamp
        text(c, "Markets are", W / 2, 640, 96, INK, alpha=a)
        sa = ease((lt - 0.4) / 0.3)
        sc = 1.25 - 0.25 * sa
        c.save(); c.translate(W / 2, 800); c.scale(sc, sc); c.rotate(-0.05)
        rrect(c, -330, -95, 660, 150, 24); c.set_source_rgba(*RED, sa); c.set_line_width(10); c.stroke()
        text(c, "CLOSED", 0, 30, 120, RED, alpha=sa)
        c.restore()
        b = ease((lt - 1.6) / 0.4)
        text(c, "This is when", W / 2, 1120, 70, INK, "Regular", alpha=b)
        text(c, "funded traders", W / 2, 1210, 80, INK, alpha=b)
        text(c, "get better.", W / 2, 1300, 80, RED, alpha=b)
    elif s == 1:
        text(c, "Your week,", W / 2, 420, 86, INK, alpha=a)
        text(c, "day by day", W / 2, 520, 86, RED, alpha=a)
        week_grid(c, lt - 0.2, 680)
        tot = sum(v for _, v in DAYS)
        b = ease((lt - 1.3) / 0.4)
        card(c, 140, 1260, 800, 150, b)
        text(c, "WEEK", 200, 1355, 40, MUTED, align="left", alpha=b)
        text(c, money(tot), 880, 1362, 72, RED if tot < 0 else GREEN, align="right", alpha=b)
    elif s == 2:
        text(c, "The day that", W / 2, 420, 86, INK)
        text(c, "cost you the most", W / 2, 520, 86, RED)
        week_grid(c, 9, 680, highlight=ease(lt / 0.4), dim=ease(lt / 0.4))
        b = ease((lt - 0.7) / 0.4)
        text(c, "One day wiped out the week.", W / 2, 1330, 50, INK, "Regular", alpha=b)
    elif s == 3:
        text(c, "Thursday · " + money(DAYS[WORST][1]), W / 2, 430, 64, RED)
        opts = [("Bad setup", False), ("Broken rule", True)]
        for i, (lab, picked) in enumerate(opts):
            aa = ease((lt - 0.25 * i) / 0.35)
            y = 580 + i * 260 + (1 - aa) * 40
            pk = picked and lt > 1.2
            card(c, 140, y, 800, 200, aa, SOFT_RED if pk else CARD)
            # checkbox
            rrect(c, 200, y + 65, 70, 70, 14)
            c.set_source_rgba(*(RED if pk else LINE), aa); c.set_line_width(6); c.stroke()
            if pk:
                c.set_source_rgba(*RED, 1); c.set_line_width(9)
                c.move_to(215, y + 100); c.line_to(230, y + 120); c.line_to(258, y + 80); c.stroke()
            text(c, lab, 310, y + 125, 66, INK, align="left", alpha=aa)
        b = ease((lt - 1.3) / 0.4)
        card(c, 140, 1150, 800, 240, b)
        text(c, "NOTE", 190, 1220, 34, MUTED, align="left", alpha=b)
        text(c, "Revenge trade after", 190, 1290, 48, INK, "Regular", align="left", alpha=b)
        text(c, "2 losses. Doubled size.", 190, 1350, 48, INK, "Regular", align="left", alpha=b)
    elif s == 4:
        text(c, "One rule", W / 2, 460, 100, INK, alpha=a)
        text(c, "for Monday", W / 2, 575, 100, RED, alpha=a)
        b = ease((lt - 0.3) / 0.4)
        y = 720 + (1 - b) * 60
        card(c, 120, y, 840, 420, b)
        text(c, "MONDAY RULE", 180, y + 90, 36, MUTED, align="left", alpha=b)
        # typed text
        full = "2 losses = I'm done."
        n = int(len(full) * max(0, min(1, (lt - 0.6) / 1.1)))
        text(c, full[:n], 180, y + 230, 70, INK, align="left", alpha=b)
        text(c, "No size-ups. No revenge.", 180, y + 330, 46, MUTED, "Regular", align="left", alpha=b)
        j = ease((lt - 1.9) / 0.3)
        text(c, "Just one.", W / 2, 1330, 80, RED, alpha=j)
    elif s == 5:
        # app frame: dashboard (demo)
        text(c, "vantrell", W / 2, 330, 72, INK, alpha=a)
        text(c, "Free trading journal for prop traders", W / 2, 400, 40, MUTED, "Regular", alpha=a)
        b = ease((lt - 0.2) / 0.4)
        y = 500 + (1 - b) * 60
        card(c, 90, y, 900, 900, b)
        text(c, "THIS WEEK", 150, y + 80, 32, MUTED, align="left", alpha=b)
        # stat tiles
        stats = [("Trades", "23"), ("Win rate", "52%"), ("Rule breaks", "2")]
        for i, (k, v) in enumerate(stats):
            x = 150 + i * 270
            rrect(c, x, y + 120, 240, 170, 20); c.set_source_rgba(*BG, b); c.fill()
            text(c, k, x + 24, y + 175, 30, MUTED, "Regular", align="left", alpha=b)
            text(c, v, x + 24, y + 255, 64, RED if k == "Rule breaks" else INK, align="left", alpha=b)
        # bar chart of daily P&L
        base = y + 600
        text(c, "DAILY P&L", 150, y + 380, 32, MUTED, align="left", alpha=b)
        c.set_source_rgba(*LINE, b); c.set_line_width(3); c.move_to(150, base); c.line_to(930, base); c.stroke()
        p = ease((lt - 0.5) / 1.0)
        for i, (d, v) in enumerate(DAYS):
            x = 175 + i * 155
            hgt = v / 860 * 190 * p
            c.set_source_rgba(*(GREEN if v >= 0 else RED), b)
            if v >= 0: c.rectangle(x, base - hgt, 100, hgt)
            else: c.rectangle(x, base, 100, -hgt)
            c.fill()
            text(c, d, x + 50, y + 860, 30, MUTED, alpha=b)
    elif s == 6:
        text(c, "Every eval.", W / 2, 400, 90, INK, alpha=a)
        text(c, "Every account.", W / 2, 505, 90, RED, alpha=ease((lt - 0.4) / 0.35))
        accts = [("50K Eval #1", "Eval", 0.62), ("50K Eval #2", "Eval", 0.35), ("100K Funded #3", "Funded", 0.18)]
        for i, (nm, tag, used) in enumerate(accts):
            aa = ease((lt - 0.5 - 0.25 * i) / 0.35)
            y = 640 + i * 250 + (1 - aa) * 40
            card(c, 110, y, 860, 210, aa)
            text(c, nm, 160, y + 75, 50, INK, align="left", alpha=aa)
            text(c, tag.upper(), 920, y + 72, 30, GREEN if tag == "Funded" else MUTED, align="right", alpha=aa)
            text(c, "Max loss today", 160, y + 130, 30, MUTED, "Regular", align="left", alpha=aa)
            rrect(c, 160, y + 150, 760, 26, 13); c.set_source_rgba(*BG, aa); c.fill()
            rrect(c, 160, y + 150, max(26, 760 * used * ease((lt - 0.8 - 0.25 * i) / 0.8)), 26, 13)
            c.set_source_rgba(*(RED if used > 0.5 else INK), aa); c.fill()
        b = ease((lt - 1.6) / 0.4)
        text(c, "In one place.", W / 2, 1460, 70, INK, alpha=b)
    else:
        text(c, "Know your", W / 2, 760, 96, INK)
        text(c, "max loss", W / 2, 880, 96, RED)
        text(c, "before the open.", W / 2, 1000, 96, INK)
        aa = ease((lt - 2.2) / 0.4)
        rrect(c, W / 2 - 300, 1180, 600, 130, 65); c.set_source_rgba(*INK, aa); c.fill()
        text(c, "vantrell.app", W / 2, 1268, 66, (1, 1, 1), alpha=aa)
        text(c, "Free trading journal for prop traders", W / 2, 1400, 40, MUTED, "Regular", alpha=aa)
    if s < 7: footer(c)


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
