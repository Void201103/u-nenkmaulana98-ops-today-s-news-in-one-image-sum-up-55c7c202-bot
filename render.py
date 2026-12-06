#!/usr/bin/env python3
"""Render THE WORLD — Monday 7 December 2026 — as a one-page newspaper PNG.

Reads NEWS.json (verified stories only, each with a named source and the
paper's date) and draws a 1024x1024 front page to entry.png. Fully
deterministic: no clock, no randomness, no network; the same input always
yields the same bytes. Pillow + DejaVu fonts only.

Layout, top to bottom: masthead, lead story with a clock illustration,
a 2x2 grid of story cards with small scene drawings, a markets band,
an ALSO TODAY strip, and a sources footer.
"""

import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
MARGIN = 36
INK = (25, 23, 19)
PAPER = (248, 243, 232)
PAPER_DARK = (238, 231, 214)
CRIMSON = (157, 18, 18)
NAVY = (31, 58, 95)
SEA = (46, 111, 148)
SAND = (214, 186, 138)
OCHRE = (176, 124, 60)
GREY = (90, 86, 76)
RULE = (25, 23, 19)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
LIB_DIR = "/usr/share/fonts/truetype/liberation"


def font(name, size, base=FONT_DIR):
    return ImageFont.truetype(os.path.join(base, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SERIF_I = lambda s: font("LiberationSerif-Italic.ttf", s, LIB_DIR)
SANS = lambda s: font("DejaVuSans.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, max_w, leading, color=INK, max_lines=None):
    """Draw a wrapped paragraph; return the y just below the last line."""
    x, y = xy
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None and len(lines) > max_lines:
        raise ValueError(f"paragraph overflows ({len(lines)} > {max_lines} lines): {text[:60]}")
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def headline(draw, xy, text, fnt, max_w, leading, color=INK, max_lines=3):
    return para(draw, xy, text, fnt, max_w, leading, color, max_lines)


def source_line(draw, xy, text, max_w):
    fnt = SANS(12)
    return para(draw, xy, text, fnt, max_w, 15, GREY, max_lines=1)


def rule(draw, y, x0=MARGIN, x1=W - MARGIN, width=2, color=RULE):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


# ---------------------------------------------------------------- art panels
def art_clock(draw, box):
    """Midnight clock over a Knesset-style dome, with a 47/61 seat bar."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=NAVY)
    cx, cy, r = (x0 + x1) // 2, y0 + 84, 56
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(248, 243, 232), outline=CRIMSON, width=3)
    for i in range(12):
        a = math.radians(i * 30)
        x2, y2 = cx + int(50 * math.sin(a)), cy - int(50 * math.cos(a))
        x3, y3 = cx + int(42 * math.sin(a)), cy - int(42 * math.cos(a))
        draw.line([(x2, y2), (x3, y3)], fill=INK, width=3 if i % 3 == 0 else 1)
    # hands at midnight: both point up
    draw.line([(cx, cy), (cx, cy - 34)], fill=CRIMSON, width=4)
    draw.line([(cx, cy), (cx, cy - 46)], fill=INK, width=3)
    draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=CRIMSON)
    # dome silhouette
    draw.arc([x0 + 30, y1 - 78, x1 - 30, y1 + 18], 180, 360, fill=(248, 243, 232), width=3)
    draw.line([(x0 + 30, y1 - 28), (x1 - 30, y1 - 28)], fill=(248, 243, 232), width=3)
    # seat bar: 47 of 120, 61 needed; label sits at the top, clear of the dome
    draw.text((x0 + 22, y0 + 10), "47 OF 120  ·  61 NEEDED", font=SANS_B(10), fill=(248, 243, 232))
    bx0, by = x0 + 22, y1 - 22
    bw = (x1 - x0) - 44
    draw.rectangle([bx0, by, bx0 + bw, by + 10], outline=(248, 243, 232), width=1)
    draw.rectangle([bx0, by, bx0 + int(bw * 47 / 120), by + 10], fill=CRIMSON)
    draw.line([(bx0 + int(bw * 61 / 120), by - 3), (bx0 + int(bw * 61 / 120), by + 13)],
              fill=(248, 243, 232), width=2)


def art_tankers(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=SEA)
    # sky glow + sun
    draw.ellipse([x1 - 52, y0 + 12, x1 - 16, y0 + 48], fill=(255, 214, 120))
    # tanker hull
    draw.rectangle([x0 + 12, y0 + 78, x1 - 12, y0 + 104], fill=(25, 23, 19))
    draw.rectangle([x0 + 58, y0 + 56, x0 + 92, y0 + 78], fill=(25, 23, 19))
    # flames
    for fx, fh in ((x0 + 30, 26), (x0 + 74, 34), (x0 + 112, 22)):
        draw.polygon([(fx - 10, y0 + 78), (fx, y0 + 78 - fh), (fx + 10, y0 + 78)],
                     fill=(255, 140, 40))
        draw.polygon([(fx - 5, y0 + 78), (fx, y0 + 78 - fh + 12), (fx + 5, y0 + 78)],
                     fill=(255, 214, 90))
    # sea lines
    for yy in (y0 + 112, y0 + 124):
        draw.line([(x0 + 8, yy), (x1 - 8, yy)], fill=(180, 215, 235), width=2)


def art_mine(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(226, 205, 164))
    draw.polygon([(x0, y1), (x0 + 60, y0 + 30), (x0 + 120, y1)], fill=OCHRE)
    draw.polygon([(x0 + 70, y1), (x0 + 130, y0 + 52), (x1, y1)], fill=(140, 96, 48))
    # headframe
    hx = x0 + 34
    draw.line([(hx, y1 - 8), (hx + 26, y0 + 34)], fill=INK, width=3)
    draw.line([(hx + 52, y1 - 8), (hx + 26, y0 + 34)], fill=INK, width=3)
    draw.line([(hx + 8, y1 - 34), (hx + 44, y1 - 34)], fill=INK, width=2)
    draw.line([(hx + 26, y0 + 34), (hx + 26, y0 + 22)], fill=INK, width=2)
    draw.ellipse([hx + 20, y0 + 14, hx + 32, y0 + 26], fill=CRIMSON)


def art_bondi(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle([x0, y0, x1, y0 + 62], fill=SEA)
    draw.rectangle([x0, y0 + 62, x1, y1], fill=SAND)
    # sun
    draw.ellipse([x0 + 14, y0 + 12, x0 + 44, y0 + 42], fill=(255, 214, 120))
    # menorah: seven candles with flames
    mx, my = (x0 + x1) // 2, y0 + 96
    draw.line([(mx - 52, my + 26), (mx + 52, my + 26)], fill=INK, width=3)
    for i, dx in enumerate((-48, -32, -16, 0, 16, 32, 48)):
        h = 34 if i == 3 else 24
        draw.line([(mx + dx, my + 26), (mx + dx, my + 26 - h)], fill=INK, width=3)
        draw.ellipse([mx + dx - 4, my + 16 - h, mx + dx + 4, my + 26 - h],
                     fill=(255, 170, 40))
    draw.line([(mx, my + 26), (mx, y1 - 6)], fill=INK, width=3)


def art_flag(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(248, 243, 232))
    for i in range(7):
        y = y0 + i * ((y1 - y0) // 7)
        if i % 2 == 0:
            draw.rectangle([x0, y, x1, y + (y1 - y0) // 7], fill=CRIMSON)
    cw = (x1 - x0) * 2 // 5
    ch = (y1 - y0) * 4 // 7
    draw.rectangle([x0, y0, x0 + cw, y0 + ch], fill=NAVY)
    for r in range(4):
        for c in range(5):
            sx = x0 + 12 + c * (cw - 20) // 4
            sy = y0 + 10 + r * (ch - 16) // 3
            draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(248, 243, 232))


ART = {"tankers": art_tankers, "mine": art_mine, "bondi": art_bondi, "flag": art_flag}


# ------------------------------------------------------------------- the page
def main():
    with open(os.path.join(HERE, "NEWS.json"), encoding="utf-8") as fh:
        news = json.load(fh)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead
    y = 30
    mast = SERIF_B(92)
    name = news["paper"]
    d.text(((W - d.textlength(name, font=mast)) / 2, y), name, font=mast, fill=INK)
    y += 104
    rule(d, y, width=4)
    y += 8
    tag = news["tagline"]
    d.text((MARGIN, y), "MONDAY 7 DECEMBER 2026", font=SANS_B(16), fill=CRIMSON)
    tw = d.textlength(tag, font=SANS(14))
    d.text((W - MARGIN - tw, y + 1), tag, font=SANS(14), fill=GREY)
    y += 26
    rule(d, y, width=2)

    # ---- lead story
    y += 16
    lead = news["lead"]
    art_w, art_h = 288, 200
    art_box = (MARGIN, y, MARGIN + art_w, y + art_h)
    art_clock(d, art_box)
    tx = MARGIN + art_w + 22
    tw = W - MARGIN - tx
    cy = y
    d.text((tx, cy), lead["kicker"], font=SANS_B(14), fill=CRIMSON)
    cy += 22
    cy = headline(d, (tx, cy), lead["headline"], SERIF_B(36), tw, 40, max_lines=1)
    cy += 2
    cy = para(d, (tx, cy), lead["subhead"], SERIF_I(17), tw, 20, GREY, max_lines=2)
    cy += 4
    for p in lead["body"]:
        cy = para(d, (tx, cy), p, SERIF(15), tw, 19, max_lines=3)
        cy += 3
    cy = source_line(d, (tx, cy), lead["source"], tw)
    lead_bottom = max(y + art_h, cy)
    y = lead_bottom + 14
    rule(d, y, width=2)

    # ---- 2x2 story grid
    y += 14
    stories = news["stories"]
    gap = 20
    card_w = (W - 2 * MARGIN - gap) // 2
    card_h = 160
    for row in range(2):
        row_y = y + row * (card_h + 14)
        for col in range(2):
            s = stories[row * 2 + col]
            cx0 = MARGIN + col * (card_w + gap)
            cx1 = cx0 + card_w
            d.rectangle([cx0, row_y, cx1, row_y + card_h], fill=PAPER_DARK)
            aw, ah = 128, card_h
            ART[s["art"]](d, (cx0, row_y, cx0 + aw, row_y + ah))
            tx = cx0 + aw + 12
            tw = cx1 - tx - 10
            sy = row_y + 10
            d.text((tx, sy), s["kicker"], font=SANS_B(11), fill=CRIMSON)
            sy += 17
            sy = headline(d, (tx, sy), s["headline"], SERIF_B(20), tw, 24, max_lines=2)
            sy += 2
            sy = para(d, (tx, sy), s["body"], SERIF(13), tw, 17, max_lines=4)
            source_line(d, (tx, row_y + card_h - 20), s["source"], tw)
    y = y + 2 * card_h + 14 + 14
    rule(d, y, width=2)

    # ---- markets band
    y += 12
    m = news["markets"]
    d.text((MARGIN, y), m["kicker"], font=SANS_B(13), fill=CRIMSON)
    y += 20
    y = headline(d, (MARGIN, y), m["headline"], SERIF_B(25), W - 2 * MARGIN, 30, max_lines=1)
    y = para(d, (MARGIN, y + 2), m["body"], SERIF(15), W - 2 * MARGIN, 19, max_lines=2)
    y = source_line(d, (MARGIN, y + 2), m["source"], W - 2 * MARGIN)
    y += 10
    rule(d, y, width=2)

    # ---- ALSO TODAY strip
    y += 12
    d.text((MARGIN, y), "ALSO TODAY", font=SANS_B(13), fill=CRIMSON)
    y += 20
    items = "   •   ".join(news["also_today"])
    y = para(d, (MARGIN, y), items, SERIF(13), W - 2 * MARGIN, 15, max_lines=4)
    y += 8
    rule(d, y, width=2)

    # ---- footer
    y += 6
    fnt = SANS(11)
    foot = news["footer"]
    d.text(((W - d.textlength(foot, font=fnt)) / 2, y), foot, font=fnt, fill=GREY)
    y += 16
    if y > H - 8:
        raise ValueError(f"page overflow: content ends at y={y}")

    out = os.path.join(HERE, "entry.png")
    img.save(out, format="PNG")
    print(f"wrote {out} {W}x{H} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    sys.exit(main())
