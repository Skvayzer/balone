"""Phase 2b - printable propeller candidates for the bench test.

Conventional blades approximate the BEMT design family (0.42 D pitch).
The toroidal candidate is experimental geometry, not a validated BEMT design.

  prop_90_3b_baseline     plain 3-blade, cambered plate      - the control
  prop_90_3b_serrated     owl-wing leading-edge serrations   - broadband noise
  prop_90_toroidal        two closed-loop blades             - tip-vortex / tonal noise
  prop_100_3b_vertical    the 100 mm vertical-axis prop

Print: 0.1 mm layers, 100 % infill, PLA or PETG, blade face down on a raft.
Shaft bore defaults to 1.5 mm (1102-class motors); set SHAFT for 1.0 mm.
Writes outputs/props/*.stl and docs/reports/02b_props.md.
"""
from __future__ import annotations

import math
import os

import cadquery as cq
from cadquery import Vector, exporters

HERE = os.path.dirname(os.path.abspath(__file__))
PROPS = os.path.join(os.path.dirname(HERE), "outputs", "props")
OUT = os.path.join(os.path.dirname(HERE), "docs", "reports")
SHAFT = 1.5           # mm, motor shaft
HUB_D = 9.0
HUB_H = 5.0
THICK = 0.8           # blade plate thickness, mm (two 0.4 mm perimeters)
CAMBER = 0.04


def plate_section(c: float, t: float = THICK, camber: float = CAMBER, n: int = 16):
    """Closed 2D outline of a cambered plate: x along the chord, y across it."""
    top, bot = [], []
    for i in range(n + 1):
        x = i / n
        yc = camber * c * 4 * x * (1 - x)                 # parabolic camber line
        # elliptical thickness taper toward both edges keeps the LE/TE printable
        th = t * (0.45 + 0.55 * math.sin(math.pi * x) ** 0.5)
        top.append((x * c - c * 0.3, yc + th / 2))
        bot.append((x * c - c * 0.3, yc - th / 2))
    return top + bot[::-1]


def section_wire(origin: Vector, chord_dir: Vector, normal: Vector, c: float, **kw):
    chord_dir = chord_dir.normalized()
    normal = normal.normalized()
    chord_dir = (chord_dir - normal * chord_dir.dot(normal)).normalized()
    pl = cq.Plane(origin=origin.toTuple(), xDir=chord_dir.toTuple(), normal=normal.toTuple())
    pts = [pl.toWorldCoords(p) for p in plate_section(c, **kw)]
    return cq.Wire.makePolygon(pts, close=True)


def pitch_angle(r: float, pitch: float) -> float:
    return math.atan(pitch / (2 * math.pi * r))


def chord_at(x: float, R: float, root=0.28, tip=0.13) -> float:
    """x = r/R.  Rounded tip."""
    c = R * (root + (tip - root) * (x - 0.2) / 0.8)
    if x > 0.9:
        c *= math.sqrt(max(0.0, 1 - ((x - 0.9) / 0.1) ** 2)) * 0.9 + 0.1
    return c


def straight_blade(R: float, pitch: float, serration: float = 0.0, wavelength: float = 6.0,
                   n: int = 26) -> cq.Shape:
    """One blade along +X from the hub to the tip, thrust along +Z."""
    # A structural root inside the hub connects the lifting span at 0.2 R.
    # Previously the blade started at 9 mm on a hub of radius 4.5 mm.
    beta_root = pitch_angle(0.2 * R, pitch)
    wires = [section_wire(Vector(0.75 * HUB_D / 2, 0, 0),
                          Vector(0, math.cos(beta_root), math.sin(beta_root)),
                          Vector(1, 0, 0), 3.0)]
    for i in range(n + 1):
        x = 0.2 + 0.8 * i / n
        r = x * R
        beta = pitch_angle(r, pitch)
        c = chord_at(x, R)
        # pitch rotates the chord from the tangential direction (+Y) toward +Z
        cd = Vector(0, math.cos(beta), math.sin(beta))
        o = Vector(r, 0, 0)
        if serration > 0 and 0.35 < x < 0.95:
            # leading-edge serration: push the LE forward (along -chord),
            # keep the trailing edge where it was
            s = serration * (0.5 + 0.5 * math.sin(2 * math.pi * r / wavelength))
            o = o - cd * (s * 0.7)  # TE is at +0.7 chord in plate_section
            c = c + s
        wires.append(section_wire(o, cd, Vector(1, 0, 0), c))
    root = cq.Solid.makeLoft(wires[:2], ruled=True)
    # A smooth loft can overshoot the rapidly varying serration stations and
    # create an invalid shell. Piecewise ruled sections retain valid topology.
    return root.fuse(cq.Solid.makeLoft(wires[1:], ruled=serration > 0))


def toroidal_blade(R: float, pitch: float, span_deg: float = 62.0, z_sep: float = 7.0,
                   n: int = 44, s0: float = 0.04, s1: float = 0.96) -> cq.Shape:
    """One closed-loop blade: out along one element, round the tip, back along the
    other, finishing lower on the hub.  Thrust along +Z.  Ruled loft (a spline loft
    overshoots where the section orientation swings round the tip)."""
    wires = []
    rh = 0.2 * R

    def path(s):
        rho = rh + (R - rh) * math.sin(math.pi * s) ** 0.85
        phi = math.radians(span_deg) * (s - 0.5)
        return Vector(rho * math.cos(phi), rho * math.sin(phi), -z_sep * s), rho, phi

    for i in range(n + 1):
        s = s0 + (s1 - s0) * i / n
        o, rho, phi = path(s)
        o2, _, _ = path(min(1.0, s + 1e-3))
        tng = o2 - o
        beta = pitch_angle(max(rho, rh), pitch)
        tangential = Vector(-math.sin(phi), math.cos(phi), 0)
        cd = tangential * math.cos(beta) + Vector(0, 0, math.sin(beta))
        c = chord_at(min(rho / R, 1.0), R, root=0.24, tip=0.14) * (0.8 + 0.2 * math.sin(math.pi * s))
        wires.append(section_wire(o, cd, tng, c))
    blade = cq.Solid.makeLoft(wires, ruled=True)
    # Join both loop ends to the hub without changing the experimental outer loop.
    for s, end_wire in ((s0, wires[0]), (s1, wires[-1])):
        o, rho, phi = path(s)
        inner = Vector(0.75 * HUB_D / 2 * math.cos(phi),
                       0.75 * HUB_D / 2 * math.sin(phi), o.z)
        translated = end_wire.translate((inner - o).toTuple())
        blade = blade.fuse(cq.Solid.makeLoft([translated, end_wire], ruled=True))
    return blade


