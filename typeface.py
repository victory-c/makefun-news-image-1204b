"""Read the horizontal outlines and metrics of bundled TrueType faces."""
import struct
from functools import lru_cache


class Face:
    def __init__(self, path):
        self.data = path.read_bytes()
        self.tables = {}
        for i in range(self.read(">H", 4)[0]):
            name, _, offset, _ = self.read(">4sIII", 12 + i * 16)
            self.tables[name] = offset
        head = self.tables[b"head"]
        self.units, = self.read(">H", head + 18)
        self.long_locations = self.read(">h", head + 50)[0] == 1
        self.metric_count, = self.read(">H", self.tables[b"hhea"] + 34)
        cmap = self.tables[b"cmap"]
        for i in range(self.read(">H", cmap + 2)[0]):
            _, _, relative = self.read(">HHI", cmap + 4 + 8 * i)
            offset = cmap + relative
            if self.read(">H", offset)[0] == 4:
                break
        else:
            raise ValueError("Font has no Unicode BMP character map")
        count = self.read(">H", offset + 6)[0] // 2
        ends = self.read(f">{count}H", offset + 14)
        starts = self.read(f">{count}H", offset + 16 + 2 * count)
        offsets = offset + 16 + 6 * count
        deltas = self.read(f">{count}h", offset + 16 + 4 * count)
        ranges = self.read(f">{count}H", offsets)
        self.characters = {}
        for index, (start, end, delta, address) in enumerate(zip(starts, ends, deltas, ranges)):
            for code in range(start, end + 1):
                glyph = self.read(">H", offsets + 2 * (index + code - start) + address)[0] if address else code
                if glyph or not address:
                    self.characters[chr(code)] = (glyph + delta) & 65535

    def read(self, fmt, offset):
        return struct.unpack_from(fmt, self.data, offset)

    @lru_cache(maxsize=512)
    def advance(self, character):
        index = min(self.characters[character], self.metric_count - 1)
        return self.read(">H", self.tables[b"hmtx"] + 4 * index)[0]

    @lru_cache(maxsize=512)
    def outline(self, glyph):
        location = self.tables[b"loca"]
        if self.long_locations:
            start, end = self.read(">II", location + 4 * glyph)
        else:
            start, end = (2 * value for value in self.read(">HH", location + 2 * glyph))
        if start == end:
            return []
        offset = self.tables[b"glyf"] + start
        count, = self.read(">h", offset)
        offset += 10
        if count < 0:
            return self.components(offset)
        endpoints = self.read(f">{count}H", offset)
        offset += 2 * count
        offset += 2 + self.read(">H", offset)[0]
        flags = []
        while len(flags) <= endpoints[-1]:
            flag = self.data[offset]
            offset += 1
            copies = self.data[offset] + 1 if flag & 8 else 1
            offset += bool(flag & 8)
            flags.extend([flag] * copies)
        axes = []
        for short, same in ((2, 16), (4, 32)):
            axis = []
            value = 0
            for flag in flags:
                if flag & short:
                    value += self.data[offset] * (1 if flag & same else -1)
                    offset += 1
                elif not flag & same:
                    value += self.read(">h", offset)[0]
                    offset += 2
                axis.append(value)
            axes.append(axis)
        points = list(zip(*axes, (bool(flag & 1) for flag in flags)))
        return [self.curve(points[a:b + 1]) for a, b in zip([0] + [e + 1 for e in endpoints], endpoints)]

    def components(self, offset):
        shapes = []
        more = True
        while more:
            flags, glyph = self.read(">HH", offset)
            offset += 4
            if not flags & 2 or flags & (8 | 64 | 128):
                raise ValueError("Expected a translated TrueType component")
            fmt = ">hh" if flags & 1 else ">bb"
            dx, dy = self.read(fmt, offset)
            offset += struct.calcsize(fmt)
            shapes.extend([[(x + dx, y + dy) for x, y in contour] for contour in self.outline(glyph)])
            more = bool(flags & 32)
        return shapes

    @staticmethod
    def curve(points):
        expanded = []
        for a, b in zip(points, points[1:] + points[:1]):
            expanded.append(a)
            if not (a[2] or b[2]):
                expanded.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, True))
        start = next(i for i, point in enumerate(expanded) if point[2])
        expanded = expanded[start:] + expanded[:start + 1]
        result = []
        for i, (x, y, on_curve) in enumerate(expanded[:-1]):
            if on_curve:
                result.append((x, y))
            else:
                ax, ay, _ = expanded[i - 1]
                bx, by, _ = expanded[i + 1]
                for step in range(1, 9):
                    t = step / 9
                    u = 1 - t
                    result.append((u*u*ax + 2*u*t*x + t*t*bx, u*u*ay + 2*u*t*y + t*t*by))
        return result

    def width(self, text, size, tracking=0):
        return sum(self.advance(c) for c in text) * size / self.units + tracking * max(0, len(text) - 1)

    def draw(self, canvas, text, x, baseline, size, color, tracking=0):
        scale = size / self.units
        for character in text:
            shapes = self.outline(self.characters[character])
            canvas.contours([[(x + a * scale, baseline - b * scale) for a, b in contour]
                             for contour in shapes], color)
            x += self.advance(character) * scale + tracking
