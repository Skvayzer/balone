"""Build the Phase I submission deck as a local .pptx, on the CAT proposal file as template.

The CAT title slide is kept and re-texted (its picture swapped for our render); the five
content slides are added on the file's blank layout with the same geometry conventions:
navy #203864 titles, an orange #D55E00 rule, a navy footer bar with section and page number,
a grey source line.  Coordinates are given in a 1920x1080 pixel frame and converted to EMU.

    python -m submission.deck.make_deck   ->  submission/Floaty_Phase1_deck.pptx
"""
from __future__ import annotations

import copy
import os

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "submission")
REPORTS = os.path.join(ROOT, "docs", "reports")
IMG = os.path.join(ROOT, "submission", "deck", "img")
os.makedirs(IMG, exist_ok=True)
TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "template_title.pptx")   # CAT title-slide layout, text blanked

NAVY, ORANGE, GREY, TEXT, PANEL, WHITE, LINE = ("203864", "D55E00", "5D6876", "202630", "F3F5F9", "FFFFFF", "C9D1D3")
FONT = os.environ.get("DECK_FONT", "Helvetica Neue")
SW, SH = 12179300, 6858000                         # EMU, same as the reference decks
PX, PY = SW / 1920, SH / 1080
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"


def rgb(h):
    return RGBColor.from_string(h)


def E(x, y, w, h):
    return Emu(int(x * PX)), Emu(int(y * PY)), Emu(int(w * PX)), Emu(int(h * PY))


