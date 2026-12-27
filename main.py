#!/usr/bin/env python3
"""The wordless rescue: a tiny determined hamster hauls a giant croissant
across a cozy kitchen table. Pure stdlib, hand-drawn primitives."""
import math, os, struct, zlib

W = H = 1024
S = 2

class Canvas:
    def __init__(self):
        self.w, self.h = W * S, H * S
        self.px = bytearray(self.w * self.h * 3)
    def put(self, x, y, c, a=1.0):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            if a >= 1.0:
                self.px[i:i+3] = bytes(c)
            else:
                for k in range(3):
                    self.px[i+k] = int(self.px[i+k] * (1-a) + c[k] * a)
    def rect(self, x0, y0, x1, y1, c, a=1.0):
        for y in range(int(y0*S), int(y1*S)):
            for x in range(int(x0*S), int(x1*S)):
                self.put(x, y, c, a)
    def ellipse(self, cx, cy, rx, ry, c, a=1.0, rot=0.0):
        R = max(rx, ry)
        ca, sa = math.cos(rot), math.sin(rot)
        for y in range(int((cy-R)*S), int((cy+R)*S)+1):
            for x in range(int((cx-R)*S), int((cx+R)*S)+1):
                dx, dy = x/S-cx, y/S-cy
                u, v = dx*ca + dy*sa, -dx*sa + dy*ca
                if (u/rx)**2 + (v/ry)**2 <= 1.0:
                    self.put(x, y, c, a)
    def circle(self, cx, cy, r, c, a=1.0):
        self.ellipse(cx, cy, r, r, c, a)
    def ring(self, cx, cy, rx, ry, t, c, a=1.0, rot=0.0):
        R = max(rx, ry) + t
        ca, sa = math.cos(rot), math.sin(rot)
        for y in range(int((cy-R)*S), int((cy+R)*S)+1):
            for x in range(int((cx-R)*S), int((cx+R)*S)+1):
                dx, dy = x/S-cx, y/S-cy
                u, v = dx*ca + dy*sa, -dx*sa + dy*ca
                d = math.sqrt((u/rx)**2 + (v/ry)**2)
                if abs(d - 1.0) * min(rx, ry) <= t:
                    self.put(x, y, c, a)
    def poly(self, pts, c, a=1.0):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)*S), int(max(ys)*S)+1):
            y = yy / S
            xs = []
            for i in range(len(pts)):
                x0, y0 = pts[i]; x1, y1 = pts[(i+1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs)-1, 2):
                for xx in range(int(xs[i]*S), int(xs[i+1]*S)+1):
                    self.put(xx, yy, c, a)
    def line(self, x0, y0, x1, y1, t, c, a=1.0):
        n = max(2, int(math.hypot(x1-x0, y1-y0) * S))
        for i in range(n+1):
            f = i / n
            self.circle(x0 + (x1-x0)*f, y0 + (y1-y0)*f, t/2, c, a)
    def curve(self, pts, t, c, a=1.0):
        p = [pts[0]] + list(pts) + [pts[-1]]
        for i in range(len(p)-3):
            for j in range(41):
                f = j / 40
                x = 0.5*((2*p[i+1][0]) + (-p[i][0]+p[i+2][0])*f +
                         (2*p[i][0]-5*p[i+1][0]+4*p[i+2][0]-p[i+3][0])*f*f +
                         (-p[i][0]+3*p[i+1][0]-3*p[i+2][0]+p[i+3][0])*f**3)
                y = 0.5*((2*p[i+1][1]) + (-p[i][1]+p[i+2][1])*f +
                         (2*p[i][1]-5*p[i+1][1]+4*p[i+2][1]-p[i+3][1])*f*f +
                         (-p[i][1]+3*p[i+1][1]-3*p[i+2][1]+p[i+3][1])*f**3)
                self.circle(x, y, t/2, c, a)
    def save(self, path):
        raw = bytearray()
        for y in range(H):
            raw.append(0)
            for x in range(W):
                r = g = b = 0
                for dy in range(S):
                    for dx in range(S):
                        i = ((y*S+dy)*self.w + x*S+dx) * 3
                        r += self.px[i]; g += self.px[i+1]; b += self.px[i+2]
                n = S*S
                raw += bytes((r//n, g//n, b//n))
        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data +
                    struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))
        png = (b"\x89PNG\r\n\x1a\n" +
               chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
               chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
               chunk(b"IEND", b""))
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "wb") as f:
            f.write(png)

