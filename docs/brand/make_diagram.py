"""Balone concept diagram (clean redraw of docs/sources/balone_concept_sketch.jpeg).

Writes <out>.svg and renders <out>.png and <out>.pdf with PyMuPDF (pip install pymupdf).
Run from the repository root:  python docs/brand/make_diagram.py [out_path_without_extension]
"""
import math, sys
import fitz

OUT = sys.argv[1] if len(sys.argv) > 1 else "docs/brand/balone_concept_diagram"

NAVY = "#2E4A6B"
INK = "#33302B"
MUTED = "#6B6660"
BLUE = "#5B8EC9"
BLUE_L = "#DCE8F5"
CREAM = "#FBF6EC"
ORANGE = "#E0894A"
W, H = 1600, 1200
F = "Helvetica, Arial, sans-serif"

el = []


def add(s):
    el.append(s)


def head(x, y, ang, size=16, color=BLUE):
    a1, a2 = ang + math.radians(150), ang - math.radians(150)
    p = [(x, y), (x + size * math.cos(a1), y + size * math.sin(a1)), (x + size * math.cos(a2), y + size * math.sin(a2))]
    add(f'<polygon points="{" ".join(f"{a:.1f},{b:.1f}" for a, b in p)}" fill="{color}"/>')


def arrow(x1, y1, x2, y2, color=BLUE, w=5, hs=16):
    ang = math.atan2(y2 - y1, x2 - x1)
    ex, ey = x2 - hs * 0.6 * math.cos(ang), y2 - hs * 0.6 * math.sin(ang)
    add(f'<line x1="{x1}" y1="{y1}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')
    head(x2, y2, ang, hs, color)


def carrow(x1, y1, cx, cy, x2, y2, color=BLUE, w=5, hs=16):
    ang = math.atan2(y2 - cy, x2 - cx)
    ex, ey = x2 - hs * 0.6 * math.cos(ang), y2 - hs * 0.6 * math.sin(ang)
    add(f'<path d="M{x1},{y1} Q{cx},{cy} {ex:.1f},{ey:.1f}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round"/>')
    head(x2, y2, ang, hs, color)


def text(x, y, s, size=22, color=INK, weight="normal", anchor="start", style="normal"):
    add(f'<text x="{x}" y="{y}" font-family="{F}" font-size="{size}" fill="{color}" font-weight="{weight}" '
        f'font-style="{style}" text-anchor="{anchor}">{s}</text>')


def badge(x, y, n, r=17):
    add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{ORANGE}"/>')
    text(x, y + 7, str(n), 20, "#FFFFFF", "bold", "middle")


# background
add(f'<rect x="0" y="0" width="{W}" height="{H}" fill="#FFFFFF"/>')

# title
text(70, 70, "Balone: how it flies", 44, NAVY, "bold")
text(70, 108, "Cross-section of the concept. A drone inside the top keeps the envelope pressurised; the air leaves through steerable vents at the bottom.", 20, MUTED)
add(f'<rect x="70" y="124" width="120" height="5" fill="{ORANGE}"/>')

# ---------------- main diagram (centre x = 450) ----------------
dy = 40
cx = 450
top = 230 + dy  # envelope top line
op_l, op_r = 400, 500  # top opening
neck_y = 880 + dy
nk_l, nk_r = 375, 525

env = (f"M{op_l},{top} L250,{top} C175,{top} 140,{top+40} 140,{top+110} "
       f"L145,{neck_y-190} C150,{neck_y-90} 230,{neck_y-25} {nk_l},{neck_y} "
       f"M{nk_r},{neck_y} C{2*cx-230},{neck_y-25} {2*cx-150},{neck_y-90} {2*cx-145},{neck_y-190} "
       f"L{2*cx-140},{top+110} C{2*cx-140},{top+40} {2*cx-175},{top} {2*cx-250},{top} L{op_r},{top}")
fill = (f"M{op_l},{top} L250,{top} C175,{top} 140,{top+40} 140,{top+110} "
        f"L145,{neck_y-190} C150,{neck_y-90} 230,{neck_y-25} {nk_l},{neck_y} L{nk_r},{neck_y} "
        f"C{2*cx-230},{neck_y-25} {2*cx-150},{neck_y-90} {2*cx-145},{neck_y-190} "
        f"L{2*cx-140},{top+110} C{2*cx-140},{top+40} {2*cx-175},{top} {2*cx-250},{top} Z")
add(f'<path d="{fill}" fill="{CREAM}"/>')

