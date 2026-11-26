"""Phase 5b - dimensioned drawings: general arrangement (3 views) and parts.
Writes outputs/drawings/mk4_GA.pdf/.png and mk4_parts.pdf/.png.  Millimetres."""
from __future__ import annotations

import math
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Rectangle, Circle, Polygon

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cad.mk4.model as V4                                    # noqa: E402
from cad.mk4.params import V4 as Q, R                   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DRW = os.path.join(os.path.dirname(HERE), "outputs", "drawings")
D2R = math.pi / 180


def dim(ax, p1, p2, text, off=0.0, horiz=True, fs=7):
    """Dimension line between p1 and p2, offset perpendicular by `off`."""
    (x1, y1), (x2, y2) = p1, p2
    if horiz:
        y = y1 + off
        ax.plot([x1, x1], [y1, y], "k-", lw=0.4); ax.plot([x2, x2], [y2, y], "k-", lw=0.4)
        ax.annotate("", xy=(x1, y), xytext=(x2, y), arrowprops=dict(arrowstyle="<->", lw=0.6))
        ax.text((x1 + x2) / 2, y + (6 if off >= 0 else -14), text, ha="center", fontsize=fs)
    else:
        x = x1 + off
        ax.plot([x1, x], [y1, y1], "k-", lw=0.4); ax.plot([x2, x], [y2, y2], "k-", lw=0.4)
        ax.annotate("", xy=(x, y1), xytext=(x, y2), arrowprops=dict(arrowstyle="<->", lw=0.6))
        ax.text(x + (6 if off >= 0 else -6), (y1 + y2) / 2, text, va="center", fontsize=fs,
                ha="left" if off >= 0 else "right", rotation=90)


def profile_rz():
    p = V4.profile(n=120)
    return np.array([q[0] for q in p]), np.array([q[1] for q in p])


def side_view(ax):
    r, z = profile_rz()
    ax.plot(r, z, "k-", lw=1.2); ax.plot(-r, z, "k-", lw=1.2)
    # visor band on the front
    el = np.linspace(Q["visor_el"] - 20, Q["visor_el"] + 24, 30) * D2R
    ax.plot(R * np.cos(el), R * np.sin(el), color="#223", lw=5, solid_capstyle="round")
    # waist ring
    ax.plot([-Q["ring_r"], Q["ring_r"]], [Q["ring_z"]] * 2, "k-", lw=2)
    # gondola
    gx, gz, gl, gh = Q["gond_x"], Q["gond_z"], Q["gond_l"], Q["gond_h"]
    ax.add_patch(Rectangle((gx - gl / 2, gz - gh), gl, gh, fc="#eee", ec="k", lw=1))
    # ring props (front one edge-on, rear two as ellipses) and arms
    rg = Q["prop_d"] / 2 + Q["guard_gap"]
    for i in range(3):
        a = (120 * i) * D2R
        x = Q["thr_r"] * math.cos(a)
        ax.add_patch(Ellipse((x, Q["thr_z"]), 2 * rg * max(abs(math.sin(a)), 0.04), 2 * rg,
                             fc="none", ec="k", lw=0.8))
        ax.plot([Q["ring_r"] * math.cos(a), x], [Q["ring_z"], Q["thr_z"]], "k-", lw=0.8)
    # vertical prop
    rv = Q["vert_prop_d"] / 2 + Q["guard_gap"]
    ax.plot([gx - rv, gx + rv], [Q["vert_z"]] * 2, "k-", lw=1.5)
    ax.plot([gx, gx], [gz - gh, Q["vert_z"]], "k-", lw=0.8)
    # CB / CoM
    ax.plot(0, 32.8, "k+", ms=10); ax.text(10, 40, "CB", fontsize=7)
    ax.plot(0, -190, "ko", ms=4); ax.text(10, -200, "CoM", fontsize=7)
    ax.annotate("", xy=(0, 32.8), xytext=(0, -190), arrowprops=dict(arrowstyle="<->", lw=0.6, color="gray"))
    ax.text(-14, -80, "230", fontsize=7, rotation=90, color="gray", ha="right")
    # dimensions
    dim(ax, (-R, R), (R, R), f"{2*R:.0f}", off=40)
    dim(ax, (R, 0), (R, R), f"{R:.0f}", off=50, horiz=False)
    zt, zb = R, -1.095 * R
    dim(ax, (-R, zt), (-R, zb), f"{zt-zb:.0f}", off=-60, horiz=False)
    dim(ax, (-Q["ring_r"], Q["ring_z"]), (Q["ring_r"], Q["ring_z"]), f"waist ring {2*Q['ring_r']:.0f}", off=-28)
    dim(ax, (0, Q["thr_z"]), (Q["thr_r"], Q["thr_z"]), f"{Q['thr_r']:.0f}", off=-rg - 20)
    dim(ax, (R + 90, 0), (R + 90, Q["thr_z"]), f"{-Q['thr_z']:.0f}", off=0, horiz=False)
    dim(ax, (gx - gl / 2, gz - gh), (gx + gl / 2, gz - gh), f"{gl:.0f}", off=-18)
    dim(ax, (R + 90, gz - gh), (R + 90, Q["vert_z"]), f"{gz-gh-Q['vert_z']:.0f}", off=0, horiz=False)
    ax.set_title("SIDE  (looking along -Y; front is +X, right)", fontsize=9)


