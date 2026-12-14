import cairocffi as cairo, subprocess, sys, json, math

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
    text(c, "PROP NEWS · MONDAY, DEC 14, 2026", W / 2, 150, 34, MUTED, "Bold")


def footer(c):
    text(c, "Sources: CME Group notice (Dec 1), Finance Magnates, InvestingLive", W / 2, H - 140, 27, MUTED, "Regular")
    text(c, "2027 list prices, per user/month · Not financial advice", W / 2, H - 98, 26, MUTED, "Regular")


def bill(c, cx, y, prog, amount, col):
    # receipt-style card
    w, h = 620, 560
    x = cx - w / 2
    card(c, x, y, w, h)
    text(c, "MARKET DATA", cx, y + 90, 40, MUTED)
    c.set_source_rgb(*LINE); c.set_line_width(3)
    for i, yy in enumerate((y + 150, y + 210, y + 270)):
        ww = (420, 360, 400)[i] * ease((prog - i * 0.1) / 0.4)
        c.move_to(cx - 210, yy); c.line_to(cx - 210 + ww, yy); c.stroke()
    c.set_dash([12, 10]); c.move_to(x + 40, y + 330); c.line_to(x + w - 40, y + 330); c.stroke(); c.set_dash([])
    text(c, "TOTAL / MONTH", cx, y + 400, 34, MUTED, alpha=ease((prog - 0.3) / 0.3))
    text(c, amount, cx, y + 500, 110, col, alpha=ease((prog - 0.4) / 0.3))


