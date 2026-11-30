"""Assemble the single readable engineering report from the generated pieces."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(os.path.dirname(HERE), "docs", "reports")
def rd(n): return open(os.path.join(OUT, n)).read()
check = open(os.path.join(os.path.dirname(HERE), "outputs", "checks", "check_report_v4.txt")).read()
check5 = open(os.path.join(os.path.dirname(HERE), "outputs", "checks", "check_report_v5.txt")).read()
sections = [
 ("1. Components and weights", "The mass table, every line tagged with where the number comes from, "
  "and the buoyancy, trim and clearance checks computed from the Mk4 model.\n\n```\n" + check + "```\n"),
 ("2. Bill of materials with sources and prices", rd("04_bom.md").split("\n", 2)[2]),
 ("3. Flight physics and the control layout", rd("01_physics_and_control.md").split("\n", 2)[2]),
 ("4. Propeller sizing (BEMT)", rd("02a_propeller_design.md").split("\n", 2)[2]),
 ("5. Propeller candidates to print and test", rd("02b_props.md").split("\n", 2)[2]),
 ("6. Bench test that decides the propeller", rd("02c_bench_test.md").split("\n", 2)[2]),
 ("7. Closed-loop flight test in MuJoCo", rd("03_flight_log.md").split("\n", 2)[2]),
 ("8. Which simulator and why", rd("03b_simulators.md").split("\n", 2)[2]),
 ("9. Envelope gore pattern", rd("05a_gores.md").split("\n", 2)[2]),
 ("10. Wiring and power budget", rd("05c_wiring.md").split("\n", 2)[2]),
 ("11. Pixel-face harness", rd("05b_led_harness.md").split("\n", 2)[2]),
 ("12. Build sequence, firmware, test plan", rd("06_build_and_test_plan.md").split("\n", 2)[2]),
 ("13. Hot-air alternative (2026-10-11 proposal): feasibility and comparison", rd("08_hot_air_comparison.md").split("\n", 2)[2]),
 ("14. Mk5: parts assembly (Mk3-style dome + dish, hex bay), masses, buoyancy, trim",
  "Mk5 keeps the Mk4 physics, electronics and thruster layout and rebuilds the robot as an assembly of real parts: "
  "hemisphere head + shallow dish envelope (two film panels sealed at the equator), a symmetric hex bay with a central "
  "bore for the vertical prop (which now blows DOWN, so climbing is its efficient direction), three cup-shaped ducted pods "
  "on the bay faces, NACA airfoil props (`analysis/props_airfoil.py`), a one-piece face module. Sources: `cad/mk5/model.py`, "
  "`cad/mk5/check.py`, `cad/mk5/export.py`, `sim/make_mk5_xml.py`.\n\n```\n" + check5 + "```\n"),
 ("15. Mk5 flight test in MuJoCo", rd("03_flight_log_mk5.md").split("\n", 2)[2]),
]
md = ["# Balone Mk4 - engineering report\n",
      "_Assembled by `analysis/report.py` from the generated sections; re-run after any parameter change. "
      "Drawings: `outputs/drawings/` (GA, parts, gore DXF/PDF, wiring). Renders: `outputs/renders/v4_*`. "
      "Video: `docs/reports/03_flight_test.mp4`._\n", "## Contents\n"]
md += [f"{i+1}. {t}" for i, (t, _) in enumerate(sections)]
md.append("")
for t, body in sections:
    body = re.sub(r"^#", "##", body, flags=re.M)        # demote headings under the section
    md.append(f"\n---\n\n## {t}\n\n{body.strip()}\n")
open(os.path.join(OUT, "00_engineering_report.md"), "w").write("\n".join(md))
print("wrote docs/reports/00_engineering_report.md", sum(len(b) for _, b in sections) // 1000, "k chars")
