import math
import os
import struct
import zlib

# All geometry is drawn at twice the final resolution.
S = 2
W = H = 1024
SW = W * S
SH = H * S
pixels = bytearray(SW * SH * 3)


def color(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return c


def rect(x0, y0, x1, y1, c):
    c = bytes(color(c))
    x0 = max(0, int(x0 * S))
    y0 = max(0, int(y0 * S))
    x1 = min(SW, int(x1 * S))
    y1 = min(SH, int(y1 * S))
    if x1 <= x0 or y1 <= y0:
        return
    row = c * (x1 - x0)
    for y in range(y0, y1):
        pos = (y * SW + x0) * 3
        pixels[pos:pos + len(row)] = row


def polygon(points, c):
    c = bytes(color(c))
    pts = [(float(x) * S, float(y) * S) for x, y in points]
    if len(pts) < 3:
        return
    ymin = max(0, int(math.floor(min(y for x, y in pts))))
    ymax = min(SH - 1, int(math.ceil(max(y for x, y in pts))))
    edges = list(zip(pts, pts[1:] + pts[:1]))
    for y in range(ymin, ymax + 1):
        scan = y + 0.5
        intersections = []
        for (x0, y0), (x1, y1) in edges:
            if (y0 <= scan < y1) or (y1 <= scan < y0):
                intersections.append(x0 + (scan - y0) * (x1 - x0) / (y1 - y0))
        intersections.sort()
        for i in range(0, len(intersections) - 1, 2):
            left = max(0, int(math.ceil(intersections[i] - 0.5)))
            right = min(SW, int(math.ceil(intersections[i + 1] - 0.5)))
            if right > left:
                pos = (y * SW + left) * 3
                pixels[pos:pos + (right - left) * 3] = c * (right - left)


def ellipse(cx, cy, rx, ry, c):
    c = bytes(color(c))
    cx *= S
    cy *= S
    rx *= S
    ry *= S
    if rx <= 0 or ry <= 0:
        return
    ymin = max(0, int(math.floor(cy - ry)))
    ymax = min(SH - 1, int(math.ceil(cy + ry)))
    for y in range(ymin, ymax + 1):
        q = (y + 0.5 - cy) / ry
        if abs(q) > 1:
            continue
        dx = rx * math.sqrt(max(0, 1 - q * q))
        left = max(0, int(math.ceil(cx - dx - 0.5)))
        right = min(SW, int(math.ceil(cx + dx - 0.5)))
        if right > left:
            pos = (y * SW + left) * 3
            pixels[pos:pos + (right - left) * 3] = c * (right - left)


def line(points, width, c):
    for a, b in zip(points, points[1:]):
        x0, y0 = a
        x1, y1 = b
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        if length:
            nx = -dy * width / (2 * length)
            ny = dx * width / (2 * length)
            polygon([
                (x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)
            ], c)
        ellipse(x0, y0, width / 2, width / 2, c)
    if points:
        ellipse(points[-1][0], points[-1][1], width / 2, width / 2, c)


def curve(points, c, width=1, steps=28):
    # Cubic Bezier.
    p0, p1, p2, p3 = points
    out = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        out.append((
            u ** 3 * p0[0] + 3 * u * u * t * p1[0] +
            3 * u * t * t * p2[0] + t ** 3 * p3[0],
            u ** 3 * p0[1] + 3 * u * u * t * p1[1] +
            3 * u * t * t * p2[1] + t ** 3 * p3[1]
        ))
    line(out, width, c)


INK = "#493126"
DARK = "#332720"
ORANGE = "#e9903f"
ORANGE_LIGHT = "#f3ad58"
STRIPE = "#bd612e"
CREAM = "#ffe1a1"
COFFEE = "#70402b"
COFFEE_DARK = "#503022"
TEAL = "#75b6ae"
TEAL_LIGHT = "#b9ded3"

# Warm kitchen backdrop and floor.
rect(0, 0, 1024, 1024, "#f5d9a5")
rect(0, 0, 1024, 667, "#f4dfb7")
rect(0, 635, 1024, 661, "#d5aa78")
rect(0, 661, 1024, 1024, "#d7a675")
rect(0, 661, 1024, 674, "#b98258")
line([(0, 830), (1024, 830)], 4, "#c28e62")
line([(170, 675), (110, 1024)], 3, "#c28e62")
line([(560, 675), (575, 1024)], 3, "#c28e62")
line([(925, 675), (1008, 1024)], 3, "#c28e62")

# Decorative wall tiles, kept quiet behind the main subjects.
for x in range(32, 1024, 128):
    line([(x, 493), (x, 635)], 2, "#e7c99b")
line([(0, 493), (1024, 493)], 3, "#e7c99b")
line([(0, 563), (1024, 563)], 2, "#e7c99b")

# Hanging caption sign.
line([(198, 0), (233, 57)], 5, "#9a6c4d")
line([(826, 0), (791, 57)], 5, "#9a6c4d")
rect(142, 43, 882, 150, "#8f6045")
rect(136, 36, 876, 143, INK)
rect(144, 44, 868, 135, "#fff2d2")
ellipse(162, 59, 4, 4, "#c99b65")
ellipse(850, 59, 4, 4, "#c99b65")
ellipse(162, 120, 4, 4, "#c99b65")
ellipse(850, 120, 4, 4, "#c99b65")

FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01111", "10000", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    ".": ["00000", "00000", "00000", "00000", "00000", "00110", "00110"],
    " ": ["00000"] * 7
}


