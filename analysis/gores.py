"""Phase 5a - flat gore patterns for heat-sealing the Mk4 two-lobe envelope.

A surface of revolution is approximated by N identical gores.  Each gore is the
meridian unrolled: along its length the arc length s of the meridian, across it
the local half-width pi*r(s)/N.  Written as DXF (1:1, mm) for a cutter or a
projector, and a PDF with a 100 mm scale bar.  Also writes the seam-length and
area bookkeeping so the film order is right.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
import ezdxf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cad.mk4.model as V4                                   # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DRW = os.path.join(os.path.dirname(HERE), "outputs", "drawings")
N_GORES = 12
SEAM = 8.0          # mm seam allowance each side
CAP_D = 90.0        # flat polar caps instead of pointed gore tips


def gore_outline(n=N_GORES, seam=SEAM):
    pts = V4.profile(n=120)                            # (r, z) head pole -> bottom pole
    r = np.array([p[0] for p in pts]); z = np.array([p[1] for p in pts])
    ds = np.hypot(np.diff(r), np.diff(z))
    s = np.concatenate([[0.0], np.cumsum(ds)])
    half = math.pi * r / n
    # trim the pointed ends: start/stop where the gore is CAP_D*pi/n wide
    keep = half > (math.pi * CAP_D / 2 / n)
    i0, i1 = np.argmax(keep), len(keep) - np.argmax(keep[::-1]) - 1
    # Interpolate the seal-radius crossings; selecting the nearest sample left
    # different, oversized openings, especially on the sparsely sampled torso.
    cap_r = CAP_D / 2
    def crossing(i, j):
        f = (cap_r - r[i]) / (r[j] - r[i])
        return s[i] + f * (s[j] - s[i]), z[i] + f * (z[j] - z[i])
    s0, z0 = crossing(i0 - 1, i0)
    s1, z1 = crossing(i1, i1 + 1)
    s = np.r_[s0, s[i0:i1 + 1], s1]
    z = np.r_[z0, z[i0:i1 + 1], z1]
    r = np.r_[cap_r, r[i0:i1 + 1], cap_r]
    half = math.pi * r / n
    s = s - s[0]
    return s, half, half + seam, r, z


def write_dxf(s, half, half_seam, path):
    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    for h, layer in ((half, "SEAL_LINE"), (half_seam, "CUT_LINE")):
        doc.layers.add(layer)
        ss = s
        if layer == "CUT_LINE":
            # End allowances are needed as well as the long fin seams.
            ss = np.r_[s[0] - SEAM, s, s[-1] + SEAM]
            h = np.r_[h[0], h, h[-1]]
        right = list(zip(h, ss))
        left = list(zip(-h[::-1], ss[::-1]))
        msp.add_lwpolyline(right + left + [right[0]], dxfattribs={"layer": layer})
    doc.layers.add("TEXT")
    msp.add_text(f"BALONE MK4 GORE x{N_GORES}  12um MPET  seam {SEAM:.0f} mm  length {s[-1]:.0f} mm",
                 dxfattribs={"layer": "TEXT", "height": 12}).set_placement((-half_seam.max(), -30))
    cap_center = (3 * half_seam.max(), CAP_D)
    msp.add_circle(cap_center, CAP_D / 2, dxfattribs={"layer": "SEAL_LINE"})
    msp.add_circle(cap_center, CAP_D / 2 + SEAM, dxfattribs={"layer": "CUT_LINE"})
    msp.add_text("POLAR CAP x2", dxfattribs={"layer": "TEXT", "height": 10}).set_placement(
        (cap_center[0] - CAP_D/2, cap_center[1] + CAP_D/2 + 20))
    doc.saveas(path)


def write_pdf(s, half, half_seam, r, z, path):
    fig, ax = plt.subplots(1, 2, figsize=(8.3, 11.7), gridspec_kw={"width_ratios": [1.4, 1]})
    ax[0].plot(half_seam, s, "k-", lw=1); ax[0].plot(-half_seam, s, "k-", lw=1)
    ax[0].plot(half, s, "k--", lw=0.6); ax[0].plot(-half, s, "k--", lw=0.6)
    ax[0].plot([-100, 0], [-60, -60], "k-", lw=3); ax[0].text(-50, -85, "100 mm", ha="center")
    ax[0].set_aspect("equal"); ax[0].set_title(f"gore pattern, {N_GORES} off\nsolid = cut, dashed = seal line")
    ax[0].set_xlabel("mm"); ax[0].set_ylabel("meridian arc length, mm")
    ax[1].plot(r, z, "C0-"); ax[1].plot(-r, z, "C0-"); ax[1].set_aspect("equal")
    ax[1].set_title("envelope profile"); ax[1].set_xlabel("mm"); ax[1].grid(alpha=.3)
    for k in range(0, len(s), 15):
        ax[1].plot([r[k]], [z[k]], "k.", ms=3); ax[1].text(r[k] + 8, z[k], f"s={s[k]:.0f}", fontsize=6)
    fig.suptitle("Balone Mk4 - envelope gore (1 : scale bar)", y=0.98)
    fig.tight_layout(); fig.savefig(path)
    plt.close(fig)


def main():
    os.makedirs(DRW, exist_ok=True)
    s, half, half_seam, r, z = gore_outline()
    write_dxf(s, half, half_seam, os.path.join(DRW, "mk4_gore.dxf"))
    write_pdf(s, half, half_seam, r, z, os.path.join(DRW, "mk4_gore.pdf"))
    gore_area = (2 * np.trapezoid(half_seam, s)
                 + 2 * SEAM * (half_seam[0] + half_seam[-1])) / 1e6
    seam_len = (np.hypot(np.diff(s), np.diff(half)).sum() * N_GORES
                + 2 * math.pi * CAP_D) / 1000
    cap_area = 2 * math.pi * (CAP_D/2 + SEAM)**2 / 1e6
    md = [
        "# Envelope gore pattern\n",
        f"_Phase 5a. `analysis/gores.py` -> `outputs/drawings/mk4_gore.dxf` (1:1, layers CUT_LINE / "
        f"SEAL_LINE) and `mk4_gore.pdf`._\n",
        f"* {N_GORES} gores, each {s[-1]:.0f} mm long and {2*half.max():.0f} mm at the widest, "
        f"{SEAM:.0f} mm seam allowance each side.",
        f"* Polar caps: two {CAP_D+2*SEAM:.0f} mm cut discs with {CAP_D:.0f} mm seal diameter "
        f"(the gore seal ends are cut off at "
        f"{math.pi*CAP_D/N_GORES:.0f} mm width; a pointed tip never seals cleanly). The top cap "
        f"carries the dock plate, the bottom cap the gondola patch and the fill valve.",
        f"* Film: {N_GORES} x {gore_area:.3f} m2 = {N_GORES*gore_area:.2f} m2 of gore plus caps "
        f"and 20 % area waste -> **{(N_GORES*gore_area+cap_area)*1.2:.1f} m2** minimum. "
        "This is not a rectangular-roll cutting plan; allow additional nesting waste.",
        f"* Seams: {seam_len:.1f} m of impulse seal in total. On a 300 mm sealer that is about "
        f"{seam_len/0.28:.0f} overlapping strokes; mark the seal line with the dashed layer.",
        "* Sealing: use the actual coating supplier's seal-face, temperature, dwell and "
        "pressure window, then test offcuts. Bare metallized PET is not a heat-sealable stack. "
        "The PDF is a scaled preview; use the DXF for cut lines including end allowances/caps.",
        "* Seam geometry: fin seams (both allowances together, folded to one side and taped "
        "with 10 mm polyester tape) - the fins are the visible seam lines on the renders.",
        "* Valve: one self-sealing foil-balloon valve strip (as in 18-inch party balloons) "
        "heat-sealed into the bottom cap before the cap goes on.",
        "",
    ]
    open(os.path.join(os.path.dirname(HERE), "docs", "reports", "05a_gores.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
