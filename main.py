import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W = 1024
S = 2
CW = W * S


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


FONT_PATHS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def load_font(size):
    px = max(1, int(round(size * S)))
    for path in FONT_PATHS:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, px)
            except Exception:
                continue
    try:
        return ImageFont.load_default(size=px)
    except TypeError:
        return ImageFont.load_default()


class Pen:
    def __init__(self, img):
        self.img = img
        self.d = ImageDraw.Draw(img, "RGBA")

    def box(self, b):
        x0, y0, x1, y1 = (int(round(float(v) * S)) for v in b)
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        if x1 <= x0:
            x1 = x0 + 1
        if y1 <= y0:
            y1 = y0 + 1
        return [x0, y0, x1, y1]

    def ellipse(self, b, fill=None, outline=None, width=0):
        self.d.ellipse(self.box(b), fill=fill, outline=outline,
                       width=int(round(width * S)))

    def rect(self, b, fill=None, outline=None, width=0):
        self.d.rectangle(self.box(b), fill=fill, outline=outline,
                         width=int(round(width * S)))

    def rrect(self, b, r, fill=None, outline=None, width=0):
        x0, y0, x1, y1 = self.box(b)
        radius = max(0, int(round(float(r) * S)))
        radius = min(radius, (x1 - x0) // 2, (y1 - y0) // 2)
        self.d.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill,
                                 outline=outline, width=int(round(width * S)))

    def poly(self, pts, fill=None, outline=None, width=0):
        self.d.polygon([(float(x) * S, float(y) * S) for x, y in pts],
                       fill=fill, outline=outline, width=int(round(width * S)))

    def line(self, pts, fill=None, width=1, joint="curve"):
        self.d.line([(float(x) * S, float(y) * S) for x, y in pts],
                    fill=fill, width=int(round(width * S)), joint=joint)

    def arc(self, b, a0, a1, fill=None, width=1):
        self.d.arc(self.box(b), a0, a1, fill=fill,
                   width=int(round(width * S)))

    def text(self, xy, message, font, fill, anchor=None):
        pos = (float(xy[0]) * S, float(xy[1]) * S)
        kwargs = {"font": font, "fill": fill}
        if anchor is not None:
            kwargs["anchor"] = anchor
        self.d.text(pos, message, **kwargs)


def vgradient(img, box, top, bot):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(img, "RGBA")
    y0i, y1i = int(round(y0 * S)), int(round(y1 * S))
    h = max(1, y1i - y0i)
    for i in range(h):
        t = i / (h - 1) if h > 1 else 0.0
        c = lerp(top, bot, t)
        d.line([(x0 * S, y0i + i), (x1 * S, y0i + i)], fill=c + (255,))


def grad_fill_poly(img, pts, top, bot, y0, y1):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon(
        [(float(x) * S, float(y) * S) for x, y in pts], fill=255)
    y0i, y1i = int(round(y0 * S)), int(round(y1 * S))
    h = max(1, y1i - y0i)
    grad = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for i in range(h):
        t = i / (h - 1) if h > 1 else 0.0
        gd.line([(0, y0i + i), (img.size[0], y0i + i)],
                fill=lerp(top, bot, t) + (255,))
    img.paste(grad, (0, 0), mask)


def draw_screen_spill(img, strength=1.0):
    add_glow(img, 772, 520, 300, (120, 236, 246), alpha=int(52 * strength), blur=88)
    add_glow(img, 772, 646, 250, (96, 212, 232), alpha=int(32 * strength), blur=80,
             squash=0.72)
    pool = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(pool)
    d.ellipse([596 * S, 596 * S, 964 * S, 748 * S],
              fill=(126, 234, 246, int(34 * strength)))
    pool = pool.filter(ImageFilter.GaussianBlur(48 * S / 3))
    img.alpha_composite(pool)


def add_glow(img, cx, cy, r, color, alpha=150, blur=36, squash=1.0):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    steps = 16
    for i in range(steps, 0, -1):
        t = i / steps
        rr = r * t * S
        a = int(alpha * (1 - t) ** 1.3)
        if a <= 0:
            continue
        d.ellipse([cx * S - rr, cy * S - rr * squash,
                   cx * S + rr, cy * S + rr * squash], fill=color + (a,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur * S / 3))
    img.alpha_composite(layer)


