"""Mk5 mass / buoyancy / trim check with the parts catalogue.  Every gram comes from a
CAD body (Mk4 ledger items + the new printed parts).  `--size` bisects R so the dry
robot nets >= +13 g at 0.90 g/L helium."""
import math
import os
import re
import subprocess
import sys

from cadquery import Vector

if "--size" in sys.argv:
    def net(R):
        env = dict(os.environ, BALONE_R=str(R), MPLCONFIGDIR="/private/tmp/balone-mpl")
        out = subprocess.run([sys.executable, "-c",
                              "import cad.mk5.model as V; b=V.build_v5(); import cad.mk4.model as V4;"
                              "m=sum(x.mass for x in b if x.name!='ballast');"
                              "print('NET', V4.volume_l()*0.90 - m)"],
                             env=env, capture_output=True, text=True, cwd=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        return float(re.search(r"NET (\S+)", out.stdout).group(1))
    lo, hi = 400.0, 500.0
    for _ in range(7):
        mid = 0.5 * (lo + hi)
        n = net(mid)
        print(f"R={mid:.1f}  net={n:+.1f} g")
        lo, hi = (mid, hi) if n < 13.0 else (lo, mid)
    R = math.ceil(hi)
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "params.py")
    txt = open(p).read()                                   # read first: open(p, "w") truncates
    open(p, "w").write(re.sub(r"^R5 = [0-9.]+", f"R5 = {R:.1f}", txt, flags=re.M))
    print(f"chosen R5 = {R}")
    sys.exit()

import cad.mk5.params as balone_v5_params        # noqa: E402,F401
import cad.mk5.model as V          # noqa: E402
from cad.mk4.model import Q        # noqa: E402

bodies = V.build_v5("happy")
L = []
w = L.append
w("=" * 78 + "\nBALONE Mk5 (parts assembly) - model check\n" + "=" * 78)
tot = sum(b.mass for b in bodies)
ball = sum(b.mass for b in bodies if b.name == "ballast")
dry = tot - ball
vol = V.volume_l()
lo, hi = Q["helium_g_per_l"]
w(f"\nMASS AND BUOYANCY\n" + "-" * 78)
w(f"  Head radius              {V.A:7.1f} mm (Mk4 390.0)   envelope {vol:.0f} L, {V.area_m2():.2f} m2")
w(f"  Dry mass (no ballast)    {dry:7.1f} g   ({len(bodies)} CAD bodies, every gram from a body)")
w(f"  Ballast modelled         {ball:7.1f} g")
w(f"  Gross lift               {vol*lo:7.1f} - {vol*hi:.1f} g  (0.90 - 0.95 g/L helium)")
w(f"  Net, dry                 {vol*lo-dry:+7.1f} - {vol*hi-dry:+.1f} g")
w(f"  Net, with ballast        {vol*lo-tot:+7.1f} - {vol*hi-tot:+.1f} g")
new = [b for b in bodies if b.name.startswith(("duct_pod", "visor_frame", "fin_pod", "grille", "bay_",
                                               "bay_socket", "nozzle_glow"))]
w(f"  New printed parts        {sum(b.mass for b in new):7.1f} g in {len(new)} bodies (the reason R grew)")
mom = Vector(0, 0, 0)
for b in bodies:
    if b.mass:
        mom = mom + V.mass_center(b) * b.mass
com = mom * (1.0 / tot)
cb = V.envelope().Center()
lever = cb.z - com.z
tilt = math.degrees(math.atan2(-(com.x - cb.x), lever))
w("\nTRIM AND STABILITY\n" + "-" * 78)
w(f"  Centre of mass           x={com.x:+7.2f}  y={com.y:+7.2f}  z={com.z:+7.2f} mm")
w(f"  Centre of buoyancy       z={cb.z:+7.2f} mm")
w(f"  Righting lever (CB-CoM)  {lever:7.1f} mm")
w(f"  Hang attitude            {abs(tilt):7.2f} deg {'nose up' if tilt > 0 else 'nose down'}")
w(f"  {'PASS' if math.hypot(com.x, com.y) < 10 else 'CHECK'}: CoM within 10 mm of the buoyancy axis")
w(f"  {'PASS' if vol*lo-dry >= 13 else 'CHECK'}: dry net >= +13 g on 0.90 g/L helium")
w("\nPARTS CATALOGUE\n" + "-" * 78 + "\n" + V.parts_table(bodies))
t = "\n".join(L)
print(t)
open("outputs/checks/check_report_v5.txt", "w").write(t + "\n")