# pressurised region below the deck (light blue)
deck_y = top + 120
press = (f"M141,{deck_y} L145,{neck_y-190} C150,{neck_y-90} 230,{neck_y-25} {nk_l},{neck_y} L{nk_r},{neck_y} "
         f"C{2*cx-230},{neck_y-25} {2*cx-150},{neck_y-90} {2*cx-145},{neck_y-190} L{2*cx-141},{deck_y} Z")
add(f'<path d="{press}" fill="{BLUE_L}"/>')

add(f'<path d="{env}" fill="none" stroke="{NAVY}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>')
# opening collar
for x in (op_l, op_r):
    add(f'<line x1="{x}" y1="{top}" x2="{x}" y2="{top-22}" stroke="{NAVY}" stroke-width="6" stroke-linecap="round"/>')

# sealed deck (mount) holding the drone
add(f'<line x1="141" y1="{deck_y}" x2="330" y2="{deck_y}" stroke="{NAVY}" stroke-width="5"/>')
add(f'<line x1="570" y1="{deck_y}" x2="{2*cx-141}" y2="{deck_y}" stroke="{NAVY}" stroke-width="5"/>')
# drone body / duct
add(f'<rect x="325" y="{deck_y-34}" width="250" height="56" rx="12" fill="#FFFFFF" stroke="{NAVY}" stroke-width="5"/>')
for px in (370, 450, 530):
    add(f'<line x1="{px}" y1="{deck_y-34}" x2="{px}" y2="{deck_y-56}" stroke="{NAVY}" stroke-width="5"/>')
    add(f'<rect x="{px-9}" y="{deck_y-30}" width="18" height="16" rx="3" fill="{NAVY}"/>')
    add(f'<ellipse cx="{px}" cy="{deck_y-58}" rx="36" ry="7" fill="{NAVY}" opacity="0.85"/>')
text(cx, deck_y + 2, "DRONE", 18, NAVY, "bold", "middle")

# intake arrows (room air in through the top)
carrow(330, top - 85, 380, top - 55, 420, top - 8)
arrow(cx, top - 95, cx, top - 8)
carrow(570, top - 85, 520, top - 55, 480, top - 8)
text(cx, top - 108, "room air in", 20, BLUE, "bold", "middle")

# air pushed down through the drone
for px in (370, 450, 530):
    arrow(px, deck_y + 30, px, deck_y + 95, BLUE, 5, 15)

# high pressure zone
pc_y = top + 400
add(f'<circle cx="{cx}" cy="{pc_y}" r="105" fill="#FFFFFF" fill-opacity="0.75" stroke="{NAVY}" stroke-width="3" stroke-dasharray="10,8"/>')
text(cx, pc_y - 12, "HIGH", 34, NAVY, "bold", "middle")
text(cx, pc_y + 24, "PRESSURE", 24, NAVY, "bold", "middle")
text(cx, pc_y + 56, "inside &gt; room", 18, MUTED, "normal", "middle")
# pressure keeps the shell taut: short outward arrows
for (x1, y1, x2, y2) in [(190, pc_y - 120, 160, pc_y - 120), (190, pc_y + 60, 160, pc_y + 60),
                         (710, pc_y - 120, 740, pc_y - 120), (710, pc_y + 60, 740, pc_y + 60),
                         (300, neck_y - 120, 280, neck_y - 95), (600, neck_y - 120, 620, neck_y - 95)]:
    arrow(x1, y1, x2, y2, NAVY, 3, 11)

# bottom vents: louvre flaps in the neck
vy1, vy2 = neck_y + 8, neck_y + 62
for i, fx in enumerate((392, 430, 468, 506)):
    add(f'<line x1="{fx}" y1="{vy1}" x2="{fx-16}" y2="{vy2}" stroke="{NAVY}" stroke-width="6" stroke-linecap="round"/>')
add(f'<line x1="{nk_l}" y1="{neck_y}" x2="{nk_l}" y2="{neck_y+18}" stroke="{NAVY}" stroke-width="6"/>')
add(f'<line x1="{nk_r}" y1="{neck_y}" x2="{nk_r}" y2="{neck_y+18}" stroke="{NAVY}" stroke-width="6"/>')
# linkage rod + vent motor (4th motor)
add(f'<line x1="392" y1="{vy1}" x2="575" y2="{vy1}" stroke="{ORANGE}" stroke-width="4"/>')
add(f'<rect x="575" y="{vy1-22}" width="52" height="44" rx="8" fill="{ORANGE}"/>')
text(601, vy1 + 8, "M4", 20, "#FFFFFF", "bold", "middle")
carrow(570, vy1 + 46, 601, vy1 + 66, 632, vy1 + 46, ORANGE, 3, 11)
carrow(632, vy1 + 46, 601, vy1 + 66, 570, vy1 + 46, ORANGE, 3, 11)