def soft_ellipse(img, box, color, alpha=90, blur=18):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([v * S for v in box], fill=color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur * S / 2))
    img.alpha_composite(layer)


def add_shadow(img, painter, color=(0, 0, 0), alpha=110, blur=14, offset=(0, 10)):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    p = Pen(layer)
    painter(p, color + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur * S / 2))
    ox, oy = int(offset[0] * S), int(offset[1] * S)
    img.alpha_composite(layer, (max(0, ox), max(0, oy)))


def paste_rotated(img, content, center, angle):
    rot = content.rotate(angle, resample=Image.BICUBIC, expand=True)
    x = int(round(center[0] * S - rot.width / 2))
    y = int(round(center[1] * S - rot.height / 2))
    img.alpha_composite(rot, (max(0, x), max(0, y)))


def make_keycap(w, h, fill=(238, 229, 205), edge=(188, 174, 144), letter=None, size=14):
    cap = Image.new("RGBA", (int(w * S), int(h * S) + int(8 * S)), (0, 0, 0, 0))
    p = Pen(cap)
    p.rrect((0, 4, w, h + 4), 6, fill=edge)
    p.rrect((0, 0, w, h), 6, fill=fill, outline=(255, 255, 255, 120), width=1)
    p.rrect((3, 2, w - 3, h * 0.46), 5, fill=(255, 252, 240, 70))
    if letter:
        p.text((w / 2, h / 2 + 1), letter, load_font(size), (52, 58, 70), anchor="mm")
    return cap


def draw_wall(img):
    vgradient(img, (0, 0, W, W), (24, 54, 72), (8, 16, 30))
    add_glow(img, 175, 150, 230, (150, 205, 215), alpha=80, blur=70)
    add_glow(img, 770, 340, 300, (56, 150, 172), alpha=55, blur=95)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i, y in enumerate(range(40, 600, 16)):
        a = 10 + (i * 5) % 14
        d.line([(0, y * S), (CW, y * S)], fill=(180, 220, 225, a), width=1)
    lay = lay.filter(ImageFilter.GaussianBlur(3))
    img.alpha_composite(lay)


def draw_window(img):
    beam = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(beam)
    d.polygon([(120 * S, 150 * S), (300 * S, 250 * S), (470 * S, 700 * S), (40 * S, 700 * S)],
              fill=(255, 232, 172, 24))
    beam = beam.filter(ImageFilter.GaussianBlur(46))
    img.alpha_composite(beam)

    p = Pen(img)
    p.rrect((66, 52, 306, 306), 10, fill=(40, 44, 54), outline=(14, 16, 22), width=3)
    vgradient(img, (84, 70, 288, 288), (26, 46, 80), (14, 26, 52))
    add_glow(img, 148, 122, 74, (250, 240, 200), alpha=170, blur=26)
    p.ellipse((116, 90, 180, 154), fill=(246, 240, 214))
    p.ellipse((124, 98, 152, 126), fill=(255, 251, 234))
    for sx, sy, rr in [(232, 96, 1.6), (258, 132, 1.2), (210, 182, 1.4),
                       (250, 222, 1.1), (108, 212, 1.3), (166, 240, 1.0)]:
        p.ellipse((sx - rr, sy - rr, sx + rr, sy + rr), fill=(228, 238, 242, 220))
    p.rect((182, 70, 188, 288), fill=(40, 44, 54))
    p.rect((84, 176, 288, 182), fill=(40, 44, 54))
    p.rrect((56, 300, 316, 320), 6, fill=(100, 64, 38), outline=(48, 30, 16), width=2)


def draw_desk(img):
    vgradient(img, (0, 596, W, W), (106, 64, 36), (50, 29, 16))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i, y in enumerate(range(602, 1024, 9)):
        a = 14 + (i * 7) % 22
        d.line([(0, y * S), (CW, y * S)], fill=(38, 20, 9, a), width=2)
    lay = lay.filter(ImageFilter.GaussianBlur(3))
    img.alpha_composite(lay)
    p = Pen(img)
    p.rect((0, 596, W, 600), fill=(156, 102, 60, 150))


