"""Phase 2a - propeller sizing by blade-element momentum theory, static (hover) case.

Low-Reynolds thin-plate aerodynamics, Prandtl tip loss, a design sweep over
diameter / blade count / rpm to meet a thrust target at minimum tip speed, and
an A-weighted tonal estimate.  Noise is *ranked* here, not predicted - the
bench test in docs/reports/02c_bench_test.md is what decides.

Writes docs/reports/02a_propeller_design.md and docs/reports/bemt_sweep.png.
"""
from __future__ import annotations

import math
import os

import numpy as np
from scipy.optimize import brentq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RHO = 1.204
NU = 1.5e-5
G = 9.81
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "reports")
gf = lambda n: n * 1000 / G


# --------------------------------------------------------------------------
# low-Re airfoil: a 4 % cambered thin plate (what a printed micro prop is)
# --------------------------------------------------------------------------
def polar(alpha, Re):
    """Uncalibrated [E] low-Re cambered-plate surrogate, not a fit to named data."""
    a0 = math.radians(-3.5)                        # zero-lift angle, 4 % camber
    cla = 2 * math.pi * (0.78 + 0.22 * min(1.0, Re / 6e4))
    cl = cla * (alpha - a0)
    clmax = 0.95 + 0.25 * min(1.0, Re / 6e4)
    cl = max(-0.6, min(clmax, cl))
    cd0 = 0.022 + 1.4 / math.sqrt(max(Re, 2000))   # laminar-ish skin friction + form
    cd = cd0 + 0.045 * cl * cl + (0.3 * (abs(alpha) - 0.26) if abs(alpha) > 0.26 else 0.0)
    return cl, cd


# --------------------------------------------------------------------------
# BEMT, static thrust
# --------------------------------------------------------------------------
def prop_perf(D, B, rpm, pitch_ratio=0.42, root_c=0.28, tip_c=0.13, n=24):
    """Thrust [N], torque [N m], power [W], tip speed, Re@0.75R, FM for a prop with
    chord tapering root_c*R -> tip_c*R and geometric pitch pitch_ratio*D."""
    R = D / 2
    omega = rpm * 2 * math.pi / 60
    # Midpoint annuli: n endpoint samples with n full widths overcounted the span.
    edges = np.linspace(0.18 * R, 0.995 * R, n + 1)
    rs = (edges[:-1] + edges[1:]) / 2
    dr = edges[1] - edges[0]
    T = Q = 0.0
    reynolds = []
    for r in rs:
        x = r / R
        c = R * (root_c + (tip_c - root_c) * (x - 0.18) / 0.815)
        beta = math.atan(pitch_ratio * D / (2 * math.pi * r))       # geometric pitch angle
        # Bracketed positive static momentum balance; no silent nonconvergence.
        def residual(vi):
            phi = math.atan2(vi, omega * r)
            alpha = beta - phi
            W = math.hypot(vi, omega * r)
            Re = W * c / NU
            cl, cd = polar(alpha, Re)
            f = B / 2 * (R - r) / max(r * math.sin(max(phi, 1e-3)), 1e-6)
            F = 2 / math.pi * math.acos(min(1.0, math.exp(-f)))      # Prandtl tip loss
            # blade element thrust = momentum thrust
            dT_be = 0.5 * RHO * W * W * B * c * (cl * math.cos(phi) - cd * math.sin(phi))
            dT_mom = 4 * math.pi * r * RHO * vi * vi * F
            return dT_be - dT_mom
        vi = brentq(residual, 0.0, omega * R, xtol=1e-10)
        phi = math.atan2(vi, omega * r)
        alpha = beta - phi
        W = math.hypot(vi, omega * r)
        Re = W * c / NU
        cl, cd = polar(alpha, Re)
        dT = 0.5 * RHO * W * W * B * c * (cl * math.cos(phi) - cd * math.sin(phi)) * dr
        dQ = 0.5 * RHO * W * W * B * c * (cl * math.sin(phi) + cd * math.cos(phi)) * r * dr
        T += dT
        Q += dQ
        reynolds.append(Re)
    P = Q * omega
    A = math.pi * R * R
    P_ideal = T ** 1.5 / math.sqrt(2 * RHO * A) if T > 0 else 0.0
    FM = P_ideal / P if P > 0 else 0.0
    re75 = float(np.interp(0.75 * R, rs, reynolds))
    return T, Q, P, omega * R, re75, FM


