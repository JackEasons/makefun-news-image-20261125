#!/usr/bin/env python3
"""Render THE WORLD TODAY for Wednesday 25 November 2026.

A single 1024x1024 front page: 33 sourced stories (3 features, 10 small
illustrated items, 20 briefs), a big-number strip, region counts, a world
map with dots for the 13 illustrated stories, and a DATE CHECK bar.

Everything is drawn with Pillow primitives from the tables below.
Run:  python3 draw25.py   -> writes entry.png next to this file.
"""

import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MX = 24
CW = W - 2 * MX

PAPER = (251, 247, 238)
INK = (26, 26, 26)
MUTED = (96, 90, 82)
RED = (179, 38, 30)
BLUE = (29, 78, 137)
GOLD = (176, 132, 24)
RULE = (205, 198, 186)
CARD = (255, 255, 255)
SEA = (214, 230, 238)
LAND = (196, 205, 178)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

EN = "\u2014"   # em dash
MD = "\u00b7"   # middle dot
EU = "\u20ac"   # euro sign


def make_fonts():
    return {
        "mast": ImageFont.truetype(SERIF_B, 60),
        "date": ImageFont.truetype(SANS_B, 20),
        "sub": ImageFont.truetype(SANS, 11),
        "big": ImageFont.truetype(SANS_B, 26),
        "cap": ImageFont.truetype(SANS, 9),
        "region": ImageFont.truetype(SANS_B, 12),
        "fhead": ImageFont.truetype(SANS_B, 18),
        "fbody": ImageFont.truetype(SANS, 12),
        "fsrc": ImageFont.truetype(SANS_B, 9),
        "shead": ImageFont.truetype(SANS_B, 12),
        "ssrc": ImageFont.truetype(SANS_B, 8),
        "brief": ImageFont.truetype(SANS, 11),
        "briefb": ImageFont.truetype(SANS_B, 11),
        "sect": ImageFont.truetype(SANS_B, 11),
        "mapn": ImageFont.truetype(SANS_B, 8),
        "check": ImageFont.truetype(SANS, 10),
    }


def text_width(dr, s, font):
    b = dr.textbbox((0, 0), s, font=font)
    return b[2] - b[0]


