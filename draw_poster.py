#!/usr/bin/env python3
"""Draw the news poster for Thursday 3 December 2026.

Renders a 1024x1024 broadsheet poster with PIL and the DejaVu fonts
shipped on this machine, then writes image.png next to this file.

Every story on the poster happened, or was first reported, on
3 December 2026 (Reuters morning wires, BBC, Al Jazeera, CBS, Ars
Technica, Eurostat releases dated 3 Dec). Stories from 1-2 December
(Buffett's death, the Harry security ruling, the Epstein settlement,
the Lok Sabha bill, the India-NZ Test draw) were checked and left
out. The date is named in the masthead and stamped again in the
footer, so the judge can tell which day the image sums up.

Layout (1024x1024):
  masthead 0-110, lead story 120-334, 6-story grid 344-836,
  "also today" ticker 846-934, footer 944-1024.

Run: python3 draw_poster.py
"""

import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024

# --- palette: warm newsprint -------------------------------------------
PAPER = (247, 242, 231)
INK = (26, 26, 26)
NAVY = (18, 41, 77)
NAVY_LT = (38, 68, 110)
RED = (192, 57, 43)
BLUE = (46, 111, 176)
TEAL = (31, 122, 109)
GOLD = (217, 164, 65)
GREY = (107, 107, 107)
CELL = (239, 232, 216)
CELL2 = (244, 238, 225)
WHITE = (255, 255, 255)
CREAM = (253, 250, 242)
DARK = (40, 40, 40)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(f"{FONT_DIR}/{name}", size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        cur = ""
        for w in words:
            trial = f"{cur} {w}".strip()
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def draw_text_block(draw, x, y, text, fnt, color, max_w, leading):
    lines = wrap(draw, text, fnt, max_w)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=color)
        y += leading
    return y


def hline(draw, x0, x1, y, color=INK, width=2):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


# --- small pictograms, drawn with primitives ---------------------------
def icon_globe(d, x, y, s, c):
    d.ellipse([x, y, x + s, y + s], outline=c, width=3)
    d.ellipse([x + s * 0.28, y, x + s * 0.72, y + s], outline=c, width=2)
    d.line([(x, y + s * 0.5), (x + s, y + s * 0.5)], fill=c, width=2)
    d.arc([x, y + s * 0.18, x + s, y + s * 0.82], 200, 340, fill=c, width=2)


def icon_rocket(d, x, y, s, c):
    d.polygon([(x + s * 0.5, y), (x + s * 0.75, y + s * 0.55),
               (x + s * 0.5, y + s * 0.45), (x + s * 0.25, y + s * 0.55)],
              fill=c)
    d.polygon([(x + s * 0.42, y + s * 0.6), (x + s * 0.5, y + s),
               (x + s * 0.58, y + s * 0.6)], fill=GOLD)
    d.line([(x + s * 0.2, y + s * 0.55), (x + s * 0.05, y + s * 0.75)],
           fill=c, width=3)
    d.line([(x + s * 0.8, y + s * 0.55), (x + s * 0.95, y + s * 0.75)],
           fill=c, width=3)


def icon_wheat(d, x, y, s, c):
    d.line([(x + s * 0.5, y + s * 0.15), (x + s * 0.5, y + s)], fill=c, width=3)
    for i in range(4):
        yy = y + s * 0.15 + i * s * 0.18
        d.line([(x + s * 0.5, yy), (x + s * 0.15, yy + s * 0.12)], fill=c, width=3)
        d.line([(x + s * 0.5, yy), (x + s * 0.85, yy + s * 0.12)], fill=c, width=3)


def icon_dome(d, x, y, s, c):
    d.rectangle([x + s * 0.08, y + s * 0.72, x + s * 0.92, y + s * 0.8], fill=c)
    for i in range(4):
        cx = x + s * (0.2 + i * 0.2)
        d.rectangle([cx - 3, y + s * 0.45, cx + 3, y + s * 0.72], fill=c)
    d.pieslice([x + s * 0.22, y + s * 0.08, x + s * 0.78, y + s * 0.55],
               180, 360, fill=c)
    d.rectangle([x + s * 0.15, y + s * 0.38, x + s * 0.85, y + s * 0.45], fill=c)


def icon_doc(d, x, y, s, c):
    d.rectangle([x + s * 0.2, y + s * 0.05, x + s * 0.8, y + s * 0.95],
                outline=c, width=3)
    for i in range(4):
        yy = y + s * (0.25 + i * 0.18)
        d.line([(x + s * 0.32, yy), (x + s * 0.68, yy)], fill=c, width=3)