def rpm_for_thrust(D, B, T_target, **kw):
    lo, hi = 300.0, 30000.0
    if not prop_perf(D, B, lo, **kw)[0] <= T_target <= prop_perf(D, B, hi, **kw)[0]:
        raise ValueError("Target thrust is outside the 300..30000 rpm bracket")
    for _ in range(50):
        mid = math.sqrt(lo * hi)
        if prop_perf(D, B, mid, **kw)[0] < T_target:
            lo = mid
        else:
            hi = mid
    return hi


def a_weight(f):
    """A-weighting in dB at frequency f (IEC 61672)."""
    f2 = f * f
    ra = (12194 ** 2 * f2 * f2) / ((f2 + 20.6 ** 2) * math.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2))
                                   * (f2 + 12194 ** 2))
    return 20 * math.log10(ra) + 2.0


def noise_rank(T, B, D, vtip, rpm):
    """Uncalibrated broadband and tonal proxies with separate arbitrary references.
    Broadband trailing-edge noise ~ V^5 * blade area; tonal at the blade-passing frequency,
    A-weighted."""
    blade_area = B * 0.12 * (D / 2) ** 2
    broadband = 50 * math.log10(vtip / 10.0) + 10 * math.log10(blade_area / 1e-3)
    bpf = B * rpm / 60.0
    tonal = 20 * math.log10(T / 0.03) + 40 * math.log10(vtip / 10.0) + a_weight(bpf)
    return broadband, tonal, bpf