def hub(h: float = HUB_H, z0: float = -HUB_H / 2) -> cq.Shape:
    return (cq.Workplane("XY", origin=(0, 0, z0)).circle(HUB_D / 2).extrude(h)
            .faces(">Z").workplane().hole(SHAFT).val())


def assemble(blades: list[cq.Shape], hub_shape: cq.Shape) -> cq.Shape:
    s = hub_shape
    for b in blades:
        s = s.fuse(b)
    if not s.isValid() or len(s.Solids()) != 1:
        raise ValueError("Propeller must be one valid solid connected to its hub")
    return s


def make_conventional(D: float, B: int, serration: float = 0.0, name: str = ""):
    R = D / 2
    pitch = 0.42 * D
    blade = straight_blade(R, pitch, serration=serration)
    blades = [blade.rotate((0, 0, 0), (0, 0, 1), 360.0 * i / B) for i in range(B)]
    s = assemble(blades, hub())
    return s


def make_toroidal(D: float, loops: int = 2):
    R = D / 2
    pitch = 0.42 * D
    blade = toroidal_blade(R, pitch)
    blades = [blade.rotate((0, 0, 0), (0, 0, 1), 360.0 * i / loops) for i in range(loops)]
    return assemble(blades, hub(h=HUB_H + 8.0, z0=-HUB_H / 2 - 8.0))


def main():
    os.makedirs(PROPS, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    rows = []
    jobs = [
        ("prop_90_3b_baseline", lambda: make_conventional(90.0, 3),
         "control: plain cambered-plate 3-blade"),
        ("prop_90_3b_serrated", lambda: make_conventional(90.0, 3, serration=2.2),
         "owl-wing leading-edge serrations, 2.2 mm x 6 mm pitch"),
        ("prop_90_toroidal", lambda: make_toroidal(90.0),
         "two closed-loop blades, 62 deg span, 7 mm endpoint drop; variable branch spacing"),
        ("prop_100_3b_vertical", lambda: make_conventional(100.0, 3),
         "vertical-axis prop, 6 gf class"),
        ("prop_90_2b_slow", lambda: make_conventional(90.0, 2),
         "2-blade: compare blade-passing frequency and noise at equal thrust"),
    ]
    for name, fn, note in jobs:
        try:
            s = fn()
            path = os.path.join(PROPS, f"{name}.stl")
            exporters.export(s, path, tolerance=0.02, angularTolerance=0.05)
            bb = s.BoundingBox()
            vol = s.Volume() / 1000.0
            mass = vol * 1.24                               # PLA g/cm3
            rows.append((name, note, f"{bb.xlen:.0f} x {bb.ylen:.0f} x {bb.zlen:.1f}", f"{mass:.2f} g"))
            print(f"ok   {name:24s} {bb.xlen:5.1f} x {bb.ylen:5.1f} x {bb.zlen:4.1f} mm  {mass:.2f} g PLA")
        except Exception as e:
            rows.append((name, note, "FAILED", str(e)[:60]))
            print(f"FAIL {name}: {e}")
    md = ["# Printable propeller candidates\n",
          "_Phase 2b. Generated by `analysis/props.py` into `outputs/props/`. Conventional blades "
          "approximate the BEMT family; toroidal performance is unmodelled. Masses include "
          "structural roots. One connected solid is required before export._\n",
          "| file | what it tests | size mm | printed mass |", "|---|---|---|---|"]
    for r in rows:
        md.append(f"| `{r[0]}.stl` | {r[1]} | {r[2]} | {r[3]} |")
    md.append("")
    md.append("Printing starting point: 0.1 mm layers, 100 % infill, 2 perimeters. Inspect "
              "each sliced geometry for unsupported spans; the toroidal loop needs its own "
              "orientation/support trial. Weigh and balance every print, inspect root strength, "
              "and qualify retention and overspeed on a guarded stand. Bore is "
              f"{SHAFT} mm; verify the fitted shaft and hub dimensions.\n")
    md.append("What each one is for:\n")
    md.append("* **Baseline** sets the reference the others must beat at *equal thrust*, not "
              "equal rpm.")
    md.append("* **Serrated** tests an unvalidated leading-edge modification. No dB benefit "
              "is established for this geometry and Reynolds number.")
    md.append("* **Toroidal** targets the tip vortex and the blade-passing tone. The MIT Lincoln "
              "Lab 2022 technology highlight reports a quieter commercial-drone prototype, "
              "not a validated 90 mm / 3 gf design. This loop's pitch, camber orientation and "
              "element spacing require redesign/measurement; see 07_codex_review.md.")
    md.append("* **2-blade** tests the A-weighting argument from 02a: fewer blades at "
              "a lower blade-passing frequency.")
    md.append("* **100 mm vertical** is the fourth actuator; same family, bigger.\n")
    open(os.path.join(OUT, "02b_props.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