def draw(c, t):
    c.set_source_rgb(*BG); c.paint()
    s, lt = scene_of(t)
    header(c)
    if s == 0:
        a = ease(lt / 0.3)
        text(c, "FUNDED", W / 2, 560 + (1 - a) * 40, 150, INK, alpha=a)
        text(c, "FUTURES TRADERS", W / 2, 680, 84, INK, alpha=ease((lt - 0.2) / 0.3))
        text(c, "your data bill could", W / 2, 1420, 66, INK, "Regular", alpha=ease((lt - 1.5) / 0.3))
        pill(c, "EXPLODE", W / 2, 1470, 84, RED, alpha=ease((lt - 2.7) / 0.3))
        p = ease((lt - 1.4) / 1.6)
        amt = 5 + (557 - 5) * p
        if lt > 1.4:
            bill(c, W / 2, 790, (lt - 1.4) / 1.2, f"${amt:,.0f}", RED if p > 0.5 else INK)
    elif s == 1:
        aa = ease(lt / 0.35)
        text(c, "CME GROUP", W / 2, 520, 110, INK, alpha=aa)
        text(c, "is changing who counts as a", W / 2, 640, 56, INK, "Regular", alpha=ease((lt - 0.3) / 0.3))
        y = 720 + (1 - ease((lt - 0.6) / 0.4)) * 60
        card(c, 110, y, 860, 380, ease((lt - 0.6) / 0.4))
        text(c, "NON-PROFESSIONAL", W / 2, y + 170, 88, RED, alpha=ease((lt - 1.0) / 0.4))
        text(c, "market data user", W / 2, y + 270, 64, INK, "Regular", alpha=ease((lt - 1.2) / 0.4))
        text(c, "Non-pro = the cheap tier", W / 2, 1300, 54, MUTED, "Regular", alpha=ease((lt - 2.0) / 0.4))
    elif s == 2:
        aa = ease(lt / 0.35)
        text(c, "STARTING", W / 2, 520, 64, MUTED, alpha=aa)
        y = 590 + (1 - aa) * 60
        card(c, 160, y, 760, 460, aa)
        rrect(c, 160, y, 760, 110, 28); c.set_source_rgba(*RED, aa); c.fill()
        c.rectangle(160, y + 80, 760, 30); c.fill()
        text(c, "MARCH", W / 2, y + 78, 60, (1, 1, 1), alpha=aa)
        text(c, "1", W / 2, y + 330, 210, INK, alpha=aa)
        text(c, "2027", W / 2, y + 420, 60, MUTED, alpha=aa)
        text(c, "Non-pro = trading", W / 2, 1220, 70, INK, alpha=ease((lt - 1.9) / 0.4))
        text(c, "your OWN money", W / 2, 1310, 70, RED, alpha=ease((lt - 2.3) / 0.4))
    elif s == 3:
        aa = ease(lt / 0.25)
        text(c, "Profit split", W / 2, 700, 96, INK, alpha=aa)
        # split icon: circle cut in two
        cx, cy, r = W / 2, 1000, 170
        c.new_path(); c.set_source_rgba(*INK, aa); c.arc(cx - 12, cy, r, math.pi / 2, 1.5 * math.pi); c.close_path(); c.fill()
        c.new_path(); c.set_source_rgba(*LINE, aa); c.arc(cx + 12, cy, r, -math.pi / 2, math.pi / 2); c.close_path(); c.fill()
        c.new_path()
        b = ease((lt - 0.3) / 0.3)
        c.set_source_rgba(*RED, b); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(cx - 230, cy - 230); c.line_to(cx + 250, cy + 230); c.stroke(); c.set_line_cap(cairo.LINE_CAP_BUTT)
        pill(c, "DOESN'T QUALIFY", W / 2, 1260, 66, RED, alpha=b)
    elif s == 4:
        aa = ease(lt / 0.4)
        text(c, "PRO DATA", W / 2, 470, 70, INK)
        text(c, "all 4 CME exchanges", W / 2, 550, 50, MUTED, "Regular")
        y = 620 + (1 - aa) * 60
        card(c, 110, y, 860, 520, aa)
        n = 556.80 * ease(lt / 1.6)
        text(c, f"${n:,.2f}", W / 2, y + 290, 170, RED, alpha=aa)
        text(c, "per month", W / 2, y + 400, 56, INK, "Regular", alpha=aa)
        text(c, "CME · CBOT · NYMEX · COMEX", W / 2, 1290, 44, MUTED, alpha=ease((lt - 1.4) / 0.4))
    elif s == 5:
        text(c, "Pro vs non-pro bundle", W / 2, 470, 66, INK)
        x0, base, bw = 220, 1320, 260
        p = ease(lt / 0.8)
        hp = 640 * p
        rrect(c, x0, base - hp, bw, hp, 18); c.set_source_rgb(*RED); c.fill()
        text(c, "$556.80", x0 + bw / 2, base - hp - 30, 58, RED, alpha=p)
        text(c, "PRO", x0 + bw / 2, base + 70, 46, INK)
        q = ease((lt - 0.6) / 0.5)
        hn = max(6, 640 * 4.80 / 556.80) * q
        x1 = W - x0 - bw
        rrect(c, x1, base - hn, bw, hn, 3); c.set_source_rgb(*GREEN); c.fill()
        text(c, "$4.80", x1 + bw / 2, base - hn - 30, 58, GREEN, alpha=q)
        text(c, "NON-PRO", x1 + bw / 2, base + 70, 46, INK)
        c.set_source_rgb(*LINE); c.set_line_width(3); c.move_to(160, base); c.line_to(W - 160, base); c.stroke()
    elif s == 6:
        text(c, "Still unknown", W / 2, 540, 92, INK)
        aa = ease(lt / 0.35); ab = ease((lt - 0.9) / 0.35)
        card(c, 130, 640, 820, 240, aa)
        text(c, "Prop firms?", W / 2, 745, 66, INK, alpha=aa)
        text(c, "CME hasn't named them", W / 2, 825, 46, MUTED, "Regular", alpha=aa)
        card(c, 130, 920, 820, 240, ab)
        text(c, "Who pays?", W / 2, 1025, 66, INK, alpha=ab)
        text(c, "Not clear yet", W / 2, 1105, 46, MUTED, "Regular", alpha=ab)
        pill(c, "READ YOUR FIRM'S TERMS", W / 2, 1240, 48, RED, alpha=ease((lt - 2.2) / 0.4))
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
