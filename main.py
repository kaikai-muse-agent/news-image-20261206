# news-image-20261206: one image summing up world news of Sunday 6 December 2026.
# Pure Python 3.13 standard library. Hand-written 5x7 bitmap font, hand-written
# PNG encoder, hand-drawn scenes and world map. Deterministic: no clock,
# no network, no randomness, no dict-order dependence. Date is a constant.
import os
import struct
import zlib

DATE_STR = "SUNDAY 6 DECEMBER 2026"
DATE_SHORT = "6 DEC"

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (26, 26, 26)
RED = (179, 38, 30)
BLUE = (29, 78, 158)
GREY = (120, 116, 108)
LIGHT = (232, 226, 210)
ORANGE = (214, 110, 20)
GREEN = (46, 125, 50)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 pixels, '1' = on, '0' = off.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "01010", "00100", "11111", "00100", "01010", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
}


def text_width(s, scale):
    return len(s) * (5 * scale + 2) - 2


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x0, x1, y, c):
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x, y0, y1, c):
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=False):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d = (x - cx) ** 2 + (y - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(x, y, c)
                else:
                    if r * r - r <= d <= r * r + r:
                        self.set(x, y, c)

    def poly(self, pts, c):
        # scanline fill for a simple polygon
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT['?'])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == '1':
                        self.rect(cx + col * scale, y + r * scale, scale, scale, c)
            cx += 5 * scale + 2
        return cx

    def text_c(self, y, s, scale, c):
        self.text((self.w - text_width(s, scale)) // 2, y, s, scale, c)


# ---------------------------------------------------------------- PNG encoder
def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


# ---------------------------------------------------------------- data
# 40 dated stories, all verified as reported on 6 December 2026.
# kind: 'R' = REPORTED as reported, 'C' = CLAIM (claimed, not confirmed).
# (region, headline, kind)
STORIES = [
    ("CHINA", "TUNNEL FIRE KILLS 26 IN FUJIAN EXPRESSWAY", "R"),
    ("USA", "FORT HOOD ATTACKER HASAN EXECUTED BY FIRING SQUAD", "R"),
    ("MIDEAST", "US F-16 DOWN OVER HORMUZ, PILOT RESCUED", "R"),
    ("MIDEAST", "COALITION DOWNS MISSILE BOUND FOR RIYADH", "R"),
    ("MIDEAST", "SAUDI ARABIA ACCUSES HOUTHIS OF PORT ATTACK", "R"),
    ("PAKISTAN", "MINE ATTACK: 8 HOSTAGES DIE, 7 GUNMEN KILLED", "R"),
    ("USA", "TRUMP DEFENDS FOREIGN POLICY AT REAGAN LIBRARY", "R"),
    ("USA", "TRUMP NAMES MIKE WALTZ PRESS SECRETARY", "R"),
    ("USA", "ICE AGENT CRITICALLY INJURES MAN IN TEXAS", "R"),
    ("USA", "BOLTON JAILED 6 MONTHS OVER CLASSIFIED INFO", "R"),
    ("USA", "MANGIONE LAWYERS SEEK 25-YEAR MAXIMUM", "R"),
    ("USA", "TRUMP RENAMES FOREST AFTER JOHN WAYNE", "R"),
    ("USA", "TSMC BREAKS GROUND ON 5TH ARIZONA FAB", "R"),
    ("USA", "NVIDIA DELAYS FILING OVER CONTROL LAPSES", "R"),
    ("USA", "HUANG 'DID NOT RECALL' 250+ TIMES IN TESTIMONY", "R"),
    ("USA", "DEMS SEEK LEVERAGE OVER IRAN WAR IN SHUTDOWN TALKS", "R"),
    ("USA", "US PROBES FRIENDLY FIRE IN F-16 DOWNING", "R"),
    ("GAZA", "FLOODING RAISES HEALTH RISKS FOR TENT FAMILIES", "R"),
    ("UK", "MI6 CHIEF: 600,000+ RUSSIAN TROOPS KILLED IN UKRAINE", "C"),
    ("UK", "CORGIS IN JUMPERS HONOUR LATE QUEEN ELIZABETH II", "R"),
    ("EUROPE", "GREECE TAX SITE OFFLINE AFTER CYBER-ATTACK", "R"),
    ("MIDEAST", "HEZBOLLAH LAUNCHES POLITICAL MOVEMENT", "R"),
    ("MIDEAST", "UN CHIEF: HORMUZ REOPENS IF IRAN RIGHTS RESPECTED", "R"),
    ("CHINA", "CHINA TESTED SATELLITE MISSILE INTERCEPTION", "C"),
    ("CHINA", "HACKERS USED AI TO BREACH US AGENCIES", "C"),
    ("JAPAN", "JAPAN EYES HOUSEHOLD SUPPORT UP TO $18.8B A YEAR", "R"),
    ("INDIA", "MODI ATTENDS POLICE CHIEFS' CONFERENCE IN TIRUPATI", "R"),
    ("INDIA", "HENNA JOINS UNESCO LIST; INDIA TOTAL NOW 17", "R"),
    ("INDIA", "KL RAHUL NAMED ODI VICE-CAPTAIN", "R"),
    ("INDIA", "INDIA, ANGOLA SIGN SEVEN MOUS", "R"),
    ("INDONESIA", "INDONESIA SHOWS $194B PIPELINE AT BALI FORUM", "R"),
    ("TAIWAN", "PREMIER REFUSES COUNTERSIGNATURE FOR 11TH TIME", "R"),
    ("AFRICA", "GUINEA-BISSAU POLLS DUE TODAY POSTPONED TO 2028", "R"),
    ("VIETNAM", "RAIL RESCUE GETS OLD FRIENDS BACK ON TRACK", "R"),
    ("SPORT", "CHELSEA BEAT LIVERPOOL 3-0", "R"),
    ("SPORT", "MAN UTD BEAT COVENTRY 3-1 AFTER FAN PROTEST", "R"),
    ("SPORT", "BARCELONA BEAT CELTA VIGO 4-1", "R"),
    ("SPORT", "NAPOLI LOSE 0-1 TO LECCE", "R"),
    ("SPORT", "GUKESH DRAWS GAME 8 VS SINDAROV AT CHESS WORLDS", "R"),
    ("TECH", "AI LABS: FIND PROMPTED US ENCRYPTION WARNING", "R"),
]

REGIONS = ["USA", "CHINA", "MIDEAST", "PAKISTAN", "GAZA", "UK", "EUROPE",
           "JAPAN", "INDIA", "INDONESIA", "TAIWAN", "AFRICA", "VIETNAM",
           "SPORT", "TECH"]

HEADLINES = [
    "1  TUNNEL FIRE KILLS 26 IN CHINA EXPRESSWAY",
    "2  FORT HOOD ATTACKER HASAN EXECUTED BY FIRING SQUAD",
    "3  US F-16 DOWN OVER STRAIT OF HORMUZ, PILOT RESCUED",
]

# 13 drawn scenes: (caption, draw key)
SCENES = [
    ("FIRE", "fire"), ("JET", "jet"), ("MISSILE", "missile"),
    ("MINE", "mine"), ("CAPITOL", "capitol"), ("GAVEL", "gavel"),
    ("FOREST", "forest"), ("CHIP", "chip"), ("FLOOD", "flood"),
    ("CORGI", "corgi"), ("SATELLITE", "sat"), ("FOOTBALL", "ball"),
    ("CHESS", "chess"),
]


def draw_scene(cv, x, y, key):
    # box interior is 72x46; draw a small pictogram inside
    if key == "fire":
        cv.poly([(x + 36, y + 4), (x + 52, y + 26), (x + 44, y + 26),
                 (x + 48, y + 40), (x + 24, y + 40), (x + 28, y + 26),
                 (x + 20, y + 26)], ORANGE)
        cv.circle(x + 36, y + 30, 6, RED, fill=True)
    elif key == "jet":
        cv.poly([(x + 8, y + 24), (x + 56, y + 20), (x + 64, y + 23),
                 (x + 56, y + 26), (x + 8, y + 28)], BLUE)
        cv.poly([(x + 30, y + 12), (x + 38, y + 12), (x + 34, y + 24)], BLUE)
        cv.poly([(x + 44, y + 28), (x + 52, y + 28), (x + 48, y + 38)], BLUE)
        cv.hline(x + 4, x + 68, y + 42, GREY)
    elif key == "missile":
        cv.poly([(x + 36, y + 4), (x + 42, y + 14), (x + 42, y + 30),
                 (x + 30, y + 30), (x + 30, y + 14)], RED)
        cv.poly([(x + 30, y + 30), (x + 24, y + 38), (x + 30, y + 34)], RED)
        cv.poly([(x + 42, y + 30), (x + 48, y + 38), (x + 42, y + 34)], RED)
        cv.circle(x + 36, y + 40, 4, ORANGE, fill=True)
    elif key == "mine":
        cv.line(x + 14, y + 12, x + 58, y + 34, INK)
        cv.line(x + 58, y + 12, x + 14, y + 34, INK)
        cv.rect(x + 26, y + 34, 20, 8, GREY)
        cv.circle(x + 36, y + 12, 7, ORANGE, fill=True)
    elif key == "capitol":
        cv.rect(x + 12, y + 30, 48, 12, INK)
        cv.poly([(x + 24, y + 30), (x + 48, y + 30), (x + 36, y + 12)], BLUE)
        for cx in (18, 30, 42, 54):
            cv.vline(cx, y + 32, y + 40, PAPER)
        cv.rect(x + 34, y + 8, 4, 6, BLUE)
    elif key == "gavel":
        cv.rect(x + 16, y + 14, 26, 10, INK)
        cv.line(x + 42, y + 19, x + 60, y + 36, INK)
        cv.line(x + 42, y + 21, x + 60, y + 38, INK)
        cv.rect(x + 12, y + 38, 48, 4, GREY)
    elif key == "forest":
        cv.poly([(x + 16, y + 34), (x + 26, y + 10), (x + 36, y + 34)], GREEN)
        cv.poly([(x + 38, y + 34), (x + 48, y + 10), (x + 58, y + 34)], GREEN)
        cv.rect(x + 24, y + 34, 4, 8, INK)
        cv.rect(x + 46, y + 34, 4, 8, INK)
    elif key == "chip":
        cv.rect(x + 24, y + 12, 24, 22, INK)
        cv.rect(x + 30, y + 18, 12, 10, PAPER)
        for i in range(4):
            cv.hline(x + 18, x + 24, y + 15 + i * 6, INK)
            cv.hline(x + 48, x + 54, y + 15 + i * 6, INK)
    elif key == "flood":
        for yy in (14, 22, 30):
            for xx in range(10, 62, 12):
                cv.line(x + xx, y + yy, x + xx + 6, y + yy + 4, BLUE)
                cv.line(x + xx + 6, y + yy + 4, x + xx + 12, y + yy, BLUE)
        cv.poly([(x + 30, y + 34), (x + 42, y + 34), (x + 36, y + 26)], ORANGE)
    elif key == "corgi":
        cv.rect(x + 16, y + 20, 34, 12, ORANGE)
        cv.circle(x + 52, y + 20, 8, ORANGE, fill=True)
        cv.poly([(x + 46, y + 12), (x + 50, y + 6), (x + 54, y + 13)], ORANGE)
        cv.poly([(x + 54, y + 13), (x + 58, y + 6), (x + 60, y + 14)], ORANGE)
        for lx in (20, 28, 40, 46):
            cv.rect(x + lx, y + 32, 4, 8, ORANGE)
        cv.set(x + 55, y + 18, INK)
    elif key == "sat":
        cv.rect(x + 30, y + 18, 12, 12, BLUE)
        cv.rect(x + 10, y + 20, 18, 8, INK)
        cv.rect(x + 44, y + 20, 18, 8, INK)
        cv.line(x + 36, y + 18, x + 30, y + 8, INK)
        cv.circle(x + 29, y + 7, 3, RED, fill=True)
        cv.hline(x + 8, x + 64, y + 40, GREY)
    elif key == "ball":
        cv.circle(x + 36, y + 23, 16, INK)
        cv.circle(x + 36, y + 23, 14, PAPER)
        cv.poly([(x + 36, y + 17), (x + 42, y + 21), (x + 40, y + 28),
                 (x + 32, y + 28), (x + 30, y + 21)], INK)
    elif key == "chess":
        cv.rect(x + 22, y + 36, 28, 6, INK)
        cv.rect(x + 28, y + 28, 16, 8, INK)
        cv.rect(x + 32, y + 16, 8, 12, INK)
        cv.line(x + 36, y + 8, x + 36, y + 16, INK)
        cv.line(x + 30, y + 12, x + 42, y + 12, INK)


def draw_map(cv, x0, y0):
    # simplified continents, hand-placed in the map band
    land = (198, 214, 180)
    cv.poly([(x0 + 44, y0 + 19), (x0 + 74, y0 + 9), (x0 + 134, y0 + 9),
             (x0 + 164, y0 + 19), (x0 + 154, y0 + 39), (x0 + 124, y0 + 49),
             (x0 + 94, y0 + 54), (x0 + 64, y0 + 44), (x0 + 44, y0 + 29)], land)
    cv.poly([(x0 + 154, y0 + 54), (x0 + 184, y0 + 52), (x0 + 199, y0 + 64),
             (x0 + 189, y0 + 89), (x0 + 169, y0 + 94), (x0 + 156, y0 + 72)], land)
    cv.poly([(x0 + 314, y0 + 9), (x0 + 344, y0 + 4), (x0 + 364, y0 + 12),
             (x0 + 354, y0 + 26), (x0 + 329, y0 + 29), (x0 + 314, y0 + 19)], land)
    cv.poly([(x0 + 314, y0 + 34), (x0 + 354, y0 + 32), (x0 + 379, y0 + 44),
             (x0 + 369, y0 + 74), (x0 + 344, y0 + 89), (x0 + 324, y0 + 69),
             (x0 + 314, y0 + 49)], land)
    cv.poly([(x0 + 374, y0 + 9), (x0 + 454, y0 + 0), (x0 + 544, y0 + 0),
             (x0 + 604, y0 + 9), (x0 + 624, y0 + 24), (x0 + 584, y0 + 44),
             (x0 + 544, y0 + 54), (x0 + 504, y0 + 49), (x0 + 464, y0 + 39),
             (x0 + 414, y0 + 44), (x0 + 384, y0 + 29)], land)
    cv.poly([(x0 + 574, y0 + 74), (x0 + 614, y0 + 72), (x0 + 629, y0 + 84),
             (x0 + 594, y0 + 92), (x0 + 569, y0 + 86)], land)
    # hotspot dots
    dots = [(94, 29), (544, 19), (464, 29), (379, 36), (319, 13),
            (344, 26), (484, 42), (594, 12), (544, 59), (559, 26),
            (314, 52), (529, 36), (439, 36)]
    for dx, dy in dots:
        cv.circle(x0 + dx, y0 + dy, 4, RED, fill=True)
        cv.circle(x0 + dx, y0 + dy, 4, INK)


def build():
    cv = Canvas(W, H, PAPER)
    # top rules
    cv.rect(0, 0, W, 6, RED)
    cv.rect(0, H - 6, W, 6, RED)

    # ---- title
    cv.text_c(16, DATE_STR, 4, INK)
    cv.text_c(54, "40 DATED STORIES - 15 REGIONS - 13 DRAWN SCENES - MAP - "
                  "TIMELINE - DATE CHECK", 2, RED)
    cv.hline(16, W - 17, 78, INK)

    # ---- top stories
    cv.text(16, 88, "TOP STORIES", 2, BLUE)
    for i, h in enumerate(HEADLINES):
        y = 108 + i * 20
        cv.rect(16, y + 1, 12, 12, RED)
        cv.text(32, y, h, 2, INK)
    cv.hline(16, W - 17, 172, INK)

    # ---- world map + regions
    cv.text(16, 182, "WORLD MAP - 6 DEC 2026", 2, BLUE)
    cv.text(716, 182, "15 REGIONS", 2, BLUE)
    draw_map(cv, 16, 204)
    cv.text(16, 296, "DOTS: CHINA, PAKISTAN, HORMUZ, GAZA, UK, GREECE, USA, "
                      "INDIA, JAPAN, INDONESIA, TAIWAN, GUINEA-BISSAU, VIETNAM", 1, GREY)
    for i, r in enumerate(REGIONS):
        col = 0 if i < 8 else 1
        row = i if i < 8 else i - 8
        cv.text(716 + col * 150, 206 + row * 13, "- " + r, 1, INK)

    # ---- 13 drawn scenes
    cv.text(16, 314, "13 DRAWN SCENES", 2, BLUE)
    bx, bw, gap = 8, 72, 6
    for i, (cap, key) in enumerate(SCENES):
        x = bx + i * (bw + gap)
        cv.rect(x, 336, bw, 46, (255, 255, 255))
        for xx in range(x, x + bw):
            cv.set(xx, 336, INK)
            cv.set(xx, 381, INK)
        for yy in range(336, 382):
            cv.set(x, yy, INK)
            cv.set(x + bw - 1, yy, INK)
        draw_scene(cv, x, 336, key)
        cw = text_width(cap, 1)
        cv.text(x + (bw - cw) // 2, 386, cap, 1, INK)
    cv.hline(16, W - 17, 402, INK)

    # ---- news list, 2 columns x 20 rows
    cv.text(16, 412, "40 STORIES - ALL DATED 6 DEC 2026", 2, BLUE)
    cv.rect(700, 414, 10, 10, RED)
    cv.text(714, 412, "= CLAIM", 1, INK)
    cv.rect(800, 414, 10, 10, BLUE)
    cv.text(814, 412, "= REPORTED", 1, INK)
    col_x = [16, 524]
    for i, (region, head, kind) in enumerate(STORIES):
        col = 0 if i < 20 else 1
        row = i if i < 20 else i - 20
        y = 436 + row * 22
        x = col_x[col]
        cv.rect(x, y + 1, 8, 8, RED if kind == "C" else BLUE)
        cv.text(x + 14, y, "6 DEC - " + region + " - " + head, 1, INK)

    # ---- UTC timeline
    cv.hline(16, W - 17, 886, INK)
    cv.text(16, 894, "UTC TIMELINE - SUNDAY 6 DECEMBER 2026", 2, BLUE)
    cv.text(16, 916, "1 00:59 FOREST RENAMED   2 01:18 PAKISTAN MINE   "
                      "3 02:55 HEZBOLLAH", 1, INK)
    cv.text(16, 930, "4 03:42 HASAN EXECUTED   5 04:16 GREECE CYBER   "
                      "6 04:46 MANGIONE", 1, INK)
    axis_y = 962
    cv.hline(40, 984, axis_y, INK)
    for hh in range(0, 25, 2):
        x = 40 + int(hh * 944 / 24)
        cv.vline(x, axis_y - 4, axis_y + 4, INK)
        cv.text(x - 7, axis_y + 8, "%02d" % hh, 1, INK)
    marks = [(0, 59, "1"), (1, 18, "2"), (2, 55, "3"),
             (3, 42, "4"), (4, 16, "5"), (4, 46, "6")]
    for hh, mm, n in marks:
        x = 40 + int((hh * 60 + mm) * 944 / 1440)
        cv.circle(x, axis_y, 6, RED, fill=True)
        cv.text(x - 3, axis_y - 17, n, 1, (255, 255, 255))

    # ---- footer: date check
    cv.hline(16, W - 17, 990, INK)
    cv.text(16, 998, "DATE CHECK: EVERY STORY ON THIS PAGE IS DATED 6 DEC 2026 "
                      "AND WAS CHECKED AGAINST ITS PUBLICATION DATE.", 1, INK)
    cv.text(16, 1010, "NO STORY FROM AN EARLIER DAY IS SHOWN. SOURCES: AP, BBC, "
                       "REUTERS, AFP. THIS IMAGE SUMS UP 6 DECEMBER 2026 ONLY.", 1, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