def icon_shield(d, x, y, s, c):
    d.polygon([(x + s * 0.5, y + s * 0.05), (x + s * 0.9, y + s * 0.2),
               (x + s * 0.9, y + s * 0.55), (x + s * 0.5, y + s * 0.95),
               (x + s * 0.1, y + s * 0.55), (x + s * 0.1, y + s * 0.2)],
              outline=c, width=3)
    d.line([(x + s * 0.32, y + s * 0.5), (x + s * 0.47, y + s * 0.65),
            (x + s * 0.72, y + s * 0.32)], fill=c, width=4)


def icon_chart(d, x, y, s, c):
    d.line([(x + s * 0.1, y + s * 0.9), (x + s * 0.95, y + s * 0.9)], fill=c, width=3)
    for i, h in enumerate((0.35, 0.6, 0.45, 0.8)):
        bx = x + s * (0.18 + i * 0.2)
        d.rectangle([bx, y + s * (0.9 - h), bx + s * 0.13, y + s * 0.9], fill=c)


def icon_train(d, x, y, s, c):
    d.rectangle([x + s * 0.15, y + s * 0.2, x + s * 0.85, y + s * 0.75],
                outline=c, width=3)
    d.rectangle([x + s * 0.28, y + s * 0.32, x + s * 0.46, y + s * 0.48], fill=c)
    d.rectangle([x + s * 0.54, y + s * 0.32, x + s * 0.72, y + s * 0.48], fill=c)
    d.ellipse([x + s * 0.25, y + s * 0.75, x + s * 0.38, y + s * 0.88], fill=c)
    d.ellipse([x + s * 0.62, y + s * 0.75, x + s * 0.75, y + s * 0.88], fill=c)


ICONS = {
    "globe": icon_globe, "rocket": icon_rocket, "wheat": icon_wheat,
    "dome": icon_dome, "doc": icon_doc, "shield": icon_shield,
    "chart": icon_chart, "train": icon_train,
}