# outflow jet
for fx in (384, 422, 460, 498):
    arrow(fx - 20, vy2 + 10, fx - 50, vy2 + 85, BLUE, 5, 15)
text(cx - 40, vy2 + 118, "air out (downward jet)", 20, BLUE, "bold", "middle")

# lift arrow (left)
add(f'<line x1="75" y1="{pc_y+150}" x2="75" y2="{pc_y-90}" stroke="{NAVY}" stroke-width="10" stroke-linecap="round"/>')
head(75, pc_y - 120, -math.pi / 2, 34, NAVY)
add(f'<text x="58" y="{pc_y+30}" font-family="{F}" font-size="22" font-weight="bold" fill="{NAVY}" '
    f'text-anchor="middle" transform="rotate(-90 58 {pc_y+30})">LIFT</text>')

# badges
badge(625, top - 70, 1)
badge(610, deck_y - 48, 2)
badge(212, deck_y + 30, 3)
badge(575, pc_y - 95, 4)
badge(340, vy1 + 20, 5)
badge(650, vy1 - 20, 6)

# ---------------- legend ----------------
LX = 900
items = [
    (1, "Top opening", ["Room air is drawn in through a hole", "at the top of the envelope."]),
    (2, "Drone, 3 motors + propellers", ["Push the air down into the envelope;", "also move and turn Balone."]),
    (3, "Sealed deck", ["Holds the drone; air can only pass", "through the propellers."]),
    (4, "Pressurised envelope", ["Inside pressure is higher than the room,", "so the soft shell stays full and taut."]),
    (5, "Bottom vents", ["Air leaves as a downward jet,", "which holds Balone up."]),
    (6, "Vent motor (4th motor)", ["Switches the flap direction to", "steer Balone left or right."]),
]
y = 200
for n, title, lines in items:
    badge(LX + 17, y - 7, n)
    text(LX + 48, y, title, 24, NAVY, "bold")
    for i, ln in enumerate(lines):
        text(LX + 48, y + 30 + i * 26, ln, 20, INK)
    y += 108

# ---------------- steering inset ----------------
iy = 860
add(f'<line x1="{LX}" y1="{iy-30}" x2="1540" y2="{iy-30}" stroke="#E4DED4" stroke-width="2"/>')
text(LX, iy + 6, "Steering with the vents", 24, NAVY, "bold")


def mini(ox, oy, d, label):
    # small neck + flaps angled by d (+1 = jet to the left, -1 = jet to the right)
    add(f'<path d="M{ox-110},{oy-50} C{ox-90},{oy-10} {ox-60},{oy} {ox-40},{oy} L{ox+40},{oy} '
        f'C{ox+60},{oy} {ox+90},{oy-10} {ox+110},{oy-50}" fill="{BLUE_L}" stroke="{NAVY}" stroke-width="4"/>')
    for fx in (ox - 27, ox, ox + 27):
        add(f'<line x1="{fx}" y1="{oy+4}" x2="{fx - d*14}" y2="{oy+36}" stroke="{NAVY}" stroke-width="5" stroke-linecap="round"/>')
    for fx in (ox - 27, ox, ox + 27):
        arrow(fx - d * 16, oy + 44, fx - d * 52, oy + 100, BLUE, 4, 13)
    # resulting motion
    arrow(ox + d * 20, oy - 78, ox + d * 95, oy - 78, ORANGE, 6, 20)
    text(ox, oy + 140, label, 19, INK, "normal", "middle")


mini(1060, iy + 125, +1, "jet to the left, Balone moves right")
mini(1380, iy + 125, -1, "jet to the right, Balone moves left")

text(70, H - 28, "Concept sketch, not to scale. Team Balone (MBZUAI), Stanford Center on Longevity Design Challenge 2026–27.", 17, MUTED)

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
       + "".join(el) + "</svg>")
open(OUT + ".svg", "w").write(svg)

doc = fitz.open(OUT + ".svg")
page = doc[0]
page.get_pixmap(dpi=144).save(OUT + ".png")
pdf = fitz.open("pdf", doc.convert_to_pdf())
pdf.save(OUT + ".pdf")
print("ok", page.rect)
