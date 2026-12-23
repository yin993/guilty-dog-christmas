#!/usr/bin/env python3
"""Caught Red-Pawed: The Guilty Dog Christmas Picture: draw entry.png.

A program that draws one funny picture: a dog caught beside a ruined Christmas dinner, trying to look innocent. Drawn with a tiny stdlib rasterizer — filled ellipses,
polygons and thick strokes on a supersampled canvas, box-downscaled,
packed as PNG with zlib. No assets, no lettering, no randomness:
two runs are byte-identical.
"""

import math
import os
import struct
import tempfile
import zlib

SIZE = 1024
SS = 2
W = SIZE * SS


class Canvas:
    def __init__(self, bg):
        self.px = bytearray(bytes(bg) * (W * W))

    def _set(self, x, y, color):
        if 0 <= x < W and 0 <= y < W:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(int(y0 * SS), int(y1 * SS)):
            for x in range(int(x0 * SS), int(x1 * SS)):
                self._set(x, y, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
            for x in range(int((cx - rx) * SS), int((cx + rx) * SS) + 1):
                dx = (x / SS - cx) / rx
                dy = (y / SS - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self._set(x, y, color)

    def polygon(self, points, color):
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        for y in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
            fy = y / SS
            nodes = []
            for i in range(len(points)):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % len(points)]
                if (y0 <= fy < y1) or (y1 <= fy < y0):
                    nodes.append(x0 + (fy - y0) / (y1 - y0) * (x1 - x0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                for x in range(int(nodes[i] * SS), int(nodes[i + 1] * SS) + 1):
                    self._set(x, y, color)

    def stroke(self, x0, y0, x1, y1, width, color):
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS))
        for s in range(steps + 1):
            t = s / steps
            self.ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t,
                         width / 2, width / 2, color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color):
        steps = 90
        prev = None
        for s in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * s / steps)
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev is not None:
                self.stroke(prev[0], prev[1], p[0], p[1], width, color)
            prev = p

    def downscale(self):
        out = bytearray(SIZE * SIZE * 3)
        for y in range(SIZE):
            for x in range(SIZE):
                for ch in range(3):
                    total = 0
                    for dy in range(SS):
                        for dx in range(SS):
                            total += self.px[((y * SS + dy) * W + x * SS + dx) * 3 + ch]
                    out[(y * SIZE + x) * 3 + ch] = total // (SS * SS)
        return bytes(out)


def png_bytes(rgb):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + rgb[y * SIZE * 3:(y + 1) * SIZE * 3]
                   for y in range(SIZE))
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def save(canvas):
    data = png_bytes(canvas.downscale())
    if len(data) > 1_048_576:
        raise ValueError(f"PNG is {len(data)} bytes, gate is at most 1 MiB")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, os.path.join(out_dir, "entry.png"))
    except BaseException:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


# Palette: Christmas dining room, golden dog, one ruined dinner.
WALL = (232, 220, 196)
FLOOR = (160, 116, 78)
FLOOR_DARK = (132, 92, 58)
FUR = (216, 164, 92)
FUR_DARK = (178, 126, 62)
FUR_LIGHT = (244, 216, 168)
CREAM = (252, 248, 238)
INK = (46, 40, 36)
PINK = (238, 158, 162)
RED = (196, 54, 50)
GREEN = (56, 122, 72)
GREEN_DARK = (40, 94, 56)
GOLD = (246, 200, 84)
TURKEY = (170, 104, 54)
TURKEY_DARK = (138, 78, 38)
GRAVY = (120, 76, 40)