def text_centered(text, cx, y, scale, c):
    width = (len(text) * 6 - 1) * scale
    x = cx - width / 2
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(x + gx * scale, y + gy * scale,
                         x + (gx + 1) * scale, y + (gy + 1) * scale, c)
        x += 6 * scale


text_centered("I WAS NOWHERE NEAR IT.", 506, 66, 5, INK)

# Soft grounding shadows.
ellipse(366, 846, 262, 47, "#bd875d")
ellipse(775, 816, 212, 48, "#bd875d")

# Coffee puddle: irregular and broad, coming toward the viewer.
puddle = [
    (654, 746), (690, 735), (738, 740), (775, 756),
    (824, 755), (851, 775), (891, 780), (904, 801),
    (944, 812), (960, 836), (946, 853), (913, 857),
    (925, 876), (913, 891), (874, 894), (855, 910),
    (810, 907), (785, 925), (745, 918), (713, 937),
    (669, 928), (637, 942), (593, 932), (559, 936),
    (528, 922), (493, 921), (475, 904), (482, 888),
    (510, 878), (509, 858), (530, 846), (545, 827),
    (580, 817), (591, 797), (621, 787), (627, 765)
]
polygon(puddle, COFFEE_DARK)
polygon([
    (658, 755), (691, 746), (736, 750), (774, 766),
    (821, 765), (845, 785), (884, 789), (895, 809),
    (937, 822), (947, 837), (935, 844), (901, 848),
    (910, 875), (901, 882), (869, 884), (852, 900),
    (807, 897), (783, 915), (744, 908), (713, 927),
    (669, 917), (636, 932), (594, 922), (561, 926),
    (532, 912), (497, 911), (485, 902), (492, 895),
    (519, 886), (519, 865), (538, 854), (552, 836),
    (588, 825), (600, 805), (629, 794), (637, 771)
], COFFEE)
curve([(566, 870), (608, 850), (660, 859), (690, 847)], "#b8794c", 8)
curve([(746, 891), (777, 880), (827, 889), (851, 875)], "#a96a45", 6)
ellipse(459, 917, 13, 8, COFFEE_DARK)
ellipse(944, 883, 10, 7, COFFEE_DARK)
ellipse(584, 956, 10, 6, COFFEE)

# Tail behind the body.
curve([(239, 762), (100, 796), (73, 675), (153, 624)], INK, 67)
curve([(239, 762), (100, 796), (73, 675), (153, 624)], ORANGE, 48)
curve([(110, 700), (121, 704), (132, 712), (143, 721)], STRIPE, 10)
curve([(135, 749), (144, 752), (156, 758), (165, 767)], STRIPE, 10)

# Upright cat body.
ellipse(357, 663, 191, 215, INK)
ellipse(357, 654, 181, 205, ORANGE)
ellipse(366, 691, 110, 144, CREAM)
ellipse(367, 681, 101, 134, "#f8c978")

# Tabby flank stripes.
polygon([(186, 585), (238, 605), (194, 620)], STRIPE)
polygon([(180, 647), (242, 666), (184, 681)], STRIPE)
polygon([(192, 711), (248, 721), (207, 744)], STRIPE)
polygon([(522, 586), (475, 610), (527, 620)], STRIPE)
polygon([(537, 650), (481, 672), (537, 684)], STRIPE)
polygon([(525, 716), (483, 729), (514, 748)], STRIPE)