def draw_monitor(img):
    add_shadow(img, lambda p, c: p.rrect((566, 118, 984, 590), 14, fill=c),
               alpha=130, blur=24, offset=(12, 18))
    p = Pen(img)
    p.poly([(748, 576), (796, 576), (816, 608), (728, 608)], fill=(28, 30, 38))
    p.rrect((712, 602, 832, 618), 6, fill=(22, 24, 30))
    p.rrect((560, 110, 980, 582), 16, fill=(26, 28, 36), outline=(10, 11, 16), width=4)
    p.rrect((566, 116, 974, 576), 12, fill=(20, 22, 28))

    vgradient(img, (578, 132, 962, 556), (50, 208, 226), (18, 108, 148))
    add_glow(img, 770, 306, 250, (170, 252, 255), alpha=100, blur=82)
    add_glow(img, 690, 300, 180, (210, 255, 255), alpha=60, blur=60)

    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for y in range(136, 556, 6):
        d.line([(580 * S, y * S), (960 * S, y * S)], fill=(255, 255, 255, 18), width=1)
    img.alpha_composite(lay)

    sheen = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sheen)
    sd.polygon([(600 * S, 138 * S), (690 * S, 138 * S),
                (610 * S, 550 * S), (582 * S, 550 * S)],
               fill=(220, 255, 255, 30))
    sd.polygon([(628 * S, 138 * S), (652 * S, 138 * S),
                (600 * S, 550 * S), (588 * S, 550 * S)],
               fill=(255, 255, 255, 24))
    sheen = sheen.filter(ImageFilter.GaussianBlur(10 * S / 2))
    img.alpha_composite(sheen)

    f = load_font(40)
    p.text((602, 210), "asdfghjkl;;;;", f, (9, 46, 58, 235))
    p.text((602, 274), "qwertyuiop", f, (9, 46, 58, 235))
    p.text((602, 338), "zzzzzzzz", f, (9, 46, 58, 235))

    p.rrect((684, 486, 956, 534), 22, fill=(212, 44, 52), outline=(138, 20, 28), width=2)
    p.rrect((692, 490, 948, 506), 8, fill=(255, 255, 255, 34))
    p.text((820, 511), "SENT TO: EVERYONE", load_font(19), (255, 246, 240), anchor="mm")

    p.rrect((566, 116, 974, 576), 12, outline=(120, 156, 166, 90), width=2)
    p.ellipse((952, 566, 960, 574), fill=(96, 232, 152))
    p.ellipse((762, 120, 772, 130), fill=(8, 10, 14))