def mix(c1, c2, f):
    return tuple(int(c1[i] + (c2[i]-c1[i])*f) for i in range(3))

def draw():
    cv = Canvas()
    # cozy kitchen wall, warm morning
    for y in range(0, 600, 4):
        cv.rect(0, y, W, y+4, mix((250, 226, 190), (240, 196, 152), y/600))
    for r in range(380, 0, -24):
        cv.circle(300, 240, r, (255, 240, 205), 0.10)
    # window left with curtains + sun
    cv.rect(84, 70, 372, 420, (150, 104, 70))
    cv.rect(102, 88, 354, 402, (196, 228, 242))
    cv.circle(288, 168, 44, (255, 240, 180))
    cv.circle(288, 168, 66, (255, 244, 200), 0.4)
    cv.ellipse(168, 150, 62, 24, (255, 255, 255), 0.9)
    cv.ellipse(216, 132, 48, 20, (255, 255, 255), 0.9)
    cv.ellipse(160, 386, 76, 30, (150, 196, 140))
    cv.ellipse(296, 392, 70, 26, (132, 184, 126))
    cv.rect(220, 88, 236, 402, (150, 104, 70))
    cv.rect(102, 236, 354, 252, (150, 104, 70))
    for x0 in (84, 316):
        cv.poly([(x0, 60), (x0+56, 60), (x0+40, 300), (x0+8, 300)], (216, 110, 96))
        for k in range(3):
            cv.line(x0+14+k*14, 72, x0+12+k*12, 290, 5, (192, 88, 76))
    cv.rect(70, 48, 386, 66, (128, 86, 56))
    # shelf right: jars, teapot silhouette, plant
    cv.rect(600, 300, 964, 316, (150, 104, 70))
    for x, c, h in [(660, (214, 90, 80), 84), (742, (240, 186, 96), 104),
                    (824, (150, 190, 140), 76)]:
        cv.rect(x-32, 300-h, x+32, 300, c)
        cv.rect(x-36, 300-h-16, x+36, 300-h, (128, 86, 56))
        cv.ellipse(x, 300-h/2, 18, h*0.30, mix(c, (255, 255, 255), 0.25))
    cv.poly([(896, 300), (952, 300), (942, 248), (906, 248)], (196, 110, 76))
    for ang, ln in [(-58, 84), (-28, 104), (4, 112), (36, 96), (64, 74)]:
        a = math.radians(ang - 90)
        x1, y1 = 924 + ln*math.cos(a), 252 + ln*math.sin(a)
        cv.curve([(924, 252), ((924+x1)/2+10, (252+y1)/2), (x1, y1)], 11, (92, 152, 92))
        cv.ellipse(x1, y1, 22, 11, (112, 172, 104), rot=a)
    # bunting across the top (plain triangles)
    cv.curve([(420, 40), (640, 96), (900, 36)], 4, (150, 110, 80))
    cols = [(216, 110, 96), (240, 186, 96), (150, 190, 140), (130, 170, 210),
            (216, 110, 96), (240, 186, 96), (150, 190, 140)]
    for i, c in enumerate(cols):
        x = 452 + i*64
        y = 52 + 30*math.sin(i/6*math.pi)
        cv.poly([(x, y), (x+48, y-4), (x+24, y+52)], c)
    # checkered tablecloth table
    cv.rect(0, 600, W, 1024, (196, 140, 92))
    for y in range(600, 1024, 4):
        cv.rect(0, y, W, y+4, mix((214, 158, 104), (176, 120, 76), (y-600)/424))
    cv.poly([(0, 600), (1024, 600), (1024, 700), (0, 700)], (250, 244, 232))
    for i in range(8):
        if i % 2 == 0:
            cv.poly([(i*128, 600), (i*128+128, 600), (i*128+128, 700), (i*128, 700)],
                    (232, 150, 130), 0.55)
    cv.rect(0, 700, W, 714, (160, 108, 68))
    for i in range(6):
        cv.line(0, 770+i*46, W, 770+i*46, 4, (150, 100, 62), 0.55)
    # giant mug + jam jar for scale (back of table)
    cv.ellipse(884, 612, 86, 18, (120, 76, 48), 0.35)
    cv.poly([(816, 470), (952, 470), (940, 606), (828, 606)], (96, 150, 190))
    cv.ellipse(884, 470, 68, 18, (130, 182, 218))
    cv.ellipse(884, 470, 54, 13, (120, 76, 48))
    cv.ring(962, 538, 30, 42, 13, (96, 150, 190))
    cv.circle(884, 540, 26, (250, 244, 232))
    cv.circle(884, 540, 15, (240, 186, 96))
    for dx in (-22, 18):
        cv.curve([(884+dx, 442), (870+dx, 404), (896+dx, 368)], 10,
                 (255, 252, 246), 0.8)
    cv.rect(452, 508, 536, 606, (206, 70, 72))
    cv.rect(444, 488, 544, 514, (240, 196, 110))
    cv.ellipse(494, 556, 24, 34, (232, 120, 110))
    cv.circle(494, 556, 11, (250, 220, 200))

    # ================= GIANT CROISSANT (right, the prize) =================
    cv.ellipse(730, 856, 300, 40, (110, 66, 40), 0.38)
    # plate it escaped from, half under it
    cv.ellipse(768, 838, 272, 46, (240, 238, 234))
    cv.ellipse(768, 830, 236, 38, (222, 220, 216))
    cv.ring(768, 832, 252, 42, 5, (170, 190, 210))
    # crescent of plump segments along an arc, fat middle, tapered tips
    segs = [  # cx, cy, rx, ry, rot
        (508, 776, 62, 44, 0.85), (562, 720, 88, 66, 0.62),
        (648, 672, 112, 88, 0.34), (756, 648, 122, 98, 0.02),
        (862, 672, 106, 84, -0.34), (940, 730, 80, 58, -0.66),
        (982, 798, 52, 38, -0.92),
    ]
    for (cx, cy, rx, ry, rot) in segs:
        cv.ellipse(cx, cy+10, rx, ry, (178, 104, 44), rot=rot)          # baked underside
        cv.ellipse(cx, cy, rx, ry, (226, 156, 74), rot=rot)             # golden body
        cv.ellipse(cx-rx*0.18, cy-ry*0.34, rx*0.62, ry*0.5,
                   (244, 192, 106), rot=rot)                            # flaky sheen
        cv.ellipse(cx-rx*0.30, cy-ry*0.48, rx*0.34, ry*0.26,
                   (252, 220, 150), rot=rot)                            # highlight
    # ridge grooves: short baked seams across each segment, not full rings
    for (cx, cy, rx, ry, rot) in segs[1:-1]:
        dx, dy = math.sin(rot), -math.cos(rot)
        cv.curve([(cx-dx*ry*0.72, cy-dy*ry*0.72), (cx+rx*0.30, cy-ry*0.18),
                  (cx+dx*ry*0.72, cy+dy*ry*0.72)], 7, (192, 118, 52), 0.8)
    # flaky crumbs on top
    for (x, y) in [(700, 596), (790, 584), (858, 620), (620, 636), (742, 622)]:
        cv.ellipse(x, y, 17, 9, (252, 224, 160), rot=0.4)
    # rope harness: two diagonal wraps over the fat middle-left segment
    cv.curve([(566, 606), (624, 664), (690, 756)], 13, (196, 158, 104))
    cv.curve([(600, 590), (656, 652), (720, 742)], 13, (186, 146, 94))
    cv.circle(566, 606, 17, (196, 158, 104))                            # knot
    cv.circle(566, 606, 9, (160, 124, 76))

    # crumb trail showing how far it has been dragged
    crumbs = [(452, 856, 13), (500, 884, 10), (566, 902, 14), (640, 918, 10),
              (726, 930, 13), (820, 922, 9), (900, 906, 12), (410, 824, 9),
              (600, 862, 8), (782, 884, 8)]
    for (x, y, r) in crumbs:
        cv.ellipse(x, y, r, r*0.66, (238, 190, 118))
        cv.ellipse(x-r*0.25, y-r*0.25, r*0.5, r*0.3, (252, 224, 160))
    # drag scrape marks on the table
    for k in range(3):
        cv.curve([(470, 836+k*22), (660, 862+k*22), (880, 850+k*20)], 5,
                 (150, 100, 62), 0.5)

    # ================= HAMSTER (left, hauling with everything) =================
    hx, hy = 296, 742
    cv.ellipse(hx+6, 884, 150, 26, (110, 66, 40), 0.4)
    # rope from knot to paws, taut with a slight sag, dashed twist marks
    cv.curve([(566, 606), (462, 652), (392, 712), (338, 762)], 14, (196, 158, 104))
    for t in range(6):
        x = 540 - t*36; y = 618 + t*24
        cv.line(x, y-8, x-12, y+8, 5, (160, 124, 76))
    # braced feet skidding, dust at heels
    cv.ellipse(hx-88, 866, 52, 24, (244, 178, 152), rot=-0.25)
    cv.ellipse(hx+34, 872, 54, 24, (244, 178, 152), rot=0.12)
    for (x, y, r) in [(168, 872, 18), (140, 892, 13), (196, 898, 11)]:
        cv.circle(x, y, r, (238, 214, 182), 0.65)
    # body leaning back hard (rotated), cream belly
    cv.ellipse(hx, hy+52, 104, 122, (232, 166, 104), rot=0.42)
    cv.ellipse(hx+30, hy+72, 72, 92, (250, 234, 210), rot=0.42)
    cv.ellipse(hx-52, hy-6, 56, 84, (214, 142, 84), rot=0.42)   # back shading
    cv.circle(hx-96, hy+118, 24, (250, 234, 210))                # tail nub
    # head, cheeks puffed with effort
    cv.circle(hx-6, hy-66, 92, (238, 178, 116))
    cv.ellipse(hx+52, hy-34, 58, 48, (250, 234, 210))            # muzzle/cheek
    cv.circle(hx+34, hy-16, 40, (252, 240, 220))                 # puffed pouch
    cv.circle(hx-44, hy-128, 34, (232, 166, 104))                # ears
    cv.circle(hx+44, hy-138, 32, (232, 166, 104))
    cv.circle(hx-44, hy-128, 19, (248, 190, 178))
    cv.circle(hx+44, hy-138, 17, (248, 190, 178))
    cv.ellipse(hx-30, hy-112, 46, 30, (250, 234, 210))           # forehead patch
    # determined face: squeezed-shut straining eye + gritted teeth
    cv.curve([(hx+6, hy-84), (hx+30, hy-72), (hx+54, hy-84)], 10, (70, 44, 34))
    cv.line(hx-2, hy-108, hx+52, hy-96, 11, (120, 76, 48))       # brow
    cv.ellipse(hx+96, hy-44, 15, 11, (226, 110, 116))            # nose
    cv.rect(hx+58, hy-6, hx+92, hy+22, (255, 255, 255))          # buck teeth
    cv.line(hx+75, hy-6, hx+75, hy+22, 4, (200, 190, 180))
    cv.line(hx+54, hy-8, hx+96, hy-8, 6, (150, 90, 70))
    cv.circle(hx-52, hy-38, 20, (248, 170, 150), 0.8)            # blush
    # sweat drops flying
    for (x, y) in [(hx-118, hy-96), (hx-138, hy-40), (hx+96, hy-128)]:
        cv.poly([(x, y-22), (x+13, y+8), (x-13, y+8)], (150, 205, 242))
        cv.circle(x, y+8, 13, (150, 205, 242))
    # tiny arms stretched to the rope, paws gripping
    cv.curve([(hx+60, hy+44), (hx+84, hy+34), (338, 762)], 34, (232, 166, 104))
    cv.curve([(hx+44, hy+86), (hx+76, hy+66), (330, 782)], 30, (222, 154, 94))
    cv.circle(338, 762, 21, (248, 198, 168))
    cv.circle(330, 784, 19, (248, 198, 168))
    for dx in (-9, 0, 9):
        cv.line(338+dx, 748, 338+dx, 762, 4, (214, 150, 120))
    # taut rope redrawn over the paws so the haul reads clearly
    cv.curve([(566, 606), (480, 662), (408, 736), (340, 764)], 14, (196, 158, 104))
    for t in range(6):
        x = 538 - t*36; y = 622 + t*24
        cv.line(x, y-8, x-12, y+8, 5, (160, 124, 76))
    cv.circle(338, 762, 20, (248, 198, 168))
    for dx in (-9, 0, 9):
        cv.line(338+dx, 748, 338+dx, 762, 4, (214, 150, 120))
    # strain motion lines behind hamster
    for k in range(4):
        y = hy-70+k*52
        cv.line(hx-168, y, hx-118, y+8, 8, (170, 120, 84), 0.7)
    return cv

if __name__ == "__main__":
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    draw().save(out)
    print("wrote", out)