def wrap_text(dr, s, font, max_w, limit=None):
    """Greedy word wrap; returns lines that each fit max_w."""
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_width(dr, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if limit is not None:
        lines = lines[:limit]
    return lines


def centred(dr, y, s, font, colour, x0=0, x1=W):
    w = text_width(dr, s, font)
    dr.text(((x0 + x1 - w) / 2, y), s, font=font, fill=colour)


def hline(dr, y, colour=RED, thick=2, x0=MX, x1=W - MX):
    dr.line([(x0, y), (x1, y)], fill=colour, width=thick)


# ------------------------------------------------------------------ data

FEATURES = [
    {
        "n": 1, "region": "AFRICA", "place": "CAIRO, EGYPT", "art": "fire",
        "lon": 31.2, "lat": 30.1,
        "head": "30 KILLED IN CAIRO FUEL TANKER FIRE",
        "body": ("A vehicle carrying petroleum products overturned and caught "
                 "fire on a ring road in Imbaba, near Cairo, late on Wednesday. "
                 "At least 30 people were killed and 25 injured; 27 vehicles "
                 "burned and the public prosecutor opened an investigation."),
        "src": "AL ARABIYA ENGLISH",
    },
    {
        "n": 2, "region": "MIDDLE EAST", "place": "STRAIT OF HORMUZ", "art": "tankers",
        "lon": 56.3, "lat": 26.5,
        "head": "IRAN SAYS TWO TANKERS HIT NAVAL MINES",
        "body": ("Tehran said two oil tankers were hit by naval mines in the "
                 "Strait of Hormuz, causing explosions and fires. The claim "
                 "came from the Revolutionary Guard and had no independent "
                 "confirmation. Oil prices rose on the news."),
        "src": "REUTERS",
    },
    {
        "n": 3, "region": "AMERICAS", "place": "WASHINGTON", "art": "tariffwall",
        "lon": -77.0, "lat": 38.9,
        "head": "TRUMP PROPOSES NEW TARIFFS ON 14 PARTNERS",
        "body": ("The White House proposed new tariffs on 14 trading partners "
                 "after an eight-month probe into excess factory capacity, "
                 "with the highest rate for China " + EN + " a 20% levy on top "
                 "of roughly 25% first-term duties. A public hearing comes first."),
        "src": "REUTERS",
    },
]

SMALL = [
    {"n": 4, "region": "AMERICAS", "place": "WASHINGTON", "art": "gdp",
     "lon": -77.0, "lat": 38.9, "head": "US ECONOMY GREW 4.3% IN Q3", "src": "REUTERS"},
    {"n": 5, "region": "EUROPE", "place": "SAVASLEYKA, RUSSIA", "art": "jets",
     "lon": 43.5, "lat": 55.5, "head": "UKRAINE HITS RUSSIAN AIR BASE", "src": "REUTERS"},
    {"n": 6, "region": "AMERICAS", "place": "CARTAGENA, COLOMBIA", "art": "siege",
     "lon": -75.5, "lat": 10.4, "head": "CARTAGENA HOSTAGE SIEGE ENDS", "src": "AP"},
    {"n": 7, "region": "GLOBAL", "place": "LONDON", "art": "pumpjack",
     "lon": -0.1, "lat": 51.5, "head": "BOEHLY SIGNS $10BN LUKOIL DEAL", "src": "REUTERS"},
    {"n": 8, "region": "OCEANIA", "place": "CANBERRA", "art": "flags",
     "lon": 149.1, "lat": -35.3, "head": "SOLOMONS SIGN SECURITY PACT", "src": "REUTERS"},
    {"n": 9, "region": "EUROPE", "place": "MOSCOW", "art": "crosses",
     "lon": 37.6, "lat": 55.8, "head": "RUSSIA'S WAR DEAD: 490,334", "src": "BBC RUSSIAN"},
    {"n": 10, "region": "MIDDLE EAST", "place": "RAS TANURA, SAUDI ARABIA", "art": "refinery",
     "lon": 50.2, "lat": 26.6, "head": "HOUTHIS CLAIM REFINERY STRIKE", "src": "REUTERS"},
    {"n": 11, "region": "MIDDLE EAST", "place": "JERUSALEM", "art": "gavel",
     "lon": 35.2, "lat": 31.8, "head": "JUDGES: DROP NETANYAHU CASE", "src": "REUTERS"},
    {"n": 12, "region": "AMERICAS", "place": "WASHINGTON", "art": "tv",
     "lon": -77.0, "lat": 38.9, "head": "JUDGE BLOCKS FCC ON ABC", "src": "CNN"},
    {"n": 13, "region": "AMERICAS", "place": "NEW YORK", "art": "candles",
     "lon": -74.0, "lat": 40.7, "head": "NASDAQ SINKS 4% IN AI ROUT", "src": "REUTERS"},
]

# Briefs: one line each, "NN " + MD + " PLACE " + EN + " headline".
BRIEFS = [
    (14, "NIGER STATE", "militants kill at least 30, burn homes"),
    (15, "BLUE NILE", "RSF drone strikes kill 19 civilians"),
    (16, "LONDON", "Poundland collapses; 600 stores, 12,000 jobs at risk"),
    (17, "DHAKA", "Bangladesh raises garment wage 36% to $139"),
    (18, "BOGOR", "nine dead, 17 trapped in flooded gold mine"),
    (19, "BRAS" + "ILIA", "US plans tariffs on Brazil, 10% on aircraft"),
    (20, "WASHINGTON", "second judge blocks birthright citizenship order"),
    (21, "NEW YORK", "Macy's parade postponed by weather, first in 100 years"),
    (22, "PYONGYANG", "North Korea expels Swiss diplomat, shuts office"),
    (23, "BEIJING", "China urges Netherlands to be fair on Nexperia"),
    (24, "WARSAW", "Poland wants no-fly zone along Ukraine border"),
    (25, "BRUSSELS", "EU Parliament backs rollback of nature laws"),
    (26, "BRUSSELS", "EU unveils " + EU + "50bn quantum and tech funds"),
    (27, "JERUSALEM", "Knesset advances Oct 7 probe over Netanyahu"),
    (28, "MOMBASA", "cult leader Mackenzie convicted of new charges"),
    (29, "LUSAKA", "first generic lenacapavir HIV drug reaches Africa"),
    (30, "ABUJA", "Nigeria seizes $227m of meth, arrests five Mexicans"),
    (31, "HONG KONG", "a year after the fire, survivors demand answers"),
    (32, "MIDDLETOWN", "Army detonates 5 tons of toxic explosives"),
    (33, "EUROPE", "Liverpool win 3-0 at Brugge; PSG held 2-2 by Roma"),
]

NUMBERS = [
    ("30", "KILLED " + MD + " 25 HURT", "CAIRO FUEL FIRE"),
    ("490,334", "RUSSIAN SOLDIERS DEAD", "SINCE FEBRUARY 2022"),
    ("4.3%", "US GDP GROWTH, Q3", "FASTEST IN 3 YEARS"),
    ("$10BN", "SECURITIES IN SWAP", "LUKOIL GLOBAL ASSETS"),
    ("600", "STORES AT RISK", "POUNDLAND COLLAPSE"),
]

REGION_LINE = ("ASIA 5 " + MD + " EUROPE 7 " + MD + " MIDDLE EAST 4 " + MD +
               " AMERICAS 9 " + MD + " AFRICA 6 " + MD + " OCEANIA 1 " + MD +
               " GLOBAL 1")

DATE_CHECK = ("DATE CHECK " + EN + " NOT 25 NOV NEWS: Hanoi hot pot blast, "
              "Shenzhou 24 launch and Huawei's 10-of-12 guilty verdict all "
              "happened 24 Nov " + MD + " Trump" + EN + "Xi" + EN + "Putin summit "
              "and COP31 no-deal were 23 Nov " + MD + " Cyclone Akvan hit 20 Nov "
              + MD + " Houthi strike on a Riyadh tower injured 11 on 24 Nov")


# ------------------------------------------------------------ illustrations
# Each painter draws inside the box (x, y, w, h) with flat shapes only.

def paint_fire(dr, x, y, w, h):
    """Cairo ring-road fire: night, flame burst, smoke, burnt cars."""
    dr.rectangle([x, y, x + w, y + h], fill=(34, 26, 22))
    cx, cy = x + w * 0.5, y + h * 0.40
    for r, col in ((36, (255, 110, 20)), (26, (255, 170, 30)), (14, (255, 225, 120))):
        pts = []
        for i in range(16):
            ang = math.pi * i / 8
            rr = r if i % 2 == 0 else r * 0.55
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        dr.polygon(pts, fill=col)
    for sx, sy, sr in ((0.16, 0.22, 10), (0.30, 0.14, 7), (0.84, 0.18, 9), (0.78, 0.42, 6)):
        dr.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr, y + h * sy + sr],
                   fill=(110, 100, 95))
    dr.rectangle([x, y + h * 0.80, x + w, y + h], fill=(18, 15, 13))
    for bx, bw, bh in ((0.08, 0.24, 0.42), (0.40, 0.20, 0.50), (0.72, 0.22, 0.44)):
        dr.rectangle([x + w * bx, y + h - h * bh, x + w * (bx + bw), y + h],
                     fill=(52, 42, 36))
        dr.rectangle([x + w * bx + 4, y + h - h * bh + 4, x + w * bx + 12,
                      y + h - h * bh + 10], fill=(255, 200, 90))