def front_view(ax):
    r, z = profile_rz()
    ax.plot(r, z, "k-", lw=1.2); ax.plot(-r, z, "k-", lw=1.2)
    # visor outline in face coords -> y = u, z = zc + v (flattened, for the drawing)
    zc = R * math.sin(Q["visor_el"] * D2R)
    pts = [(u, zc + v) for (u, v) in V4.VISOR_OUTLINE]
    ax.add_patch(Polygon(pts, closed=True, fc="#223", ec="#99a", lw=1))
    w, h = Q["matrix_cols"] * Q["matrix_pitch"], Q["matrix_rows"] * Q["matrix_pitch"]
    ax.add_patch(Rectangle((-w / 2, zc + Q["matrix_v"] - h / 2), w, h, fc="none", ec="#4cf", lw=0.8, ls="--"))
    # fins
    for sgn in (+1, -1):
        e0, e1 = Q["fin_el0"] * D2R, Q["fin_el1"] * D2R
        p0 = (sgn * Q["fin_r0"] * math.cos(e0), Q["fin_r0"] * math.sin(e0))
        p1 = (sgn * Q["fin_r1"] * math.cos(e1), Q["fin_r1"] * math.sin(e1))
        n = (-(p1[1] - p0[1]), p1[0] - p0[0]); L = math.hypot(*n); n = (n[0] / L, n[1] / L)
        w0, w1 = Q["fin_w0"] / 2, Q["fin_w1"] / 2
        poly = [(p0[0] + n[0] * w0, p0[1] + n[1] * w0), (p1[0] + n[0] * w1, p1[1] + n[1] * w1),
                (p1[0] - n[0] * w1, p1[1] - n[1] * w1), (p0[0] - n[0] * w0, p0[1] - n[1] * w0)]
        ax.add_patch(Polygon(poly, closed=True, fc="#9cf", ec="k", lw=0.8, alpha=0.8))
    # ring props
    rg = Q["prop_d"] / 2 + Q["guard_gap"]
    for i in range(3):
        a = (120 * i) * D2R
        y = Q["thr_r"] * math.sin(a)
        ax.add_patch(Ellipse((y, Q["thr_z"]), 2 * rg * max(abs(math.cos(a)), 0.04), 2 * rg,
                             fc="none", ec="k", lw=0.8))
    ax.plot([-Q["ring_r"], Q["ring_r"]], [Q["ring_z"]] * 2, "k-", lw=2)
    gz, gw, gh = Q["gond_z"], Q["gond_w"], Q["gond_h"]
    ax.add_patch(Rectangle((-gw / 2, gz - gh), gw, gh, fc="#eee", ec="k", lw=1))
    rv = Q["vert_prop_d"] / 2 + Q["guard_gap"]
    ax.plot([-rv, rv], [Q["vert_z"]] * 2, "k-", lw=1.5)
    # dims
    tip = Q["fin_r1"] * math.cos(Q["fin_el1"] * D2R)
    dim(ax, (-tip, R + 30), (tip, R + 30), f"over fins {2*tip:.0f}", off=30)
    dim(ax, (-w / 2, zc - 120), (w / 2, zc - 120), f"pixel face {w:.0f} x {h:.0f}", off=-10)
    dim(ax, (-gw / 2, gz - gh), (gw / 2, gz - gh), f"{gw:.0f}", off=-18)
    zt = R; zb = Q["vert_z"] - 8
    dim(ax, (-R - 40, zt), (-R - 40, zb), f"overall {zt-zb:.0f}", off=-40, horiz=False)
    ax.set_title("FRONT  (looking along -X)", fontsize=9)