def draw_keyboard(img):
    p = Pen(img)
    top_y, bot_y = 706, 1008
    body = [(196, top_y), (892, top_y), (1020, bot_y), (6, bot_y)]
    grad_fill_poly(img, body, (66, 72, 88), (28, 31, 41), top_y - 8, bot_y + 4)
    p.poly(body, outline=(20, 22, 30), width=4)
    p.line([(202, 714), (884, 714)], fill=(120, 202, 212, 120), width=3)
    p.line([(206, top_y + 6), (214, bot_y - 10)], fill=(150, 205, 214, 55), width=3)
    p.line([(1010, top_y + 8), (1004, bot_y - 10)], fill=(150, 205, 214, 45), width=3)
    p.line([(26, bot_y - 6), (1000, bot_y - 6)], fill=(16, 18, 26, 130), width=6)

    def edge_x(y, side):
        t = (y - top_y) / (bot_y - top_y)
        if side == "l":
            return 196 + (6 - 196) * t
        return 892 + (1020 - 892) * t

    rows = [
        (724, 800, 14, "QWERTYUIOP", 17),
        (808, 874, 13, "ASDFGHJKL", 16),
        (882, 942, 12, "", 14),
        (948, 1000, 11, "", 13),
    ]
    for ri, (y0, y1, n, letters, fs) in enumerate(rows):
        lt, rt = edge_x(y0, "l"), edge_x(y0, "r")
        lb, rb = edge_x(y1, "l"), edge_x(y1, "r")
        for i in range(n):
            if ri in (1, 2) and i in (5, 8):
                continue
            u0, u1 = i / n, (i + 1) / n
            gap = 1.6
            x0t = lt + (rt - lt) * u0 + gap
            x1t = lt + (rt - lt) * u1 - gap
            x0b = lb + (rb - lb) * u0 + gap
            x1b = lb + (rb - lb) * u1 - gap
            depressed = (ri == 2 and i == 3) or (ri == 1 and i == 10)
            dy = 4 if depressed else 0
            side = (108, 94, 72) if depressed else (148, 130, 98)
            face = (204, 192, 166) if depressed else (238, 228, 202)
            p.poly([(x0t, y0 + dy + 4), (x1t, y0 + dy + 4), (x1b, y1 - 2), (x0b, y1 - 2)], fill=side)
            p.poly([(x0t, y0 + dy), (x1t, y0 + dy), (x1b, y1 - 5), (x0b, y1 - 5)],
                   fill=face, outline=(255, 255, 255, 90), width=1)
            p.poly([(x0t + 2, y0 + dy + 2), (x1t - 2, y0 + dy + 2),
                    (x1t - 5, y0 + dy + 8), (x0t + 5, y0 + dy + 8)], fill=(255, 255, 255, 60))
            if letters and i < len(letters):
                cx = (x0t + x1t + x0b + x1b) / 4
                cy = (y0 + y1) / 2
                p.text((cx, cy), letters[i], load_font(fs), (58, 64, 76), anchor="mm")

    sp_y0, sp_y1 = 882, 942
    l0, r0 = edge_x(sp_y0, "l"), edge_x(sp_y0, "r")
    l1, r1 = edge_x(sp_y1, "l"), edge_x(sp_y1, "r")
    p.poly([(l0 + (r0 - l0) * 0.27, sp_y0 + 4), (l0 + (r0 - l0) * 0.73, sp_y0 + 4),
            (l1 + (r1 - l1) * 0.73, sp_y1 - 2), (l1 + (r1 - l1) * 0.27, sp_y1 - 2)],
           fill=(148, 130, 98))
    p.poly([(l0 + (r0 - l0) * 0.27, sp_y0), (l0 + (r0 - l0) * 0.73, sp_y0),
            (l1 + (r1 - l1) * 0.73, sp_y1 - 5), (l1 + (r1 - l1) * 0.27, sp_y1 - 5)],
           fill=(238, 228, 202), outline=(255, 255, 255, 80), width=1)