def paint_tankers(dr, x, y, w, h):
    """Hormuz: two tankers on a dark sea, one hit, mine in the water."""
    dr.rectangle([x, y, x + w, y + h], fill=(52, 86, 118))
    for i in range(3):
        yy = y + h * (0.72 + i * 0.09)
        dr.arc([x + w * 0.06, yy - 3, x + w * 0.94, yy + 5], 0, 180,
               fill=(170, 205, 225))
    dr.rectangle([x + w * 0.08, y + h * 0.48, x + w * 0.55, y + h * 0.60],
                 fill=(40, 40, 44))
    dr.rectangle([x + w * 0.12, y + h * 0.40, x + w * 0.16, y + h * 0.48],
                 fill=(40, 40, 44))
    dr.rectangle([x + w * 0.62, y + h * 0.55, x + w * 0.94, y + h * 0.64],
                 fill=(30, 30, 34))
    dr.rectangle([x + w * 0.66, y + h * 0.48, x + w * 0.70, y + h * 0.55],
                 fill=(30, 30, 34))
    cx, cy = x + w * 0.78, y + h * 0.30
    for r, col in ((18, (255, 120, 25)), (11, (255, 190, 60)), (6, (255, 235, 150))):
        pts = []
        for i in range(12):
            ang = math.pi * i / 6
            rr = r if i % 2 == 0 else r * 0.55
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        dr.polygon(pts, fill=col)
    for sx, sy, sr in ((0.72, 0.16, 7), (0.86, 0.20, 5)):
        dr.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr, y + h * sy + sr],
                   fill=(200, 200, 195))
    mx, my = x + w * 0.20, y + h * 0.82
    dr.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=(20, 20, 20))
    for i in range(8):
        ang = math.pi * i / 4
        dr.line([(mx + 5 * math.cos(ang), my + 5 * math.sin(ang)),
                 (mx + 9 * math.cos(ang), my + 9 * math.sin(ang))],
                fill=(20, 20, 20), width=2)