def top_view(ax):
    ax.add_patch(Circle((0, 0), R, fc="none", ec="k", lw=1.2))
    ax.add_patch(Circle((0, 0), 0.47 * R, fc="none", ec="k", lw=0.6, ls="--"))
    ax.add_patch(Circle((0, 0), Q["ring_r"], fc="none", ec="k", lw=2))
    # visor arc
    th = np.linspace(-Q["visor_half_az"], Q["visor_half_az"], 40) * D2R
    ax.plot(R * np.cos(th), R * np.sin(th), color="#223", lw=5)
    rg = Q["prop_d"] / 2 + Q["guard_gap"]
    for i in range(3):
        a = (120 * i) * D2R
        hx, hy = Q["thr_r"] * math.cos(a), Q["thr_r"] * math.sin(a)
        ax.plot([Q["ring_r"] * math.cos(a), hx], [Q["ring_r"] * math.sin(a), hy], "k-", lw=0.8)
        # disc seen edge-on along the radial direction
        ax.plot([hx - rg * math.cos(a), hx + rg * math.cos(a)],
                [hy - rg * math.sin(a), hy + rg * math.sin(a)], "k-", lw=1.5)
        ax.annotate("", xy=(hx - 18 * math.sin(a), hy + 18 * math.cos(a)), xytext=(hx, hy),
                    arrowprops=dict(arrowstyle="->", lw=0.8, color="#06c"))
    gx = Q["gond_x"]
    ax.add_patch(Rectangle((gx - Q["gond_l"] / 2, -Q["gond_w"] / 2), Q["gond_l"], Q["gond_w"], fc="#eee", ec="k"))
    ax.add_patch(Circle((gx, 0), Q["vert_prop_d"] / 2 + Q["guard_gap"], fc="none", ec="k", lw=1))
    for sgn in (+1, -1):
        y0, y1 = Q["fin_r0"] * math.cos(Q["fin_el0"] * D2R), Q["fin_r1"] * math.cos(Q["fin_el1"] * D2R)
        ax.add_patch(Polygon([(-Q["fin_w0"] / 2, sgn * y0), (Q["fin_w0"] / 2, sgn * y0),
                              (Q["fin_w1"] / 2, sgn * y1), (-Q["fin_w1"] / 2, sgn * y1)],
                             closed=True, fc="#9cf", ec="k", lw=0.8, alpha=0.8))
    dim(ax, (0, 0), (Q["thr_r"], 0), f"{Q['thr_r']:.0f}", off=-rg - 25)
    ax.text(Q["thr_r"] * 0.55, Q["thr_r"] * 0.35, "120°", fontsize=8)
    ax.annotate("", xy=(R * 0.92, 0), xytext=(R * 0.92 * math.cos(2.094), R * 0.92 * math.sin(2.094)),
                arrowprops=dict(arrowstyle="->", lw=0.5, connectionstyle="arc3,rad=0.35"))
    ax.text(R * 1.02, R * 0.05, "+X front", fontsize=8)
    ax.set_title("TOP  (blue arrows: positive thrust of each ring prop; all four reverse)", fontsize=9)


def ga():
    fig, axs = plt.subplots(1, 3, figsize=(16.5, 11.7))
    for a, fn in zip(axs, (side_view, front_view, top_view)):
        fn(a); a.set_aspect("equal"); a.grid(alpha=0.15); a.tick_params(labelsize=6)
        a.set_xlabel("mm", fontsize=7)
    fig.suptitle(f"FLOATY Mk4 - GENERAL ARRANGEMENT   head radius R = {R:.0f} mm   "
                 f"envelope {V4.volume_l():.0f} L   flying mass 144 g   dims in mm", fontsize=11)
    fig.text(0.01, 0.01, "Layout L5: three tangential 90 mm props on the waist ring at 120 deg + one "
             "vertical 100 mm prop under the gondola; all bidirectional. Centre of buoyancy 33 mm above "
             "the head centre, centre of mass 190 mm below it. See docs/reports/01_physics_and_control.md.",
             fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 0.96))
    fig.savefig(os.path.join(DRW, "mk4_GA.pdf")); fig.savefig(os.path.join(DRW, "mk4_GA.png"), dpi=110)


