"""Small RGB drawing surface and deterministic PNG encoder."""
import math
import struct
import zlib


class Canvas:
    def __init__(self, width, height, color, scale=2):
        self.scale = scale
        self.width, self.height = width * scale, height * scale
        self.rgb = bytearray(bytes(color) * (self.width * self.height))

    def span(self, x0, x1, y, color):
        if not 0 <= y < self.height:
            return
        x0, x1 = max(x0, 0), min(x1, self.width)
        if x0 < x1:
            start = 3 * (y * self.width + x0)
            self.rgb[start:start + 3 * (x1 - x0)] = bytes(color) * (x1 - x0)

    def rect(self, x, y, w, h, color):
        s = self.scale
        left, right = round(x * s), round((x + w) * s)
        for row in range(round(y * s), round((y + h) * s)):
            self.span(left, right, row, color)

    def contours(self, shapes, color):
        s = self.scale
        edges = {}
        for contour in shapes:
            for (ax, ay), (bx, by) in zip(contour, contour[1:] + contour[:1]):
                if ay == by:
                    continue
                if ay > by:
                    ax, ay, bx, by = bx, by, ax, ay
                ax, ay, bx, by = ax * s, ay * s, bx * s, by * s
                slope = (bx - ax) / (by - ay)
                first = max(0, math.ceil(ay - 0.5))
                last = min(self.height, math.ceil(by - 0.5))
                for y in range(first, last):
                    edges.setdefault(y, []).append(ax + (y + 0.5 - ay) * slope)
        for y, crossings in edges.items():
            crossings.sort()
            for left, right in zip(crossings[::2], crossings[1::2]):
                self.span(math.ceil(left - 0.5), math.ceil(right - 0.5), y, color)

    def poly(self, points, color):
        self.contours([points], color)

    def line(self, points, width, color):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            distance = math.hypot(x1 - x0, y1 - y0)
            if distance:
                dx = (y1 - y0) * width / (2 * distance)
                dy = (x0 - x1) * width / (2 * distance)
                self.poly([(x0 + dx, y0 + dy), (x1 + dx, y1 + dy),
                           (x1 - dx, y1 - dy), (x0 - dx, y0 - dy)], color)
        for x, y in points:
            self.disc(x, y, width / 2, color)

    def disc(self, x, y, radius, color):
        self.poly([(x + radius * math.cos(i * math.tau / 40),
                    y + radius * math.sin(i * math.tau / 40))
                   for i in range(40)], color)

    def png(self):
        assert self.scale == 2
        stride = self.width * 3
        width, height = self.width // 2, self.height // 2
        rows = bytearray()
        previous = bytes(width * 3)
        for offset in range(0, len(self.rgb), stride * 2):
            top = self.rgb[offset:offset + stride]
            bottom = self.rgb[offset + stride:offset + 2 * stride]
            row = bytearray(width * 3)
            for channel in range(3):
                row[channel::3] = bytes(
                    (a + b + c + d + 2) // 4
                    for a, b, c, d in zip(top[channel::6], top[channel + 3::6],
                                           bottom[channel::6], bottom[channel + 3::6]))
            sub = bytes((v - l) & 255 for v, l in zip(row, b'\0\0\0' + row))
            up = bytes((v - p) & 255 for v, p in zip(row, previous))
            if sum(min(v, 256 - v) for v in sub) < sum(min(v, 256 - v) for v in up):
                rows.extend(b'\x01' + sub)
            else:
                rows.extend(b'\x02' + up)
            previous = row

        def chunk(kind, data):
            return (struct.pack(">I", len(data)) + kind + data
                    + struct.pack(">I", zlib.crc32(kind + data)))

        header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
                + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))