# Flattened ears peek out behind the head.
polygon([(211, 343), (114, 304), (153, 398), (230, 416)], INK)
polygon([(202, 351), (132, 321), (161, 389), (221, 400)], ORANGE)
polygon([(186, 355), (150, 339), (165, 380), (199, 388)], "#d77b64")
polygon([(477, 343), (580, 305), (542, 404), (469, 416)], INK)
polygon([(482, 352), (562, 322), (533, 391), (472, 401)], ORANGE)
polygon([(497, 356), (545, 339), (528, 381), (489, 390)], "#d77b64")

# Large round head and cheeks.
ellipse(346, 432, 207, 159, INK)
ellipse(346, 426, 197, 150, ORANGE_LIGHT)
ellipse(177, 458, 36, 49, ORANGE_LIGHT)
ellipse(515, 458, 36, 49, ORANGE_LIGHT)

# Forehead and cheek stripes.
polygon([(281, 286), (309, 296), (318, 354), (298, 343)], STRIPE)
polygon([(340, 278), (359, 278), (360, 350), (342, 340)], STRIPE)
polygon([(390, 286), (411, 295), (397, 348), (380, 354)], STRIPE)
polygon([(156, 414), (216, 424), (167, 439)], STRIPE)
polygon([(155, 448), (214, 454), (169, 469)], STRIPE)
polygon([(536, 414), (477, 424), (527, 439)], STRIPE)
polygon([(538, 449), (478, 455), (525, 469)], STRIPE)

# Worried brows: high inside edges make the expression uneasy.
curve([(207, 374), (228, 348), (258, 340), (283, 352)], INK, 11)
curve([(361, 350), (385, 338), (415, 346), (439, 376)], INK, 11)

# Huge eyes looking sharply left, away from the mug.
ellipse(265, 414, 69, 62, INK)
ellipse(402, 414, 69, 62, INK)
ellipse(265, 411, 61, 54, "#fff8df")
ellipse(402, 411, 61, 54, "#fff8df")
ellipse(237, 418, 25, 35, "#879f69")
ellipse(374, 418, 25, 35, "#879f69")
ellipse(232, 418, 14, 27, DARK)
ellipse(369, 418, 14, 27, DARK)
ellipse(224, 404, 7, 8, "#ffffff")
ellipse(361, 404, 7, 8, "#ffffff")

# Muzzle, nose, anxious mouth and whiskers.
ellipse(307, 484, 61, 45, "#ffe6b3")
ellipse(381, 484, 61, 45, "#ffe6b3")
polygon([(324, 465), (364, 465), (345, 482)], INK)
polygon([(329, 467), (359, 467), (345, 477)], "#d67e72")
line([(345, 480), (345, 493)], 5, INK)
curve([(314, 502), (326, 493), (338, 493), (345, 500)], INK, 6)
curve([(345, 500), (354, 493), (366, 494), (376, 503)], INK, 6)
ellipse(298, 477, 3, 3, INK)
ellipse(286, 486, 3, 3, INK)
ellipse(392, 477, 3, 3, INK)
ellipse(404, 486, 3, 3, INK)
for pts in [
    [(286, 482), (220, 473), (159, 468), (109, 475)],
    [(286, 492), (213, 492), (155, 501), (104, 515)],
    [(288, 500), (220, 511), (173, 529), (132, 549)],
    [(404, 482), (469, 472), (532, 470), (580, 479)],
    [(404, 492), (472, 491), (537, 502), (589, 516)],
    [(403, 500), (468, 512), (515, 528), (555, 547)]
]:
    curve(pts, INK, 4)

# A tiny sweat drop sells the guilty pause.
polygon([(480, 347), (469, 366), (480, 378), (491, 366)], "#73bcb5")
ellipse(480, 365, 10, 11, "#73bcb5")
ellipse(477, 361, 3, 5, "#d9f5e8")

# Seated front leg and paw.
curve([(274, 605), (248, 664), (246, 744), (266, 794)], INK, 48)
curve([(274, 605), (248, 664), (246, 744), (266, 794)], ORANGE_LIGHT, 34)
ellipse(282, 805, 67, 38, INK)
ellipse(282, 799, 59, 30, ORANGE_LIGHT)
line([(257, 798), (258, 814)], 4, STRIPE)
line([(282, 801), (283, 817)], 4, STRIPE)
line([(307, 797), (309, 813)], 4, STRIPE)