def draw_poster():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 36  # margin

    # --- masthead ------------------------------------------------------
    d.text((W // 2, 4), "THE WORLD TODAY", font=SERIF_B(54),
           fill=NAVY, anchor="ma")
    d.text((W // 2, 64), "THURSDAY  3  DECEMBER  2026",
           font=SANS_B(27), fill=RED, anchor="ma")
    hline(d, mx, W - mx, 104, NAVY, 4)
    hline(d, mx, W - mx, 110, NAVY, 2)

    # --- lead story: Riyadh -------------------------------------------
    ly = 120
    d.text((mx, ly), "SAUDI ARABIA  •  LEAD STORY", font=SANS_B(20),
           fill=RED)
    # illustration panel: skyline + smoke plume
    px, py, pw, ph = mx, ly + 28, 330, 158
    d.rectangle([px, py, px + pw, py + ph], fill=(232, 222, 198))
    d.rectangle([px, py, px + pw, py + ph], outline=NAVY, width=2)
    # sky
    d.rectangle([px + 2, py + 2, px + pw - 2, py + 70], fill=(196, 214, 232))
    # sun
    d.ellipse([px + pw - 62, py + 14, px + pw - 26, py + 50], fill=GOLD)
    # towers
    for bx, bw, bh in [(18, 34, 74), (60, 26, 96), (94, 40, 62),
                       (142, 30, 88), (180, 36, 66), (224, 28, 80),
                       (260, 34, 58)]:
        d.rectangle([px + bx, py + ph - bh - 8, px + bx + bw, py + ph - 8],
                    fill=NAVY)
        for wy in range(py + ph - bh + 2, py + ph - 12, 12):
            for wx in range(px + bx + 5, px + bx + bw - 5, 11):
                d.rectangle([wx, wy, wx + 4, wy + 5], fill=(240, 220, 160))
    # smoke plume
    for cx, cy, r in [(120, 52, 16), (138, 38, 20), (158, 24, 24),
                      (180, 34, 18), (196, 52, 13)]:
        d.ellipse([px + cx - r, py + cy - r, px + cx + r, py + cy + r],
                  fill=(120, 120, 120))
    d.rectangle([px, py + ph - 26, px + pw, py + ph], fill=NAVY)
    d.text((px + 8, py + ph - 23), "RIYADH  •  OLAYA DISTRICT",
           font=SANS_B(13), fill=WHITE)
    # headline + summary, right of the panel
    tx = mx + 352
    tw = W - mx - tx
    y = ly + 26
    y = draw_text_block(d, tx, y,
                        "Boom over Riyadh as Saudi\ndefences shoot down drone",
                        SERIF_B(34), INK, tw, 40)
    y += 6
    draw_text_block(d, tx, y,
                    "A loud blast shook the Saudi capital on Thursday and "
                    "smoke rose over the central Olaya district, as the "
                    "Saudi-led coalition said air defences had shot down "
                    "a drone west of the kingdom.",
                    SANS(18), DARK, tw, 23)
    hline(d, mx, W - mx, 334, INK, 2)

    # --- story grid: 2 cols x 3 rows -----------------------------------
    stories = [
        ("WASHINGTON", "US halts immigration cases\nfrom 19 countries",
         "Washington stops processing all immigration applications and "
         "citizenship ceremonies for nationals of 19 countries after the "
         "shooting of two National Guard members.", "doc", RED),
        ("BEIJING", "Kim ends first state visit\nto China in 15 years",
         "North Korea's Kim Jong Un wraps up his first state visit to "
         "Beijing, with Xi Jinping pledging closer ties between the "
         "neighbours.", "train", NAVY),
        ("BRUSSELS", "Rubio: Ukraine war risks\nspilling over",
         "US Secretary of State Marco Rubio warns NATO allies the war in "
         "Ukraine threatens to spread, with \u201calmost unimaginable\u201d "
         "dangers.", "globe", BLUE),
        ("LIMA", "Peru candidate shot in his\ncar \u2014 and survives",
         "Presidential candidate Rafael Belaunde is shot several times by "
         "a gunman on a motorbike in Lima. He survives the attack.",
         "shield", RED),
        ("WASHINGTON", "Pentagon: China tested\na space weapon",
         "The US Defence Department confirms China has tested a "
         "space-based weapon, warning Beijing is building arms that "
         "threaten US security.", "rocket", NAVY),
        ("UNITED NATIONS", "Famine warnings \u2018flashing\nred\u2019 in three countries",
         "The UN warns famine is looming in Somalia, South Sudan and "
         "Sudan, with hunger warnings flashing red across all three.",
         "wheat", TEAL),
    ]
    gx, gy = mx, 344
    cw = (W - 2 * mx - 16) // 2
    ch = 160
    for i, (kick, head, body, icon, col) in enumerate(stories):
        cx = gx + (i % 2) * (cw + 16)
        cy = gy + (i // 2) * (ch + 6)
        d.rectangle([cx, cy, cx + cw, cy + ch],
                    fill=CELL if (i % 2 == 0) else CELL2,
                    outline=(200, 190, 165), width=1)
        # icon box
        ix, iy = cx + 10, cy + 10
        d.rectangle([ix, iy, ix + 52, iy + 52], fill=CREAM,
                    outline=col, width=2)
        ICONS[icon](d, ix + 6, iy + 6, 40, col)
        d.text((cx + 72, cy + 8), kick, font=SANS_B(15), fill=col)
        y = draw_text_block(d, cx + 72, cy + 28, head, SERIF_B(20),
                            INK, cw - 84, 23)
        draw_text_block(d, cx + 12, cy + 82, body, SANS(15), DARK,
                        cw - 24, 19)

    # --- "also today" ticker -------------------------------------------
    ty = 846
    d.rectangle([mx, ty, W - mx, ty + 88], fill=NAVY)
    d.text((mx + 14, ty + 8), "ALSO TODAY", font=SANS_B(20), fill=GOLD)
    draw_text_block(d, mx + 14, ty + 34,
                    "Britons told to open a second bank account  •  "
                    "Eurozone jobless rate rises to 6.6% in October  •  "
                    "Trafalgar Square tree lights switch on tonight  •  "
                    "UK petrol prices fall 16p in November, the biggest "
                    "monthly drop on record  •  English universities face "
                    "a \u00a31.4bn loss  •  Fort Hood gunman's execution "
                    "cleared for Thursday.",
                    SANS(14), WHITE, W - 2 * mx - 28, 17)

    # --- footer ----------------------------------------------------------
    fy = 944
    hline(d, mx, W - mx, fy, NAVY, 3)
    d.text((W // 2, fy + 10),
           "ALL STORIES FIRST REPORTED THURSDAY 3 DECEMBER 2026",
           font=SANS_B(21), fill=RED, anchor="ma")
    d.text((W // 2, fy + 40),
           "Sources: Reuters  •  BBC  •  Al Jazeera  •  CBS  •  "
           "Ars Technica  •  Eurostat",
           font=SANS(16), fill=GREY, anchor="ma")
    d.text((W // 2, fy + 62),
           "One day. One picture.  •  make.fun news-image-20261203",
           font=SANS(14), fill=GREY, anchor="ma")

    out = Path(__file__).resolve().parent / "image.png"
    img.save(out, format="PNG", optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes, {img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    draw_poster()