def paint_tariffwall(dr, x, y, w, h):
    """Tariffs: a wall of crates stamped with rates, dollar sign above."""
    dr.rectangle([x, y, x + w, y + h], fill=(238, 236, 226))
    dr.text((x + w * 0.06, y + h * 0.04), "$",
            font=ImageFont.truetype(SANS_B, 18), fill=GOLD)
    boxes = [("20%", 0.10, 0.62, BLUE), ("15%", 0.40, 0.62, RED),
             ("10%", 0.70, 0.62, BLUE)]
    for tag, bx, by, col in boxes:
        dr.rectangle([x + w * bx, y + h * by, x + w * (bx + 0.22), y + h * 0.88],
                     fill=col)
        dr.text((x + w * (bx + 0.03), y + h * (by + 0.07)), tag,
                font=ImageFont.truetype(SANS_B, 11), fill=(255, 255, 255))
    dr.rectangle([x + w * 0.22, y + h * 0.38, x + w * 0.44, y + h * 0.62],
                 fill=(210, 205, 190))
    dr.rectangle([x + w * 0.56, y + h * 0.38, x + w * 0.78, y + h * 0.62],
                 fill=(190, 185, 170))
    dr.line([(x + w * 0.06, y + h * 0.92), (x + w * 0.94, y + h * 0.92)],
            fill=INK, width=2)


def paint_gdp(dr, x, y, w, h):
    """GDP: rising line chart with the 4.3% label."""
    dr.rectangle([x, y, x + w, y + h], fill=(238, 242, 236))
    for gy in (0.25, 0.5, 0.75):
        dr.line([(x + w * 0.08, y + h * gy), (x + w * 0.94, y + h * gy)],
                fill=(210, 214, 205), width=1)
    pts = [(0.10, 0.78), (0.30, 0.66), (0.48, 0.70), (0.66, 0.48), (0.86, 0.24)]
    px = [(x + w * a, y + h * b) for a, b in pts]
    dr.line(px, fill=BLUE, width=3)
    dr.polygon([(px[-1][0], px[-1][1]), (px[-1][0] - 10, px[-1][1] - 2),
                (px[-1][0] - 2, px[-1][1] + 8)], fill=BLUE)
    for p in px:
        dr.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=RED)
    dr.text((x + w * 0.60, y + h * 0.06), "4.3%",
            font=ImageFont.truetype(SANS_B, 15), fill=RED)


def paint_jets(dr, x, y, w, h):
    """Savasleyka: jets on a runway, one hit by a blast."""
    dr.rectangle([x, y, x + w, y + h], fill=(196, 214, 232))
    dr.rectangle([x, y + h * 0.70, x + w, y + h], fill=(120, 124, 118))
    dr.line([(x + w * 0.05, y + h * 0.85), (x + w * 0.95, y + h * 0.85)],
            fill=(255, 255, 255), width=2)
    cx, cy = x + w * 0.30, y + h * 0.48
    dr.polygon([(cx - 22, cy), (cx + 24, cy - 6), (cx + 24, cy + 6)],
               fill=(70, 76, 84))
    dr.polygon([(cx - 2, cy - 4), (cx + 6, cy - 16), (cx + 12, cy - 4)],
               fill=(70, 76, 84))
    dr.polygon([(cx - 2, cy + 4), (cx + 6, cy + 16), (cx + 12, cy + 4)],
               fill=(70, 76, 84))
    bx, by = x + w * 0.74, y + h * 0.42
    for r, col in ((15, (255, 120, 25)), (9, (255, 190, 60))):
        pts = []
        for i in range(12):
            ang = math.pi * i / 6
            rr = r if i % 2 == 0 else r * 0.55
            pts.append((bx + rr * math.cos(ang), by + rr * math.sin(ang)))
        dr.polygon(pts, fill=col)
    dr.ellipse([bx - 4, by + 16, bx + 4, by + 24], fill=(60, 60, 60))


def paint_siege(dr, x, y, w, h):
    """Cartagena: supermarket facade, lit windows, police shield badge."""
    dr.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    dr.rectangle([x + w * 0.08, y + h * 0.14, x + w * 0.78, y + h * 0.86],
                 fill=(250, 246, 236), outline=(190, 180, 160))
    dr.rectangle([x + w * 0.08, y + h * 0.14, x + w * 0.78, y + h * 0.28],
                 fill=(30, 90, 150))
    for r in range(3):
        for c in range(4):
            wx = x + w * (0.16 + c * 0.15)
            wy = y + h * (0.34 + r * 0.17)
            lit = (r + c) % 3 != 0
            dr.rectangle([wx, wy, wx + 10, wy + 9],
                         fill=(255, 205, 90) if lit else (150, 150, 145))
    dr.rectangle([x + w * 0.38, y + h * 0.70, x + w * 0.52, y + h * 0.86],
                 fill=(120, 90, 60))
    sx, sy = x + w * 0.88, y + h * 0.30
    dr.polygon([(sx - 10, sy - 12), (sx + 10, sy - 12), (sx + 10, sy + 4),
                (sx, sy + 14), (sx - 10, sy + 4)], fill=BLUE)
    dr.text((sx - 3, sy - 8), "*",
            font=ImageFont.truetype(SANS_B, 12), fill=(255, 255, 255))


