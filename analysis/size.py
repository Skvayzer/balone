"""Solve the head radius R so the robot floats on poor helium.

Criterion: at 0.90 g/L, with no ballast, net buoyancy >= target + headroom
(so a 0.95 fill is trimmed with ballast, a 0.90 fill flies with none).
Everything that scales with R (envelope, visor, fins, ring, arms) is re-derived by
re-importing the model at each trial radius."""
from __future__ import annotations

import importlib
import math
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PARAMS = os.path.join(ROOT, "cad", "mk4", "params.py")
TARGET_NET, HEADROOM, HE_POOR = 3.0, 10.0, 0.90


def set_R(R):
    s = open(PARAMS).read()
    s = re.sub(r"^R = [0-9.]+", f"R = {R:.1f}", s, flags=re.M)
    open(PARAMS, "w").write(s)


def evaluate():
    code = ("import cad.mk4.model as V; b=V.build_v4(); m=sum(x.mass for x in b if not x.name.startswith('ballast'));"
            "print(V.volume_l(), m, V.area_m2())")
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True).stdout
    v, m, a = map(float, out.split()[-3:])
    return v, m, a


def main():
    lo, hi = 360.0, 440.0
    print(f"solving R for net >= {TARGET_NET+HEADROOM:.0f} g at {HE_POOR} g/L, no ballast")
    for it in range(7):
        R = 0.5 * (lo + hi)
        set_R(R)
        v, m, a = evaluate()
        net = HE_POOR * v - m
        print(f"  R={R:6.1f}  V={v:6.1f} L  film {a:.2f} m2  flying {m:6.1f} g  net@0.90 {net:+6.1f} g")
        if net < TARGET_NET + HEADROOM:
            lo = R
        else:
            hi = R
    R = math.ceil(hi)
    set_R(R)
    v, m, a = evaluate()
    print(f"\nchosen R = {R} mm: head {2*R:.0f} wide, {v:.0f} L, flying {m:.1f} g, "
          f"net {HE_POOR*v-m:+.1f} g at 0.90 and {0.95*v-m:+.1f} g at 0.95 g/L")


if __name__ == "__main__":
    main()