# The other front leg reaches out, with its paw held up beside the mug.
curve([(456, 590), (504, 612), (525, 658), (550, 688)], INK, 62)
curve([(456, 590), (504, 612), (525, 658), (550, 688)], ORANGE_LIGHT, 46)
curve([(549, 687), (564, 700), (574, 686), (581, 664)], INK, 58)
curve([(549, 687), (564, 700), (574, 686), (581, 664)], ORANGE_LIGHT, 42)
ellipse(582, 649, 36, 46, INK)
ellipse(582, 644, 28, 38, ORANGE_LIGHT)
line([(568, 627), (568, 644)], 4, STRIPE)
line([(581, 621), (581, 640)], 4, STRIPE)
line([(594, 627), (594, 643)], 4, STRIPE)

# Mug handle behind its body, so the silhouette reads as a cup.
ellipse(867, 686, 96, 84, INK)
ellipse(867, 686, 77, 65, TEAL)
ellipse(868, 686, 45, 34, INK)
ellipse(868, 686, 32, 22, "#d7a675")

# Mug lying on its side: open mouth points left into the spill.
polygon([(680, 622), (841, 603), (883, 624), (897, 747),
         (875, 777), (708, 795), (673, 772)], INK)
polygon([(690, 632), (838, 614), (873, 631), (886, 744),
         (868, 766), (710, 784), (687, 765)], TEAL)
polygon([(706, 643), (842, 626), (861, 634), (870, 665),
         (713, 684)], TEAL_LIGHT)
curve([(720, 760), (770, 753), (821, 749), (868, 740)], "#4d8983", 8)

# Open oval rim, coffee visible inside; overlaps body for clarity.
ellipse(692, 708, 48, 90, INK)
ellipse(690, 706, 37, 78, "#d9eee2")
ellipse(687, 711, 27, 66, COFFEE_DARK)
ellipse(684, 718, 20, 51, COFFEE)
curve([(678, 733), (670, 758), (659, 773), (642, 784)], COFFEE_DARK, 18)
curve([(678, 733), (670, 758), (659, 773), (642, 784)], COFFEE, 11)
ellipse(659, 766, 13, 10, COFFEE)
ellipse(627, 752, 7, 6, COFFEE_DARK)
ellipse(644, 727, 5, 5, COFFEE_DARK)

# Coffee pawprints trail across the floor toward the viewer.
def pawprint(x, y, scale, angle):
    ca = math.cos(angle)
    sa = math.sin(angle)

    def dot(dx, dy, rx, ry):
        px = x + scale * (dx * ca - dy * sa)
        py = y + scale * (dx * sa + dy * ca)
        ellipse(px, py, rx * scale, ry * scale, COFFEE_DARK)

    dot(0, 10, 15, 11)
    dot(-14, -5, 6, 7)
    dot(-5, -11, 6, 7)
    dot(6, -11, 6, 7)
    dot(15, -5, 6, 7)


pawprint(419, 869, 0.75, -0.25)
pawprint(374, 922, 0.83, 0.15)
pawprint(306, 966, 0.95, -0.20)

# A couple of fresh splashes near the spill.
ellipse(607, 846, 8, 6, "#c18a5c")
ellipse(922, 814, 6, 4, "#c18a5c")

# Box-filter the supersampled RGB image.
out = bytearray(W * H * 3)
stride = SW * 3
for y in range(H):
    row0 = (2 * y) * stride
    row1 = row0 + stride
    dst = y * W * 3
    for x in range(W):
        p = row0 + 6 * x
        q = row1 + 6 * x
        for k in range(3):
            out[dst + 3 * x + k] = (
                pixels[p + k] + pixels[p + 3 + k] +
                pixels[q + k] + pixels[q + 3 + k] + 2
            ) // 4


def chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)


raw = bytearray()
for y in range(H):
    raw.append(0)
    start = y * W * 3
    raw.extend(out[start:start + W * 3])

png = (
    b"\x89PNG\r\n\x1a\n" +
    chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
    chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
    chunk(b"IEND", b"")
)

output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "."
os.makedirs(output_dir, exist_ok=True)
with open(os.path.join(output_dir, "entry.png"), "wb") as f:
    f.write(png)