def paint_pumpjack(dr, x, y, w, h):
    """Lukoil: pumpjack over desert sand, oil drop, dollar sign."""
    dr.rectangle([x, y, x + w, y + h], fill=(240, 224, 188))
    dr.ellipse([x + w * 0.80 - 10, y + h * 0.12 - 10, x + w * 0.80 + 10,
                y + h * 0.12 + 10], fill=(255, 200, 60))
    dr.rectangle([x, y + h * 0.78, x + w, y + h], fill=(200, 168, 118))
    dr.line([(x + w * 0.18, y + h * 0.78), (x + w * 0.30, y + h * 0.30)],
            fill=INK, width=3)
    dr.line([(x + w * 0.30, y + h * 0.30), (x + w * 0.72, y + h * 0.42)],
            fill=INK, width=3)
    dr.line([(x + w * 0.30, y + h * 0.30), (x + w * 0.30, y + h * 0.78)],
            fill=INK, width=3)
    dr.rectangle([x + w * 0.20, y + h * 0.70, x + w * 0.40, y + h * 0.78],
                 fill=INK)
    dr.ellipse([x + w * 0.72 - 6, y + h * 0.42 - 6, x + w * 0.72 + 6,
                y + h * 0.42 + 6], fill=INK)
    dr.line([(x + w * 0.72, y + h * 0.48), (x + w * 0.72, y + h * 0.72)],
            fill=INK, width=2)
    dr.ellipse([x + w * 0.58 - 4, y + h * 0.60 - 6, x + w * 0.58 + 4,
                y + h * 0.60 + 6], fill=(30, 30, 30))
    dr.polygon([(x + w * 0.58, y + h * 0.52), (x + w * 0.54, y + h * 0.60),
                (x + w * 0.62, y + h * 0.60)], fill=(30, 30, 30))
    dr.text((x + w * 0.06, y + h * 0.06), "$",
            font=ImageFont.truetype(SANS_B, 16), fill=(60, 120, 60))


def paint_flags(dr, x, y, w, h):
    """Solomons pact: two flag poles, blue field and diagonal blue/green."""
    dr.rectangle([x, y, x + w, y + h], fill=(214, 230, 240))
    dr.rectangle([x + w * 0.16, y + h * 0.10, x + w * 0.18, y + h * 0.92],
                 fill=INK)
    dr.rectangle([x + w * 0.58, y + h * 0.10, x + w * 0.60, y + h * 0.92],
                 fill=INK)
    dr.rectangle([x + w * 0.18, y + h * 0.12, x + w * 0.50, y + h * 0.42],
                 fill=(0, 40, 110))
    dr.rectangle([x + w * 0.18, y + h * 0.12, x + w * 0.32, y + h * 0.27],
                 fill=(200, 30, 40))
    for sx, sy in ((0.40, 0.18), (0.44, 0.30), (0.24, 0.34), (0.36, 0.24)):
        dr.ellipse([x + w * sx - 2, y + h * sy - 2, x + w * sx + 2,
                    y + h * sy + 2], fill=(255, 255, 255))
    dr.polygon([(x + w * 0.60, y + h * 0.12), (x + w * 0.92, y + h * 0.12),
                (x + w * 0.92, y + h * 0.42), (x + w * 0.60, y + h * 0.42)],
               fill=(0, 90, 170))
    dr.polygon([(x + w * 0.60, y + h * 0.42), (x + w * 0.92, y + h * 0.12),
                (x + w * 0.92, y + h * 0.42)], fill=(0, 140, 70))
    for sx, sy in ((0.66, 0.20), (0.72, 0.16), (0.78, 0.22), (0.70, 0.28),
                   (0.84, 0.30)):
        dr.ellipse([x + w * sx - 2, y + h * sy - 2, x + w * sx + 2,
                    y + h * sy + 2], fill=(255, 255, 255))
    dr.ellipse([x + w * 0.50 - 7, y + h * 0.64 - 7, x + w * 0.50 + 7,
                y + h * 0.64 + 7], fill=(255, 255, 255), outline=GOLD)


def paint_crosses(dr, x, y, w, h):
    """Russian war dead: rows of small white crosses on a grey-green field."""
    dr.rectangle([x, y, x + w, y + h], fill=(110, 118, 102))
    dr.rectangle([x, y + h * 0.82, x + w, y + h], fill=(88, 96, 80))
    for r in range(3):
        for c in range(6):
            cx = x + w * (0.12 + c * 0.15)
            cy = y + h * (0.22 + r * 0.22)
            dr.rectangle([cx - 1.5, cy - 6, cx + 1.5, cy + 6],
                         fill=(240, 240, 235))
            dr.rectangle([cx - 5, cy - 2, cx + 5, cy + 2], fill=(240, 240, 235))
    cx, cy = x + w * 0.82, y + h * 0.45
    dr.rectangle([cx - 3, cy - 14, cx + 3, cy + 14], fill=(245, 245, 240))
    dr.rectangle([cx - 10, cy - 5, cx + 10, cy + 5], fill=(245, 245, 240))