def draw_cat(img):
    add_shadow(img, lambda p, c: p.ellipse((168, 690, 560, 800), fill=c),
               alpha=150, blur=26, offset=(0, 6))

    p = Pen(img)
    tail_pts = [(470, 636), (556, 690), (664, 692), (748, 646), (788, 582), (770, 534)]
    p.line(tail_pts, fill=(202, 108, 40), width=48)
    p.ellipse((446, 612, 494, 660), fill=(202, 108, 40))
    p.ellipse((748, 512, 792, 556), fill=(202, 108, 40))
    p.line(tail_pts, fill=(228, 136, 54), width=34)
    for a, b in [((556, 690), (600, 700)), ((664, 692), (700, 660)),
                 ((748, 646), (774, 614))]:
        p.line([a, b], fill=(176, 88, 32), width=14)

    p.ellipse((178, 352, 548, 728), fill=(196, 104, 38))
    p.ellipse((196, 366, 520, 700), fill=(230, 138, 56))
    soft_ellipse(img, (212, 372, 448, 560), (250, 176, 96), alpha=110, blur=30)
    p.line([(196, 380), (182, 470), (188, 560), (214, 662), (250, 706)],
           fill=(150, 214, 232, 70), width=4)

    for pts in [[(206, 470), (222, 508), (230, 548)],
                [(202, 540), (220, 576), (230, 612)],
                [(486, 600), (504, 636), (512, 672)],
                [(504, 480), (516, 516), (520, 552)]]:
        p.line(pts, fill=(172, 84, 30), width=10)

    p.ellipse((244, 470, 436, 726), fill=(246, 224, 182))
    soft_ellipse(img, (262, 500, 420, 660), (255, 244, 220), alpha=90, blur=26)
    p.ellipse((244, 470, 436, 726), outline=(214, 186, 146), width=3)

    p.ellipse((392, 570, 548, 730), fill=(214, 122, 46))
    p.ellipse((392, 570, 548, 730), outline=(176, 88, 32), width=4)

    head = (224, 166, 480, 422)
    p.poly([(300, 200), (322, 104), (392, 170)], fill=(214, 122, 46))
    p.poly([(312, 186), (326, 128), (368, 168)], fill=(242, 156, 168))
    p.poly([(252, 196), (180, 158), (214, 240)], fill=(206, 114, 42))
    p.poly([(242, 198), (200, 172), (218, 228)], fill=(240, 150, 162))

    p.ellipse(head, fill=(232, 140, 58), outline=(186, 94, 32), width=5)
    soft_ellipse(img, (250, 186, 452, 330), (250, 176, 96), alpha=100, blur=34)
    p.line([(240, 382), (232, 300), (270, 206)], fill=(255, 240, 210, 120), width=4)
    p.line([(198, 470), (192, 562), (210, 646)], fill=(255, 244, 214, 90), width=5)
    p.ellipse((300, 342, 404, 414), fill=(246, 220, 176))
    soft_ellipse(img, (316, 356, 392, 400), (252, 232, 196), alpha=110, blur=16)

    for eye in [(250, 266, 348, 352), (368, 266, 466, 352)]:
        p.ellipse(eye, fill=(44, 92, 52), outline=(26, 54, 32), width=3)
        ex0, ey0, ex1, ey1 = eye
        p.ellipse((ex0 + 4, ey0 + 4, ex1 - 4, ey1 - 4), fill=(126, 198, 110))
        p.ellipse((ex0 + 8, ey0 + 7, ex1 - 8, ey1 - 16), fill=(166, 222, 132))
        pcx = ex0 + (ex1 - ex0) * 0.36
        p.ellipse((pcx - 12, ey0 + 14, pcx + 12, ey1 - 12), fill=(16, 24, 18))
        p.ellipse((ex0 + 10, ey0 + 8, ex0 + 30, ey0 + 28), fill=(255, 255, 252, 235))
        p.ellipse((ex0 + 14, ey1 - 70, ex0 + 24, ey1 - 60), fill=(255, 255, 252, 150))
        p.ellipse((pcx - 6, ey1 - 28, pcx + 6, ey1 - 18), fill=(255, 255, 250, 120))
        p.arc((ex0 + 2, ey1 - 20, ex1 - 2, ey1 + 6), 200, 340, fill=(120, 182, 104), width=3)

    p.arc((248, 226, 350, 292), 205, 335, fill=(168, 82, 30), width=8)
    p.arc((366, 226, 468, 292), 205, 335, fill=(168, 82, 30), width=8)
    p.line([(286, 250), (322, 236)], fill=(150, 74, 26), width=5)
    p.line([(394, 236), (430, 250)], fill=(150, 74, 26), width=5)
    p.arc((336, 224, 380, 250), 200, 340, fill=(150, 74, 26), width=4)

    soft_ellipse(img, (246, 342, 302, 398), (246, 138, 148), alpha=95, blur=20)
    soft_ellipse(img, (414, 342, 470, 398), (246, 138, 148), alpha=95, blur=20)
    sx = 470
    p.poly([(sx, 226), (sx + 9, 246), (sx - 9, 246)], fill=(188, 226, 240, 225))
    p.ellipse((sx - 10, 242, sx + 10, 264), fill=(188, 226, 240, 225))
    p.ellipse((sx - 4, 250, sx + 2, 258), fill=(255, 255, 255, 210))

    p.poly([(336, 350), (368, 350), (352, 368)], fill=(238, 146, 164))
    p.ellipse((342, 350, 362, 360), fill=(248, 172, 186))
    p.ellipse((344, 374, 362, 392), fill=(150, 70, 58), outline=(92, 40, 32), width=2)
    p.ellipse((347, 377, 359, 387), fill=(178, 92, 78))

    for y, x1 in [(350, 236), (362, 232), (376, 240)]:
        p.line([(332, y + 8), (x1, y - 6)], fill=(252, 246, 236, 170), width=2)
        p.line([(372, y + 8), (472 + (x1 - 236) * -1, y - 6)], fill=(252, 246, 236, 170), width=2)

    soft_ellipse(img, (304, 216, 408, 250), (0, 0, 0), alpha=70, blur=12)
    paste_rotated(img, make_keycap(60, 46, letter="ESC", size=15), (354, 216), -18)

    p.line([(462, 470), (508, 414)], fill=(218, 126, 48), width=64)
    p.ellipse((456, 326, 568, 448), fill=(236, 148, 68), outline=(182, 92, 32), width=4)
    soft_ellipse(img, (470, 340, 556, 400), (252, 184, 108), alpha=110, blur=18)
    p.ellipse((486, 388, 542, 428), fill=(242, 150, 164), outline=(206, 108, 124), width=2)
    for pad in [(474, 350, 500, 372), (502, 344, 528, 366),
                (528, 348, 554, 370), (554, 358, 576, 380)]:
        p.ellipse(pad, fill=(244, 158, 172), outline=(204, 112, 128), width=2)