# ----------------------------------------------------------------------------- images
def crop_to(src, dst, ratio, cy_frac=0.5):
    """Centre crop `src` to width/height = ratio, vertical centre at cy_frac of the height."""
    im = Image.open(src).convert("RGB")
    w, h = im.size
    if w / h > ratio:
        nw, nh = int(h * ratio), h
        x0, y0 = (w - nw) // 2, 0
    else:
        nw, nh = w, int(w / ratio)
        cy = int(h * cy_frac)
        y0 = min(max(0, cy - nh // 2), h - nh)
        x0 = 0
    im.crop((x0, y0, x0 + nw, y0 + nh)).save(dst, quality=92)
    return dst


B = os.path.join(ROOT, "outputs", "blender")
IM = {
    "cover": crop_to(f"{B}/v5_usage_indoor.png", f"{IMG}/cover.jpg", 1920 / 646, 0.49),   # the strip below the band
    "outdoor": crop_to(f"{B}/v5_usage_outdoor.png", f"{IMG}/outdoor.jpg", 660 / 412, 0.5),
    "robot": crop_to(f"{B}/v5_blender_03_threequarter.png", f"{IMG}/robot.jpg", 560 / 420, 0.5),
    "dock": crop_to(f"{B}/v5_blender_06_docked.png", f"{IMG}/dock.jpg", 560 / 280, 0.42),
    "sim": crop_to(os.path.join(REPORTS, "03_flight_path_mk5.png"), f"{IMG}/sim.jpg", 1120 / 420, 0.5),
}

# ----------------------------------------------------------------------------- template
prs = Presentation(TEMPLATE)
assert (prs.slide_width, prs.slide_height) == (SW, SH)
BLANK = next(l for l in prs.slide_layouts if l.name == "Blank")


def drop_slides_after(prs, keep):
    """Remove every slide after the first `keep` (python-pptx has no delete API)."""
    sldIdLst = prs.slides._sldIdLst
    for sldId in list(sldIdLst)[keep:]:
        prs.part.drop_rel(sldId.rId)
        sldIdLst.remove(sldId)


drop_slides_after(prs, 1)


def set_text(shape, lines):
    """Replace a text box's paragraphs with `lines`; every line is a copy of the first paragraph,
    so font, size, weight and colour are kept."""
    tf = shape.text_frame
    txBody = tf._txBody
    first = tf.paragraphs[0]._p
    for para in list(tf.paragraphs)[1:]:
        txBody.remove(para._p)
    runs = first.findall(A + "r")
    for r in runs[1:]:
        first.remove(r)
    for i, line in enumerate(lines):
        p_el = first if i == 0 else copy.deepcopy(first)
        if i > 0:
            txBody.append(p_el)
        p_el.find(A + "r").find(A + "t").text = line


# ----------------------------------------------------------------------------- primitives
def rect(slide, x, y, w, h, fill, line=None):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, *E(x, y, w, h))
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(fill)
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(0.75)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    return s


def text(slide, x, y, w, h, runs, size=14, color=TEXT, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, line_spacing=1.15, space_after=0):
    """runs: a string, or a list of paragraphs; each paragraph a string or (string, dict)."""
    tb = slide.shapes.add_textbox(*E(x, y, w, h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    tf.vertical_anchor = anchor
    paras = runs if isinstance(runs, list) else [runs]
    for i, p in enumerate(paras):
        s, opt = (p, {}) if isinstance(p, str) else p
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = opt.get("align", align)
        para.line_spacing = opt.get("line_spacing", line_spacing)
        para.space_after = Pt(opt.get("space_after", space_after))
        r = para.add_run()
        r.text = s
        f = r.font
        f.name = FONT
        f.size = Pt(opt.get("size", size))
        f.bold = opt.get("bold", bold)
        f.color.rgb = rgb(opt.get("color", color))
    return tb


def picture(slide, path, x, y, w, h):
    return slide.shapes.add_picture(path, *E(x, y, w, h))


def chrome(slide, title, section, page, source=None):
    """Title, orange rule, footer bar, page number, optional source line."""
    text(slide, 79, 50, 1762, 80, title, size=31, color=NAVY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    rect(slide, 79, 140, 1762, 3, ORANGE)
    rect(slide, 0, 1041, 1920, 39, NAVY)
    text(slide, 79, 1046, 1600, 28, f"{section}  ·  Floaty – Design proposal – Stanford Center on Longevity Design Challenge 2026–27",
         size=9, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    text(slide, 1762, 1045, 79, 30, str(page), size=10, color=WHITE, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    if source:
        text(slide, 84, 1000, 1760, 30, source, size=8, color=GREY, anchor=MSO_ANCHOR.MIDDLE)


def label_block(slide, x, y, w, label, body, label_size=17, body_size=13.5, body_h=None):
    text(slide, x, y, w, 32, label, size=label_size, color=NAVY, bold=True)
    text(slide, x, y + 42, w, body_h or 90, body, size=body_size, color=TEXT, line_spacing=1.2)


def callout(slide, x, y, w, h, heading, body, body_size=14, heading_color=ORANGE, body_color=NAVY, bold=True):
    rect(slide, x, y, w, h, PANEL)
    rect(slide, x, y, 8, h, ORANGE)
    text(slide, x + 30, y + 18, w - 50, 26, heading.upper(), size=11, color=heading_color, bold=True)
    text(slide, x + 30, y + 50, w - 50, h - 60, body, size=body_size, color=body_color, bold=bold, line_spacing=1.2)


def table(slide, x, y, w, col_fracs, rows, size=12.5, header_fill=NAVY, row_h=46):
    n_rows, n_cols = len(rows), len(rows[0])
    shp = slide.shapes.add_table(n_rows, n_cols, *E(x, y, w, row_h * n_rows))
    tbl = shp.table
    for j, fr in enumerate(col_fracs):
        tbl.columns[j].width = Emu(int(w * PX * fr))
    for i, row in enumerate(rows):
        tbl.rows[i].height = Emu(int(row_h * PY))
        for j, val in enumerate(row):
            c = tbl.cell(i, j)
            c.margin_left = c.margin_right = Emu(int(10 * PX))
            c.margin_top = c.margin_bottom = Emu(int(5 * PY))
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            c.fill.fore_color.rgb = rgb(header_fill if i == 0 else (WHITE if i % 2 else PANEL))
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.bold = i == 0
            r.font.color.rgb = rgb(WHITE if i == 0 else TEXT)
    return shp


# ----------------------------------------------------------------------------- slides
# 1. cover: the CAT title slide, re-texted, with our render in place of its picture
s = prs.slides[0]
by_name = {sh.name: sh for sh in s.shapes}
set_text(by_name["TextBox 3"], ["Floaty: a floating companion", "that guides the way"])
set_text(by_name["TextBox 5"], ["DESIGN PROPOSAL  ·  PHASE I"])
set_text(by_name["TextBox 7"], ["Human-centered robotics for navigating unfamiliar places, at any age"])
set_text(by_name["TextBox 8"], ["Team Futurist  •  MBZUAI  •  Category: Mobility and Physical Safety"])
set_text(by_name["TextBox 10"], ["TITLE  ·  Floaty – Design proposal  ·  Stanford Center on Longevity Design Challenge 2026–27  ·  Human-Centered Robotics for Longevity"])
set_text(by_name["TextBox 11"], ["1"])
set_text(by_name["TextBox 13"], ["Concept render from our CAD model, not a photograph. Lighting: Poly Haven (CC0)."])
# tidy the band: each line in its own clear strip (title 43-225, rule 245, subtitle 258-316, team 330-368)
by_name["TextBox 3"].top, by_name["TextBox 3"].height = Emu(int(43 * PY)), Emu(int(182 * PY))
by_name["TextBox 7"].top, by_name["TextBox 7"].height = Emu(int(258 * PY)), Emu(int(58 * PY))
by_name["TextBox 8"].top, by_name["TextBox 8"].height = Emu(int(330 * PY)), Emu(int(38 * PY))
for name, size in (("TextBox 3", 34), ("TextBox 7", 23), ("TextBox 8", 16)):
    for para in by_name[name].text_frame.paragraphs:
        for r in para.runs:
            r.font.size = Pt(size)
old_pic = by_name["Picture 1"]
pic = s.shapes.add_picture(IM["cover"], *E(0, 395, 1920, 646))          # below the white band: nothing hides the robot
tree = old_pic._element.getparent()
tree.remove(pic._element)
tree.insert(tree.index(old_pic._element), pic._element)                 # same z-order as the original picture
tree.remove(old_pic._element)

# 2. problem
s = prs.slides.add_slide(BLANK)
chrome(s, "Slide 1 · The problem, the people affected and the context", "1 – MOTIVATION", 2,
       "[11] Coughlan et al., Nature Reviews Neurology 14, 2018.  [12] CDC and University of Washington, Mall Walking: A Program Resource Guide, 2015.")
text(s, 79, 165, 1762, 44, "People stop going to places where they might get lost, at any age",
     size=20, color=TEXT, bold=True, anchor=MSO_ANCHOR.MIDDLE)
LX, LW = 79, 1030
label_block(s, LX, 235, LW, "Who",
            "Older adults whose sense of direction is fading: navigation declines early in mild cognitive impairment [11]. "
            "People recovering from surgery who must walk but tire. Children learning a route on their own.", body_h=90)
label_block(s, LX, 395, LW, "Where",
            "Hospitals and clinics with hundreds of rooms. Malls, where mall walking is an established programme [12]. "
            "Care homes. The home at night. Outside: the way to school, the park or the shop.", body_h=90)
label_block(s, LX, 550, LW, "What goes wrong",
            "Getting lost once means not going next time: missed appointments, fewer walks, less contact. "
            "Maps need a screen and eyes; family cannot always come along.", body_h=90)
callout(s, LX, 710, LW, 260, "Problem statement",
        "How can a person who cannot rely on a map, at any age, walk confidently through an unfamiliar place on their own, "
        "keep moving every day, and keep family or carers involved, with nothing to read, carry or trip over?", body_size=16)
picture(s, IM["outdoor"], 1180, 235, 660, 412)
text(s, 1180, 655, 660, 60, "Fig. 1. The guide on a park path: it floats ahead at walking pace and waits. Concept render from CAD.",
     size=10, color=GREY, line_spacing=1.2)

# 3. evidence
s = prs.slides.add_slide(BLANK)
chrome(s, "Slide 2 · What the evidence says and why it matters", "2 – EVIDENCE", 3,
       "[2] Zhang et al., Sensors 24(1):297, 2024.  [3] Holt-Lunstad et al., 2015.  [5] WHO, 2020.  [6] CDC, Older Adult Falls.  "
       "[10] Guthold et al., Lancet Global Health, 2018.  [11] Coughlan et al., Nat. Rev. Neurol., 2018.")
text(s, 79, 165, 1762, 44, "Losing the way costs health three times: the trip, the activity and the contact",
     size=20, color=TEXT, bold=True, anchor=MSO_ANCHOR.MIDDLE)
stats = [("Early", "Spatial navigation declines before memory in preclinical Alzheimer’s disease; getting lost is often the first sign [11]."),
         ("150 min", "of moderate activity a week is the WHO target for adults [5]; over a quarter of adults worldwide miss it [10]."),
         ("1 in 4", "adults 65+ falls each year, most at home; fear of falling itself restricts activity [6]."),
         ("+29%", "higher mortality with social isolation, +32% for living alone [3].")]
cw, gap = 410, 40
for i, (big, body) in enumerate(stats):
    x = 79 + i * (cw + gap)
    rect(s, x, 250, cw, 6, ORANGE)
    text(s, x, 275, cw, 110, big, size=54, color=NAVY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x, 395, cw, 170, body, size=14, color=TEXT, line_spacing=1.25)
callout(s, 79, 640, 1762, 200, "Why it matters for design",
        "Guidance must not depend on reading a screen or remembering a cue, for a child, a tired patient or an older adult alike. "
        "Following something visible ahead of you is intuitive, and a propelled balloon has been shown to guide people this way with low cognitive load [2].",
        body_size=16, heading_color=NAVY, body_color=TEXT, bold=False)

# 4. landscape
s = prs.slides.add_slide(BLANK)
chrome(s, "Slide 3 · What currently exists and where it falls short", "3 – RELATED WORK", 4,
       "[1] Tan et al., Flying Guide Dog, arXiv:2108.07007, 2021.  [2] Zhang et al., The Aerial Guide Dog, Sensors 24(1):297, 2024.  "
       "[3] Avila et al., ASSETS 2015.  [4] Avila Soto et al., ASSETS 2017.")
text(s, 79, 165, 1762, 44, "Guidance today: a screen, a sign, a floor robot, or a person who is not always there",
     size=20, color=TEXT, bold=True, anchor=MSO_ANCHOR.MIDDLE)
rows = [["System", "How it guides", "Where it falls short for a walker who cannot rely on a screen"],
        ["Phone maps, hospital wayfinding apps", "Screen and voice, turn by turn", "Needs a phone in hand, good eyes and attention; positioning fails inside buildings"],
        ["Signage, volunteers, greeters", "Read a sign, or ask a person", "Signs need eyesight and memory; a person is not always there, and many will not ask"],
        ["Wheeled guide robots (airports, large hospitals)", "Drives ahead at floor level", "Blocked by crowds, thresholds and clutter; knee height in a crowd; institutional cost"],
        ["Home companion robots (ElliQ, Astro, temi)", "Conversation, reminders, some follow", "Cannot lead a walk through a building; floor robots stop at stairs and are a trip hazard"],
        ["Flying guides: leashed drones [1, 3, 4], propelled balloon [2]", "Pull on a string or a rod", "Built for blind users; drones noisy, 13 min of flight; balloon steered by a researcher"]]
table(s, 79, 240, 1762, [0.27, 0.27, 0.46], rows, size=13, row_h=76)
callout(s, 79, 770, 1762, 160, "The gap",
        "Nobody has made an everyday guide for all ages that leads at eye level above a crowd, needs nothing in the hand, "
        "cannot be tripped over, and lets family or staff set the destination.", body_size=16, heading_color=NAVY, body_color=TEXT, bold=False)

# 5. opportunity + requirements
s = prs.slides.add_slide(BLANK)
chrome(s, "Slide 4 · Opportunity and key design requirements", "4 – OPPORTUNITY AND REQUIREMENTS", 5,
       "Engineering figures are our own calculations from sourced component masses, propeller sizing and a MuJoCo flight model: estimates, not measurements.  [2] Zhang et al., Sensors 2024.")
text(s, 79, 165, 1762, 44, "A floating guide leads by where it is: eye level, quiet, soft, never underfoot",
     size=20, color=TEXT, bold=True, anchor=MSO_ANCHOR.MIDDLE)
LW = 1140
text(s, 79, 240, LW, 30, "Why a robot, and why this kind", size=17, color=NAVY, bold=True)
bul = ["•  Following something ahead needs no screen, no reading, no memory of the route [2].",
       "•  Floating puts it at eye level above heads and carts, off the floor where feet and canes are.",
       "•  Helium carries it; propellers only steer, at a few grams of thrust: quiet and soft.",
       "•  Family, staff or friends set the destination and can watch the walk."]
text(s, 79, 278, LW, 190, [(b, {"space_after": 6}) for b in bul], size=14, color=TEXT, line_spacing=1.2)
text(s, 79, 492, LW, 32, "Key design requirements, with our feasibility estimates", size=17, color=NAVY, bold=True)
req = [["Requirement", "Current estimate (CAD with sourced masses, simulated flight)"],
       ["Floats unpowered for hours", "253 L helium: 228 to 240 g lift vs 213 g dry mass"],
       ["Quiet enough for a ward", "Four ducted props at 3 gf; target under 35 dB(A) at 1 m"],
       ["Leads, turns, waits", "Simulated: 0.5 m/s, 90° in 5 s, holds in a 0.4 m/s draft"],
       ["Safe at any age", "Soft film envelope, guarded props, 0.04 J at full speed"],
       ["Affordable", "About $250 to $440 per unit; helium is the running cost"]]
table(s, 79, 540, LW, [0.34, 0.66], req, size=12.5, row_h=48)
picture(s, IM["robot"], 1280, 240, 560, 420)
picture(s, IM["dock"], 1280, 676, 560, 280)
text(s, 1280, 962, 560, 30, "Fig. 2. CAD renderings: the robot and its ceiling dock.", size=10, color=GREY)

# 6. open questions
s = prs.slides.add_slide(BLANK)
chrome(s, "Slide 5 · Open questions and assumptions to test", "5 – OPEN QUESTIONS", 6,
       "[2] Zhang et al., Sensors 24(1):297, 2024.  Full engineering record (parts with sourced masses, physics, propeller sizing, simulation) available on request.")
cols = [("People", ["•  Do walkers of each age follow a floating guide with less effort than signs or a phone? NASA-TLX, wrong turns.",
                    "•  Does it bring trips back: appointments kept, walks to school or the park, residents leaving their room?",
                    "•  Helper, pet or spectacle? Acceptability in a crowd and with cognitive change."]),
        ("Engineering", ["•  Positioning in a mall, a hospital or a park, keeping 1 to 2 m ahead of the person.",
                         "•  Drafts and light wind: simulation holds position to 0.4 m/s; a ribbon on windier days.",
                         "•  Measured noise against 35 dB(A); helium top-up interval; docking in a building."]),
        ("How we would test", ["•  Wizard-of-Oz first, as in [2]: a balloon steered by a researcher on real routes in a corridor, a mall, a care home and a park.",
                               "•  Measures: NASA-TLX, SUS, trips per week, UCLA Loneliness (3-item), interviews with users, family and staff.",
                               "•  Bench gates before field trials: noise, lift on real film, draft hold, dock capture."])]
cw, gap = 560, 41
for i, (h, items) in enumerate(cols):
    x = 79 + i * (cw + gap)
    text(s, x, 170, cw, 30, h, size=17, color=NAVY, bold=True)
    text(s, x, 206, cw, 300, [(b, {"space_after": 6}) for b in items], size=13.5, color=TEXT, line_spacing=1.2)
picture(s, IM["sim"], 79, 540, 1120, 420)
callout(s, 1240, 540, 601, 300, "Implication",
        "If a floating guide proves easier than signs and screens, buildings can lend one at the door and a home can keep one on the ceiling. "
        "The same guide becomes play: a mystery walk to a surprise dinner, or a treasure hunt.",
        body_size=14, bold=False, body_color=TEXT)
text(s, 1240, 862, 601, 100, "Fig. 3. Simulated flight test (MuJoCo), drawn from the logged trajectory: 1 hover, climb and descend; "
     "2 forward 2 m; 3 sideways 1 m, turn, hold in a 0.4 m/s draft; 4 motors off, rising into the ceiling dock.",
     size=10, color=GREY, line_spacing=1.2)

path = os.path.join(OUT, "Floaty_Phase1_deck.pptx")
prs.save(path)
print("wrote", path)