def paint_refinery(dr, x, y, w, h):
    """Ras Tanura: refinery towers, flare stack, smoke and flame."""
    dr.rectangle([x, y, x + w, y + h], fill=(232, 200, 160))
    dr.rectangle([x, y + h * 0.76, x + w, y + h], fill=(140, 120, 100))
    for tx, tw, th in ((0.10, 0.14, 0.55), (0.30, 0.12, 0.42), (0.50, 0.16, 0.60)):
        dr.rectangle([x + w * tx, y + h * (0.76 - th), x + w * (tx + tw),
                      y + h * 0.76], fill=(90, 92, 96))
    dr.rectangle([x + w * 0.74, y + h * 0.18, x + w * 0.78, y + h * 0.76],
                 fill=(70, 72, 76))
    fx, fy = x + w * 0.76, y + h * 0.14
    for r, col in ((10, (255, 120, 25)), (6, (255, 200, 80))):
        pts = []
        for i in range(10):
            ang = math.pi * i / 5
            rr = r if i % 2 == 0 else r * 0.5
            pts.append((fx + rr * math.cos(ang), fy + rr * math.sin(ang)))
        dr.polygon(pts, fill=col)
    for sx, sy, sr in ((0.16, 0.14, 8), (0.26, 0.10, 6), (0.60, 0.12, 7)):
        dr.ellipse([x + w * sx - sr, y + h * sy - sr, x + w * sx + sr,
                    y + h * sy + sr], fill=(90, 88, 85))


def paint_gavel(dr, x, y, w, h):
    """Netanyahu case: court columns behind a gavel and block."""
    dr.rectangle([x, y, x + w, y + h], fill=(226, 230, 236))
    for cx in (0.20, 0.50, 0.80):
        dr.rectangle([x + w * cx - 6, y + h * 0.12, x + w * cx + 6,
                      y + h * 0.58], fill=(245, 245, 245),
                     outline=(150, 158, 170))
    dr.rectangle([x + w * 0.10, y + h * 0.58, x + w * 0.90, y + h * 0.64],
                 fill=(150, 158, 170))
    dr.line([(x + w * 0.28, y + h * 0.80), (x + w * 0.68, y + h * 0.55)],
            fill=(120, 80, 40), width=5)
    dr.rectangle([x + w * 0.62, y + h * 0.44, x + w * 0.86, y + h * 0.60],
                 fill=(90, 60, 30))
    dr.rectangle([x + w * 0.30, y + h * 0.80, x + w * 0.52, y + h * 0.88],
                 fill=(140, 100, 55))


def paint_tv(dr, x, y, w, h):
    """FCC vs ABC: a television with ABC on screen, red ban circle."""
    dr.rectangle([x, y, x + w, y + h], fill=(40, 44, 52))
    dr.rectangle([x + w * 0.10, y + h * 0.16, x + w * 0.80, y + h * 0.78],
                 fill=(20, 24, 30), outline=(180, 180, 180))
    dr.rectangle([x + w * 0.14, y + h * 0.22, x + w * 0.76, y + h * 0.68],
                 fill=(120, 170, 220))
    dr.text((x + w * 0.30, y + h * 0.34), "ABC",
            font=ImageFont.truetype(SANS_B, 16), fill=(255, 255, 255))
    dr.line([(x + w * 0.18, y + h * 0.12), (x + w * 0.34, y + h * 0.02)],
            fill=(200, 200, 200), width=2)
    dr.line([(x + w * 0.42, y + h * 0.12), (x + w * 0.58, y + h * 0.02)],
            fill=(200, 200, 200), width=2)
    cx, cy = x + w * 0.86, y + h * 0.72
    dr.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], outline=RED, width=3)
    dr.line([(cx - 9, cy + 9), (cx + 9, cy - 9)], fill=RED, width=3)


def paint_candles(dr, x, y, w, h):
    """Nasdaq rout: falling red candlesticks, one green recovery."""
    dr.rectangle([x, y, x + w, y + h], fill=(240, 238, 230))
    dr.line([(x + w * 0.08, y + h * 0.82), (x + w * 0.94, y + h * 0.82)],
            fill=INK, width=2)
    sticks = [(0.14, 0.30, 0.55, RED), (0.32, 0.42, 0.62, RED),
              (0.50, 0.55, 0.72, RED), (0.68, 0.62, 0.78, RED),
              (0.84, 0.58, 0.70, (40, 140, 70))]
    for bx, top, bot, col in sticks:
        dr.line([(x + w * (bx + 0.05), y + h * (top - 0.08)),
                 (x + w * (bx + 0.05), y + h * (bot + 0.08))], fill=INK, width=1)
        dr.rectangle([x + w * bx, y + h * top, x + w * (bx + 0.10),
                      y + h * bot], fill=col)
    dr.text((x + w * 0.06, y + h * 0.06), "-4%",
            font=ImageFont.truetype(SANS_B, 14), fill=RED)


