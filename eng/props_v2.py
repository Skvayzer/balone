"""Mk5 propeller: a real airfoil blade instead of the Mk4 cambered plate.

- NACA 4-digit sections (4 % camber at 40 % chord), thickness 11 % c at the root
  tapering to 6 % c at the tip, never thinner than 0.7 mm (printable, two 0.4 mm walls)
  with a 0.3 mm trailing edge.
- Chord law: 0.24 R at the root, 0.30 R at 0.45 R, elliptical tip from 0.85 R.
- Geometric pitch 0.42 D with the outer 20 % unloaded by 2 deg (tip-vortex noise).
- Tip swept back 12 % R over the outer quarter (spreads the blade-passing tone).
- Hub 9 mm x 6 mm with a shaft bore, a flat-top chamfer and a 1 mm root fillet zone
  (blade starts inside the hub so it fuses into one solid).
Thrust axis +Z, rotation seen from +Z is counter-clockwise."""
from __future__ import annotations

import math

import cadquery as cq
from cadquery import Vector

PLA = 1.24e-3
HUB_D, HUB_H, SHAFT = 9.0, 6.0, 1.0        # BetaFPV 1102: 1.0 mm shaft, press fit


def naca_section(c: float, tc: float, m: float = 0.04, p: float = 0.4, n: int = 22):
    """Closed outline, x along chord (LE at -0.3c), y up (suction side +)."""
    top, bot = [], []
    for i in range(n + 1):
        x = 0.5 * (1 - math.cos(math.pi * i / n))              # cosine spacing
        yc = m / p ** 2 * (2 * p * x - x * x) if x < p else m / (1 - p) ** 2 * (1 - 2 * p + 2 * p * x - x * x)
        yt = 5 * tc * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1015 * x ** 4)
        yt = max(yt, 0.15 / c * 0.5 * (1 if x > 0.02 else 0))          # 0.3 mm TE / min skin
        top.append(((x - 0.3) * c, (yc + yt) * c))
        bot.append(((x - 0.3) * c, (yc - yt) * c))
    return top + bot[::-1][1:-1]


def chord(x: float, R: float) -> float:
    if x <= 0.45:
        c = 0.24 + 0.06 * math.sin(math.pi / 2 * (x - 0.16) / 0.29)
    else:
        c = 0.30 - 0.20 * (x - 0.45) / 0.55
    if x > 0.85:
        c *= math.sqrt(max(0.0, 1 - ((x - 0.85) / 0.15) ** 2)) * 0.85 + 0.15
    return c * R


def blade(R: float, pitch: float) -> cq.Shape:
    wires = []
    x0 = (HUB_D / 2 - 1.5) / R                                # root buried in the hub
    xs = [x0, 0.16, 0.22, 0.30, 0.40, 0.50, 0.60, 0.70, 0.78, 0.85, 0.91, 0.96, 0.995]
    for x in xs:
        r = x * R
        c = chord(max(x, 0.16), R)
        tc = max(0.11 - 0.05 * (x - 0.16) / 0.84, 0.7 / c)
        beta = math.atan(pitch / (2 * math.pi * r)) - math.radians(2.0 * max(0.0, (x - 0.8) / 0.2))
        sweep = 0.12 * R * max(0.0, (x - 0.75) / 0.25) ** 2
        o = Vector(r, -sweep, 0)
        cd = Vector(0, math.cos(beta), math.sin(beta))           # chord direction, rotated by pitch
        nrm = Vector(1, 0, 0)
        pl = cq.Plane(origin=o.toTuple(), xDir=cd.toTuple(), normal=nrm.toTuple())
        pts = [pl.toWorldCoords(p) for p in naca_section(c, tc)]
        wires.append(cq.Wire.makePolygon(pts, close=True))
    try:
        s = cq.Solid.makeLoft(wires, ruled=False)
        if not s.isValid():
            raise ValueError
    except Exception:                                          # noqa: BLE001
        s = cq.Solid.makeLoft(wires, ruled=True)
    return s


def hub() -> cq.Shape:
    h = (cq.Workplane("XY", origin=(0, 0, -HUB_H / 2)).circle(HUB_D / 2).extrude(HUB_H)
         .faces(">Z").chamfer(0.8).faces(">Z").workplane().hole(SHAFT))
    return h.val()


_CACHE: dict = {}


def make_prop(D: float, B: int = 3, pitch_ratio: float = 0.42) -> cq.Shape:
    key = (D, B, pitch_ratio)
    if key in _CACHE:
        return _CACHE[key]
    R = D / 2
    b = blade(R, pitch_ratio * D)
    s = hub()
    for i in range(B):
        s = s.fuse(b.rotate((0, 0, 0), (0, 0, 1), 360.0 * i / B))
    s = s.clean()
    if not s.isValid() or len(s.Solids()) != 1:
        raise ValueError("prop is not one valid solid")
    _CACHE[key] = s
    return s


def mass_g(D: float) -> float:
    return make_prop(D).Volume() * PLA


if __name__ == "__main__":
    import os
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import bemt
    from cadquery import exporters
    os.makedirs("eng/props", exist_ok=True)
    for D in (90.0, 100.0):
        s = make_prop(D)
        bb = s.BoundingBox()
        rpm = bemt.rpm_for_thrust(D / 1000, 3, 0.0294, root_c=0.24, tip_c=0.10)
        T, Qt, P, vtip, Re, FM = bemt.prop_perf(D / 1000, 3, rpm, root_c=0.24, tip_c=0.10)[:6]
        print(f"D={D:.0f}: {mass_g(D):.2f} g, {bb.zlen:.1f} mm tall, 3 gf at {rpm:.0f} rpm, "
              f"tip {vtip:.1f} m/s, {P:.2f} W, Re {Re:.0f}, FM {FM:.2f}")
        exporters.export(s, f"eng/props/prop_v2_{D:.0f}.stl", tolerance=0.03, angularTolerance=0.08)