def sweep(T_target_gf=3.0):
    T_t = T_target_gf * G / 1000
    rows = []
    for D in (0.060, 0.070, 0.080, 0.090, 0.100, 0.120):
        for B in (2, 3, 4, 5, 6):
            rpm = rpm_for_thrust(D, B, T_t)
            T, Q, P, vtip, re75, FM = prop_perf(D, B, rpm)
            bb, tn, bpf = noise_rank(T, B, D, vtip, rpm)
            rows.append(dict(D=D, B=B, rpm=rpm, T=T, P=P, vtip=vtip, re=re75, FM=FM,
                             bb=bb, tn=tn, bpf=bpf))
    return rows


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Propeller sizing (BEMT, static thrust)\n",
          "_Phase 2a. Generated by `analysis/bemt.py`. Thin cambered-plate aerodynamics at low "
          "Reynolds number, Prandtl tip loss. Polars are uncalibrated [E]. Noise columns are "
          "separate scaling proxies, not a validated ranking or predicted dBA. Power is "
          "shaft power, excluding motor/ESC losses. The bench test decides._\n"]
    for tgt in (3.0, 6.0):
        rows = sweep(tgt)
        md.append(f"## {tgt:.0f} gf per propeller\n")
        md.append("| D mm | blades | rpm | tip m/s | power mW | Re 0.75R | FM | BPF Hz | "
                  "A-wt at BPF | broadband rel dB | tonal rel dB |")
        md.append("|---|---|---|---|---|---|---|---|---|---|---|")
        for r in rows:
            md.append(f"| {r['D']*1000:.0f} | {r['B']} | {r['rpm']:.0f} | {r['vtip']:.1f} | "
                      f"{r['P']*1000:.0f} | {r['re']/1000:.0f}k | {r['FM']:.2f} | {r['bpf']:.0f} | "
                      f"{a_weight(r['bpf']):+.0f} dB | {r['bb']:+.1f} | {r['tn']:+.1f} |")
        md.append("")
    md.append("## What the sweep says\n")
    md.append("* Larger diameter reduces disk loading and modelled tip speed. A V^5 "
              "sound-power law gives 50*log10(V2/V1), but its applicability and blade-area "
              "factor are unverified here. Do not treat differences as measured noise savings.")
    md.append("* Read Re and FM from the table: these blades operate around Re 5-10 k, "
              "below many published propeller polar datasets. The 0.8 mm printed plate, "
              "roughness, blunt edges, stall and reverse operation need measurements.")
    md.append("* BPF = blades*rpm/60. A-weighting at that single frequency says nothing "
              "about higher harmonics, broadband sound or motor commutation. Measure the "
              "complete spectrum and equal-thrust electrical power.")
    md.append("* Electrical power is shaft power divided by motor/ESC efficiency plus "
              "idle losses. Those losses can dominate at very low duty; endurance is unproven.\n")
    md.append("## Design point\n")
    T3, T6 = 3.0 * G / 1000, 6.0 * G / 1000
    r_ring = rpm_for_thrust(0.090, 3, T3)
    p_ring = prop_perf(0.090, 3, r_ring)
    r_ring6 = rpm_for_thrust(0.090, 3, T6)
    r_vert = rpm_for_thrust(0.100, 3, T6)
    p_vert = prop_perf(0.100, 3, r_vert)
    md.append(f"Three ring props: **90 mm, 3 blades, cambered-plate sections (4 % camber), chord "
              f"28 % R at the root tapering to 13 % R, geometric pitch 0.42 D** - 3 gf at about "
              f"{r_ring:.0f} rpm ({p_ring[3]:.1f} m/s tip, {p_ring[2]*1000:.0f} mW, "
              f"Re {p_ring[4]/1000:.0f} k), 6 gf peak at about {r_ring6:.0f} rpm. "
              f"Vertical prop: **100 mm, 3 blades**, same sections - 6 gf at about {r_vert:.0f} rpm "
              f"({p_vert[3]:.1f} m/s tip). Candidate shapes to print and test against that "
              f"baseline are in `outputs/props/` (see 02b).\n")
    md.append("The model uses straight lifting elements and omits swirl, hub loss and "
              "installed inflow. CAD rounded tips and structural roots also differ. It "
              "cannot certify toroidal geometry or the assumed 65 % reverse thrust.\n")

    # plot
    rows = sweep(3.0)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    for B in (2, 3, 4, 5, 6):
        rr = [r for r in rows if r["B"] == B]
        ax[0].plot([r["D"] * 1000 for r in rr], [r["vtip"] for r in rr], "o-", label=f"{B} blades")
        ax[1].plot([r["D"] * 1000 for r in rr], [r["bb"] for r in rr], "o-", label=f"{B} blades")
    ax[0].set_xlabel("diameter, mm"); ax[0].set_ylabel("tip speed at 3 gf, m/s"); ax[0].grid(alpha=.3)
    ax[0].axhline(72, color="r", ls="--", lw=1); ax[0].text(62, 66, "Mk1: 46 mm coreless", color="r")
    ax[1].set_xlabel("diameter, mm"); ax[1].set_ylabel("broadband noise proxy, rel dB"); ax[1].grid(alpha=.3)
    ax[0].legend(); fig.suptitle("Static thrust 3 gf: bigger and slower wins")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "bemt_sweep.png"), dpi=130)
    open(os.path.join(OUT, "02a_propeller_design.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md[:4]))
    for r in rows:
        if r["B"] == 3:
            print(f"D={r['D']*1000:.0f} B=3 rpm={r['rpm']:.0f} vtip={r['vtip']:.1f} P={r['P']*1000:.0f}mW FM={r['FM']:.2f} Re={r['re']/1000:.0f}k")


if __name__ == "__main__":
    main()