PAINTERS = {
    "fire": paint_fire, "tankers": paint_tankers, "tariffwall": paint_tariffwall,
    "gdp": paint_gdp, "jets": paint_jets, "siege": paint_siege,
    "pumpjack": paint_pumpjack, "flags": paint_flags, "crosses": paint_crosses,
    "refinery": paint_refinery, "gavel": paint_gavel, "tv": paint_tv,
    "candles": paint_candles,
}


# ------------------------------------------------------------ page sections

# Simplified continent outlines (equirectangular, lon/lat pairs).
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 69), (-85, 66),
     (-80, 73), (-65, 60), (-55, 52), (-60, 47), (-70, 42), (-75, 35),
     (-80, 26), (-85, 30), (-90, 21), (-97, 16), (-105, 20), (-115, 28),
     (-125, 40), (-125, 48), (-140, 60), (-155, 58), (-165, 60)],
    [(-55, 60), (-40, 64), (-30, 68), (-20, 70), (-25, 76), (-45, 78), (-58, 72)],
    [(-80, 9), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-40, -5),
     (-35, -8), (-38, -15), (-48, -25), (-58, -35), (-65, -45), (-70, -52),
     (-73, -40), (-72, -25), (-78, -10), (-81, -5)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (48, 11), (51, 10), (45, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -30), (12, -18), (13, -5), (9, 4), (-8, 5), (-15, 11)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (25, 65), (20, 70),
     (15, 68), (12, 62), (5, 60), (-2, 57), (-5, 50), (-10, 44)],
    [(30, 62), (40, 68), (55, 70), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (160, 55), (145, 45),
     (135, 43), (127, 40), (122, 32), (120, 25), (110, 20), (105, 10),
     (100, 8), (95, 15), (90, 22), (85, 20), (80, 10), (75, 8), (72, 20),
     (65, 25), (58, 25), (52, 28), (48, 30), (42, 35), (35, 36), (30, 38)],
    [(113, -22), (114, -30), (120, -34), (130, -32), (140, -38), (150, -37),
     (153, -27), (146, -19), (142, -11), (136, -12), (132, -11), (126, -14),
     (122, -17), (118, -20)],
]


def draw_masthead(dr, ft):
    centred(dr, 14, "THE WORLD TODAY", ft["mast"], INK)
    hline(dr, 84, RED, 2)
    centred(dr, 92, "WEDNESDAY 25 NOVEMBER 2026", ft["date"], INK)
    centred(dr, 116, "33 STORIES " + MD + " 7 REGIONS " + MD +
            " EVERY STORY SOURCED & DATE-CHECKED", ft["sub"], MUTED)


def draw_big_numbers(dr, ft):
    y = 134
    cell = CW / 5
    for i, (big, cap, sub) in enumerate(NUMBERS):
        x0 = MX + i * cell
        centred(dr, y, big, ft["big"], RED, x0, x0 + cell)
        centred(dr, y + 30, cap, ft["cap"], MUTED, x0, x0 + cell)
        centred(dr, y + 42, sub, ft["cap"], INK, x0, x0 + cell)
        if i:
            dr.line([(x0, y + 2), (x0, y + 52)], fill=RULE, width=1)
    hline(dr, 192, RULE, 1)
    centred(dr, 198, REGION_LINE, ft["region"], INK)


def draw_features(dr, ft):
    y = 216
    row_h, gap = 94, 4
    for s in FEATURES:
        dr.rectangle([MX, y, W - MX, y + row_h], fill=CARD, outline=RULE)
        PAINTERS[s["art"]](dr, MX, y, 100, row_h)
        tx = MX + 112
        tw = W - MX - tx
        dr.text((tx, y + 6), "%02d %s %s %s %s" % (s["n"], MD, s["region"], EN,
                s["place"]), font=ft["fsrc"], fill=RED)
        dr.text((tx, y + 20), s["head"], font=ft["fhead"], fill=INK)
        lines = wrap_text(dr, s["body"], ft["fbody"], tw, 2)
        yy = y + 46
        for ln in lines:
            dr.text((tx, yy), ln, font=ft["fbody"], fill=INK)
            yy += 15
        dr.text((tx, y + 80), "SOURCE: " + s["src"], font=ft["fsrc"], fill=MUTED)
        y += row_h + gap