def draw_planted_paw(img):
    add_shadow(img, lambda p, c: p.ellipse((200, 780, 350, 900), fill=c),
               alpha=140, blur=16, offset=(0, 8))
    p = Pen(img)
    p.ellipse((196, 760, 344, 892), fill=(232, 140, 58), outline=(180, 90, 32), width=4)
    soft_ellipse(img, (214, 774, 320, 840), (250, 172, 96), alpha=105, blur=18)
    for toe in [(214, 812, 252, 862), (252, 818, 292, 872), (292, 814, 332, 866)]:
        p.ellipse(toe, fill=(240, 148, 66), outline=(186, 96, 34), width=2)
        p.ellipse((toe[0] + 8, toe[1] + 12, toe[2] - 8, toe[1] + 30), fill=(244, 154, 168))
    p.ellipse((238, 852, 306, 892), fill=(246, 160, 172), outline=(206, 112, 128), width=2)


def draw_flying_keys(img):
    p = Pen(img)
    soft_ellipse(img, (612, 666, 670, 698), (0, 0, 0), alpha=90, blur=10)
    soft_ellipse(img, (718, 692, 776, 722), (0, 0, 0), alpha=80, blur=10)
    soft_ellipse(img, (818, 658, 874, 688), (0, 0, 0), alpha=80, blur=10)
    for (x0, y0), (x1, y1) in [((600, 700), (640, 664)), ((742, 706), (748, 686)), ((838, 690), (846, 660))]:
        p.line([(x0, y0), (x1, y1)], fill=(255, 244, 220, 90), width=4)
    paste_rotated(img, make_keycap(30, 26, size=11), (640, 650), 24)
    paste_rotated(img, make_keycap(32, 28, size=11), (746, 676), -16)
    paste_rotated(img, make_keycap(28, 24, size=10), (846, 640), 34)


def add_vignette(img):
    vig = Image.new("L", img.size, 255)
    d = ImageDraw.Draw(vig)
    d.ellipse([-120 * S, -140 * S, (W + 120) * S, (W + 120) * S], fill=0)
    vig = vig.filter(ImageFilter.GaussianBlur(120))
    alpha = vig.point(lambda v: int(v * 0.5))
    overlay = Image.new("RGBA", img.size, (4, 8, 16, 0))
    overlay.putalpha(alpha)
    img.alpha_composite(overlay)


def main():
    img = Image.new("RGBA", (CW, CW), (8, 14, 26, 255))
    draw_wall(img)
    draw_window(img)
    draw_desk(img)
    draw_monitor(img)
    draw_screen_spill(img, 1.0)
    draw_keyboard(img)
    draw_cat(img)
    draw_planted_paw(img)
    draw_flying_keys(img)
    draw_screen_spill(img, 0.45)
    add_vignette(img)

    out = img.convert("RGB").resize((W, W), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    out.save("/output/entry.png", "PNG")


if __name__ == "__main__":
    main()