def draw():
    c = Canvas(WALL)
    c.rect(0, 0, 1024, 700, WALL)
    # Christmas tree, left, slightly leaning after the incident.
    c.polygon([(120, 640), (300, 640), (210, 380)], GREEN_DARK)
    c.polygon([(140, 470), (280, 470), (212, 250)], GREEN)
    c.polygon([(162, 330), (262, 330), (214, 140)], GREEN_DARK)
    c.rect(196, 640, 228, 690, (110, 76, 48))
    for x, y, col in ((200, 560, RED), (240, 500, GOLD), (180, 430, GOLD),
                      (226, 380, RED), (204, 300, (90, 140, 220)), (218, 220, RED)):
        c.ellipse(x, y, 15, 15, col)
    c.polygon([(214, 92), (228, 128), (264, 128), (236, 150), (246, 184),
               (214, 162), (182, 184), (192, 150), (164, 128), (200, 128)], GOLD)
    c.ellipse(150, 700, 20, 20, RED)  # fallen baubles
    c.ellipse(320, 716, 16, 16, GOLD)
    # Garland and stockings on the wall.
    c.arc(640, 90, 300, 90, 15, 165, 16, GREEN)
    for x in range(380, 920, 90):
        c.ellipse(x, 150 - abs(x - 640) // 6, 13, 13, RED)
    for x in (820, 910):
        c.polygon([(x, 240), (x + 54, 240), (x + 54, 330), (x + 84, 360),
                   (x + 70, 396), (x + 10, 380), (x, 340)], RED)
        c.rect(x - 4, 232, 62, 0, CREAM)
        c.rect(x - 4, 232, x + 58, 258, CREAM)

    c.rect(0, 700, 1024, 1024, FLOOR)
    c.rect(0, 700, 1024, 728, FLOOR_DARK)
    for x in range(70, 1024, 190):
        c.stroke(x, 760, x - 45, 1024, 5, FLOOR_DARK)
    c.ellipse(590, 932, 420, 80, (140, 64, 64))
    c.ellipse(590, 932, 348, 60, (162, 82, 82))

    # Toppled dinner table edge and the ruined feast on the floor.
    c.polygon([(560, 640), (980, 600), (980, 656), (560, 700)], (150, 104, 66))
    c.stroke(600, 690, 560, 820, 26, (124, 84, 52))  # splayed leg
    c.stroke(940, 646, 990, 780, 26, (124, 84, 52))
    c.ellipse(760, 900, 250, 56, GRAVY)  # gravy lake
    c.ellipse(700, 884, 140, 36, (146, 98, 56))
    # The turkey, upside down, drumsticks in the air.
    c.ellipse(760, 830, 150, 96, TURKEY)
    c.ellipse(716, 800, 92, 58, (196, 132, 76))
    c.stroke(690, 762, 640, 680, 34, TURKEY_DARK)
    c.stroke(820, 758, 866, 672, 34, TURKEY_DARK)
    c.ellipse(632, 668, 26, 20, CREAM)  # bone ends
    c.ellipse(874, 660, 26, 20, CREAM)
    c.ellipse(760, 836, 40, 26, TURKEY_DARK)  # one bite missing, roughly
    # Scattered peas, carrots, a rolling sprout, broken plate.
    for x, y in ((560, 920), (600, 950), (920, 900), (960, 940), (660, 960)):
        c.ellipse(x, y, 13, 13, (96, 170, 84))
    for x, y in ((590, 890), (900, 960)):
        c.polygon([(x, y), (x + 64, y + 12), (x + 6, y + 26)], (236, 128, 52))
    c.ellipse(512, 876, 30, 30, (110, 180, 96))
    c.polygon([(430, 940), (510, 924), (492, 962)], CREAM)
    c.polygon([(520, 952), (576, 940), (556, 974)], CREAM)
    # Gravy paw prints from turkey to suspect.
    for x, y in ((580, 880), (500, 920)):
        c.ellipse(x, y, 22, 16, GRAVY)
        for dx, dy in ((-28, -20), (-9, -30), (9, -30), (28, -20)):
            c.ellipse(x + dx, y + dy, 8, 11, GRAVY)

    # The suspect: sitting, ears flat, gravy on the chin.
    c.arc(320, 916, 170, 62, 0, 180, 46, FUR)  # tail thumping guiltily
    c.ellipse(330, 724, 164, 198, FUR)
    c.ellipse(330, 776, 96, 138, FUR_LIGHT)
    c.stroke(296, 760, 296, 900, 52, FUR)
    c.stroke(366, 760, 366, 900, 52, FUR)
    c.ellipse(296, 910, 40, 24, FUR_LIGHT)
    c.ellipse(366, 910, 40, 24, GRAVY)  # gravy paw
    for x in (282, 296, 310, 352, 366, 380):
        c.stroke(x, 900, x, 920, 5, FUR_DARK)
    c.polygon([(300, 640), (362, 640), (348, 700), (314, 700)], RED)  # bow tie, askew
    c.ellipse(331, 668, 16, 16, (160, 40, 38))

    # Head: floppy ears, whale eye, innocent grin.
    c.ellipse(196, 500, 52, 118, FUR_DARK)
    c.ellipse(464, 500, 52, 118, FUR_DARK)
    c.ellipse(330, 486, 162, 146, FUR)
    c.ellipse(330, 556, 92, 64, FUR_LIGHT)
    c.ellipse(264, 476, 36, 42, CREAM)
    c.ellipse(396, 476, 36, 42, CREAM)
    c.ellipse(282, 484, 18, 26, (96, 64, 40))  # pupils slid toward turkey
    c.ellipse(414, 484, 18, 26, (96, 64, 40))
    c.ellipse(282, 484, 8, 15, INK)
    c.ellipse(414, 484, 8, 15, INK)
    c.ellipse(290, 468, 7, 9, CREAM)
    c.ellipse(422, 468, 7, 9, CREAM)
    c.arc(264, 424, 40, 22, 195, 345, 10, FUR_DARK)  # worried brows
    c.arc(396, 424, 40, 22, 195, 345, 10, FUR_DARK)
    c.ellipse(330, 538, 30, 22, INK)  # nose
    c.ellipse(320, 530, 10, 7, (120, 116, 120))
    c.arc(330, 552, 52, 36, 15, 165, 8, INK)  # grin
    c.polygon([(356, 584), (386, 584), (378, 632), (362, 632)], PINK)  # tongue out
    c.ellipse(330, 606, 26, 14, GRAVY)  # gravy beard
    c.ellipse(214, 548, 26, 15, (244, 192, 180))
    c.ellipse(446, 548, 26, 15, (244, 192, 180))
    # Santa hat sliding off one ear.
    c.polygon([(252, 372), (420, 330), (520, 210), (470, 190), (330, 300)], RED)
    c.stroke(238, 386, 436, 340, 40, CREAM)
    c.ellipse(512, 198, 34, 34, CREAM)
    return c


def main():
    save(draw())


if __name__ == "__main__":
    main()