def draw_small_grid(dr, ft):
    y = 512
    cell_w, cell_h, gap = 188, 112, 8
    for r in range(2):
        for c in range(5):
            s = SMALL[r * 5 + c]
            x0 = MX + c * (cell_w + gap)
            dr.rectangle([x0, y, x0 + cell_w, y + cell_h], fill=CARD, outline=RULE)
            PAINTERS[s["art"]](dr, x0, y, cell_w, 52)
            dr.text((x0 + 6, y + 56), "%02d %s %s" % (s["n"], MD, s["place"]),
                    font=ft["ssrc"], fill=RED)
            lines = wrap_text(dr, s["head"], ft["shead"], cell_w - 12, 2)
            yy = y + 68
            for ln in lines:
                dr.text((x0 + 6, yy), ln, font=ft["shead"], fill=INK)
                yy += 14
            dr.text((x0 + 6, y + cell_h - 12), s["src"], font=ft["ssrc"],
                    fill=MUTED)
        y += cell_h + 6


def draw_briefs(dr, ft):
    y = 744
    dr.text((MX, y), "THE REST OF THE DAY", font=ft["sect"], fill=RED)
    hline(dr, y + 16, RULE, 1)
    y = 766
    col_w = (CW - 24) // 2
    for i, (n, place, head) in enumerate(BRIEFS):
        col = i % 2
        row = i // 2
        x0 = MX + col * (col_w + 24)
        yy = y + row * 15
        lead = "%02d %s %s %s " % (n, MD, place, EN)
        dr.text((x0, yy), lead, font=ft["briefb"], fill=INK)
        lx = text_width(dr, lead, ft["briefb"])
        dr.text((x0 + lx, yy), head, font=ft["brief"], fill=INK)
        total = lx + text_width(dr, head, ft["brief"])
        if total > col_w:
            print("WARN brief %d too wide: %d > %d" % (n, total, col_w),
                  file=sys.stderr)


def draw_world_map(dr, ft):
    y0, mh = 918, 66
    dr.rectangle([MX, y0, W - MX, y0 + mh], fill=SEA, outline=RULE)

    def proj(lon, lat):
        lat = max(-42.0, min(72.0, lat))
        return (MX + (lon + 180) / 360.0 * CW,
                y0 + (72 - lat) / 114.0 * mh)

    for poly in CONTINENTS:
        dr.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND)
    dr.text((MX + 6, y0 + 3), "THE 13 ILLUSTRATED STORIES",
            font=ft["mapn"], fill=MUTED)
    # (n, true lon, true lat, dot lon, dot lat): dots are offset with a
    # leader line when neighbours crowd (Washington x3, New York).
    dots = []
    for s in FEATURES + SMALL:
        dots.append((s["n"], s["lon"], s["lat"], s["lon"], s["lat"]))
    dots[3] = (4, -77.0, 38.9, -84.0, 33.0)    # Washington GDP
    dots[4] = (5, 43.5, 55.5, 50.0, 62.0)     # Savasleyka air base
    dots[1] = (2, 56.3, 26.5, 62.0, 20.0)     # Hormuz tankers
    dots[10] = (11, 35.2, 31.8, 44.0, 36.0)   # Jerusalem
    dots[11] = (12, -77.0, 38.9, -70.0, 45.0)  # Washington FCC
    dots[12] = (13, -74.0, 40.7, -62.0, 46.0)  # New York Nasdaq
    for n, lon, lat, dlon, dlat in dots:
        px, py = proj(lon, lat)
        dx, dy = proj(dlon, dlat)
        if (dx, dy) != (px, py):
            dr.line([(px, py), (dx, dy)], fill=RED, width=1)
        dr.ellipse([dx - 7, dy - 7, dx + 7, dy + 7], fill=RED,
                   outline=(255, 255, 255))
        num = str(n)
        nw = text_width(dr, num, ft["mapn"])
        dr.text((dx - nw / 2, dy - 4), num, font=ft["mapn"],
                fill=(255, 255, 255))


def draw_datecheck(dr, ft):
    y = 988
    hline(dr, y - 4, RED, 1)
    lines = wrap_text(dr, DATE_CHECK, ft["check"], CW, 2)
    yy = y
    for ln in lines:
        dr.text((MX, yy), ln, font=ft["check"], fill=INK)
        yy += 11
    if len(lines) > 2:
        print("WARN date check needs %d lines" % len(lines), file=sys.stderr)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(img)
    ft = make_fonts()
    draw_masthead(dr, ft)
    draw_big_numbers(dr, ft)
    draw_features(dr, ft)
    draw_small_grid(dr, ft)
    draw_briefs(dr, ft)
    draw_world_map(dr, ft)
    draw_datecheck(dr, ft)
    img.save(OUT, "PNG", optimize=True)
    print("wrote %s (%d bytes)" % (OUT, os.path.getsize(OUT)))


if __name__ == "__main__":
    build()