def parts():
    fig, axs = plt.subplots(2, 3, figsize=(16.5, 11.7))
    # --- gondola tray
    ax = axs[0, 0]
    L, W, H, t = Q["gond_l"], Q["gond_w"], Q["gond_h"], 3.0
    ax.add_patch(Rectangle((-L / 2, -W / 2), L, W, fc="none", ec="k", lw=1.2))
    ax.add_patch(Rectangle((-L / 2 + t, -W / 2 + t), L - 2 * t, W - 2 * t, fc="none", ec="k", lw=0.6, ls="--"))
    ax.add_patch(Rectangle((-0.34 * L - 31, -18), 62, 36, fc="#ddd", ec="k")); ax.text(-0.34 * L, 0, "battery\n62x36x12", ha="center", va="center", fontsize=7)
    ax.add_patch(Rectangle((0.22 * L - 10.5, -8.75), 21, 17.5, fc="#cfe", ec="k")); ax.text(0.22 * L, 0, "XIAO", ha="center", va="center", fontsize=7)
    ax.add_patch(Circle((0.30 * L, 0), 15, fc="#fed", ec="k")); ax.text(0.30 * L, -22, "speaker", ha="center", fontsize=7)
    ax.add_patch(Rectangle((0.2 * L - 10, 18), 19.4, 17.8, fc="#efe", ec="k")); ax.text(0.2 * L, 40, "amp", ha="center", fontsize=7)
    ax.add_patch(Rectangle((-0.1 * L, -W / 2 + 6, ), 26, 13, fc="#fdd", ec="k")); ax.text(-0.1 * L + 13, -W / 2 + 24, "ballast\npouch", ha="center", fontsize=6)
    dim(ax, (-L / 2, W / 2), (L / 2, W / 2), f"{L:.0f}", off=12)
    dim(ax, (L / 2, -W / 2), (L / 2, W / 2), f"{W:.0f}", off=12, horiz=False)
    ax.text(0, -W / 2 - 30, f"GONDOLA TRAY - 3 mm XPS, {t:.0f} mm walls, {H:.0f} mm deep, open top;\n"
            "25 um film shroud glued over; taped to the bottom cap at the 4 corners", ha="center", fontsize=7)
    ax.set_title("gondola tray (plan)", fontsize=9)
    # --- motor arm + guard
    ax = axs[0, 1]
    rg = Q["prop_d"] / 2 + Q["guard_gap"]
    ax.add_patch(Circle((0, 0), rg, fc="none", ec="k", lw=1.5))
    ax.add_patch(Circle((0, 0), Q["prop_d"] / 2, fc="none", ec="gray", lw=0.6, ls="--"))
    for k in range(3):
        a = (120 * k + 30) * D2R
        ax.plot([0, rg * math.cos(a)], [0, rg * math.sin(a)], "k-", lw=1)
    ax.add_patch(Circle((0, 0), Q["motor_d"] / 2, fc="#ccc", ec="k"))
    ax.add_patch(Rectangle((-11, -rg - 20), 22, 14, fc="#eee", ec="k"))
    ax.plot([0, 0], [-rg - 20, -rg - 20 - 108], "k-", lw=2)
    dim(ax, (-rg, rg + 8), (rg, rg + 8), f"guard {2*rg:.0f}", off=8)
    dim(ax, (rg + 12, -rg - 20), (rg + 12, -rg - 128), "arm 108", off=0, horiz=False)
    ax.text(0, -rg - 150, "MOTOR ARM: 1 mm carbon rod in a 2 mm tube root socket on the ring;\n"
            f"foam mount 22x18x12; 1102 motor; {Q['prop_d']:.0f} mm prop; guard = 1 mm carbon ring\n"
            "bent round a jig, 3 spokes, CA glue; ESC taped to the arm", ha="center", fontsize=7)
    ax.set_title("ring thruster (looking along the thrust axis)", fontsize=9)
    # --- waist ring
    ax = axs[0, 2]
    rr = Q["ring_r"]
    ax.add_patch(Circle((0, 0), rr, fc="none", ec="k", lw=2))
    for k in range(3):
        a = 120 * k * D2R
        ax.plot([rr * math.cos(a), (rr + 40) * math.cos(a)], [rr * math.sin(a), (rr + 40) * math.sin(a)], "k-", lw=2)
        ax.text((rr + 55) * math.cos(a), (rr + 55) * math.sin(a), "arm socket", fontsize=6, ha="center")
    ax.plot([rr * math.cos(0.9), rr * math.cos(1.05)], [rr * math.sin(0.9), rr * math.sin(1.05)], "r-", lw=4)
    ax.text(rr * 0.6 * math.cos(1.0), rr * 0.6 * math.sin(1.0), "40 mm scarf joint", color="r", fontsize=7)
    dim(ax, (-rr, 0), (rr, 0), f"{2*rr:.0f}", off=-rr * 0.5)
    ax.text(0, -rr - 50, "WAIST RING: 1.0 mm carbon rod, 1.16 m, scarfed and CA'd inside a 2 mm tube\n"
            "sleeve; 6 mm foam collar glued to the envelope waist with UHU Por every 60 mm;\n"
            "three 2 mm tube sockets at 120 deg for the arms; wiring taped along it", ha="center", fontsize=7)
    ax.set_title("waist ring (plan)", fontsize=9)
    # --- dock plate
    ax = axs[1, 0]
    ax.add_patch(Circle((0, 0), 42, fc="#f4f4f4", ec="k")); ax.add_patch(Circle((0, 0), 16, fc="#fc6", ec="k"))
    ax.add_patch(Circle((0, 0), 38, fc="none", ec="#c90", lw=4)); ax.add_patch(Circle((0, 0), 26, fc="none", ec="#c90", lw=4))
    dim(ax, (-42, 48), (42, 48), "84 foam disc", off=6); dim(ax, (-16, -50), (16, -50), "32 pad (+5 V)", off=-6)
    ax.text(0, -75, "DOCK PLATE: 3 mm XPS disc; copper tape pad and ring (GND 52-76);\n"
            "0.1 mm steel shim under the pad for the dock magnet; 2 x 32 AWG down\n"
            "a seam fin to the gondola; glued to the top polar cap", ha="center", fontsize=7)
    ax.set_title("dock plate (plan, top of the head)", fontsize=9)
    # --- prop planform + pitch table
    ax = axs[1, 1]
    xs = np.linspace(0.2, 1.0, 40)
    Rp = Q["prop_d"] / 2
    from analysis.props import chord_at, pitch_angle   # noqa
    c = np.array([chord_at(x, Rp) for x in xs])
    ax.fill_between(xs * Rp, -c * 0.3, c * 0.7, color="#9cf", ec="k", lw=0.8)
    ax.add_patch(Circle((0, 0), 4.5, fc="#ccc", ec="k"))
    for x in (0.3, 0.5, 0.75, 0.95):
        b = math.degrees(pitch_angle(x * Rp, 0.42 * Q["prop_d"]))
        ax.text(x * Rp, c.max() * 0.9, f"r={x*Rp:.0f}\nc={chord_at(x, Rp):.1f}\nβ={b:.0f}°", fontsize=6, ha="center")
    ax.set_xlim(-8, Rp + 8); ax.set_ylim(-c.max(), c.max() * 1.6)
    ax.text(Rp / 2, -c.max() * 0.85, f"RING PROP: {Q['prop_d']:.0f} mm, 3 blades, cambered plate 4 %, 0.8 mm thick,\n"
            "pitch 0.42 D (38 mm); printed from outputs/props/prop_90_3b_baseline.stl", ha="center", fontsize=7)
    ax.set_title("propeller blade planform and pitch", fontsize=9)
    # --- fin
    ax = axs[1, 2]
    span = (Q["fin_r1"] - Q["fin_r0"]) + R * (Q["fin_el0"] - Q["fin_el1"]) * D2R
    xs = np.linspace(0, span, 30)
    w = (Q["fin_w0"] + (Q["fin_w1"] - Q["fin_w0"]) * xs / span) * (1 - 0.55 * (xs / span - 0.35) ** 2 / 0.42)
    ax.fill_between(xs, -w / 2, w / 2, color="#9cf", ec="k", lw=0.8)
    ax.plot([0, span], [0, 0], "k-", lw=1.5); ax.text(span / 2, 6, "1 mm carbon spar", fontsize=7)
    ax.plot([0, 0], [-w[0] / 2, w[0] / 2], "k-", lw=3); ax.text(4, w[0] / 2 + 8, "hinge rod + servo horn", fontsize=7)
    dim(ax, (0, -w.max() / 2 - 10), (span, -w.max() / 2 - 10), f"{span:.0f}", off=-8)
    ax.text(span / 2, -w.max() / 2 - 45, "FIN (2 off, mirrored): 25 um PET both sides over a 1 mm spar and a 0.5 mm\n"
            "carbon tip bow, 1.9 g each; hinges on a 1.5 mm rod taped to the head at az 90 deg,\n"
            "el 46 deg; 1.7 g servo under a film blister, +/-40 deg", ha="center", fontsize=7)
    ax.set_title("side fin (flat pattern)", fontsize=9)
    for a in axs.ravel():
        a.set_aspect("equal"); a.tick_params(labelsize=6); a.grid(alpha=0.12)
    fig.suptitle("FLOATY Mk4 - PARTS   dims in mm", fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(os.path.join(DRW, "mk4_parts.pdf")); fig.savefig(os.path.join(DRW, "mk4_parts.png"), dpi=110)


if __name__ == "__main__":
    os.makedirs(DRW, exist_ok=True)
    ga(); parts(); print("drawings written")
