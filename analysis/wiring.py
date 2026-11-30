"""Phase 5c - wiring schematic and power budget for Mk4.  Writes
outputs/drawings/mk4_wiring.pdf/.png and docs/reports/05c_wiring.md."""
from __future__ import annotations

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = os.path.dirname(os.path.abspath(__file__))
DRW = os.path.join(os.path.dirname(HERE), "outputs", "drawings")
OUT = os.path.join(os.path.dirname(HERE), "docs", "reports")

NODES = {
    "bat":   (1.0, 5.0, "1S LiPo 2000 mAh, protected\n3.0-4.2 V, JST-PH, flight cutoff 3.6 V", "#ffe6b3"),
    "chg":   (1.0, 7.4, "TP4056, R_prog = 500 mA\n+ load-share P-MOSFET, 2 A polyfuse", "#ffe6b3"),
    "dock":  (1.0, 9.3, "DOCK: pogo pins, 5 V 1 A supply\n+5 V pad, GND ring; 26 AWG leads", "#e0e0e0"),
    "xiao":  (5.0, 6.2, "XIAO ESP32-S3 Sense\nWi-Fi, camera, PDM mic (GPIO41/42)\n3V3 LDO on board", "#cfe8ff"),
    "led":   (9.2, 9.2, "Pixel face 16 x 7\n112 x WS2812B-2020 (check rev.)\nVdd = battery", "#d8f5d0"),
    "esc":   (9.2, 6.6, "4 x 1S ESC (AGFRC XR-4A class)\nBLHeli_S 3D reversing", "#d8f5d0"),
    "mot":   (12.6, 6.6, "4 x 1102 motor\n3 ring + 1 vertical", "#f0f0f0"),
    "pwm":   (9.2, 4.4, "PCA9632 4-ch I2C PWM\n(servos; frees 2 GPIO)", "#f5d0e8"),
    "srv":   (12.6, 4.4, "2 x 1.7 g fin servo", "#d8f5d0"),
    "imu":   (9.2, 2.6, "ICM-42688 IMU\n(I2C)", "#f5d0e8"),
    "tof":   (12.6, 2.6, "VL53L1X ToF, down\n(I2C)", "#f5d0e8"),
    "amp":   (5.0, 2.4, "MAX98357A I2S amp\n+ 30 mm speaker", "#f5e4c8"),
}
WIRES = [
    ("dock", "chg", "5 V / GND via pogo, 26 AWG", "k"),
    ("chg", "bat", "BAT+ / BAT- (protected cell)", "k"),
    ("bat", "xiao", "VBAT -> BAT pads (XIAO charger unused)", "#c00"),
    ("bat", "esc", "VBAT, 4 x 32 AWG pairs", "#c00"),
    ("bat", "led", "VBAT, 26 AWG, both ends of the matrix", "#c00"),
    ("bat", "srv", "VBAT", "#c00"),
    ("xiao", "led", "D0 / GPIO1: data via 470 R (RMT)", "#06c"),
    ("xiao", "esc", "D1 D2 D3 D7 = GPIO2 3 4 44: DShot (RMT)", "#06c"),
    ("xiao", "imu", "D4 SDA / D5 SCL = GPIO5 / 6", "#090"),
    ("imu", "tof", "I2C bus", "#090"),
    ("imu", "pwm", "I2C bus", "#090"),
    ("pwm", "srv", "PWM 50 Hz", "#06c"),
    ("xiao", "amp", "D6 BCLK, D8 LRC, D9 DIN = GPIO43 7 8", "#808"),
    ("esc", "mot", "3-phase", "k"),
]
PIN_TABLE = [
    ("D0", "GPIO1", "LED matrix data (RMT)"),
    ("D1", "GPIO2", "ESC ring 0 (DShot, RMT)"),
    ("D2", "GPIO3", "ESC ring 1"),
    ("D3", "GPIO4", "ESC ring 2"),
    ("D4", "GPIO5", "I2C SDA: IMU, ToF, PCA9632"),
    ("D5", "GPIO6", "I2C SCL"),
    ("D6", "GPIO43", "I2S BCLK -> amp"),
    ("D7", "GPIO44", "ESC vertical"),
    ("D8", "GPIO7", "I2S LRCLK -> amp"),
    ("D9", "GPIO8", "I2S DIN -> amp"),
    ("D10", "GPIO9", "battery voltage, ADC1_CH8, 2:1 divider"),
    ("-", "GPIO41/42", "PDM microphone (Sense expansion, fixed)"),
    ("-", "camera pins", "OV2640 DVP (Sense expansion, fixed)"),
    ("-", "SD", "disabled: shares GPIO7-9 with the I2S lines"),
]


def draw():
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.set_xlim(-0.5, 15.2); ax.set_ylim(0.8, 10.8); ax.axis("off")
    for k, (x, y, label, col) in NODES.items():
        ax.add_patch(FancyBboxPatch((x - 1.4, y - 0.6), 2.8, 1.2, boxstyle="round,pad=0.05",
                                    fc=col, ec="k", lw=1))
        ax.text(x, y, label, ha="center", va="center", fontsize=8.5)
    for a, b, lab, col in WIRES:
        xa, ya = NODES[a][:2]; xb, yb = NODES[b][:2]
        ax.annotate("", xy=(xb, yb), xytext=(xa, ya),
                    arrowprops=dict(arrowstyle="-", color=col, lw=1.3, shrinkA=36, shrinkB=36))
        ax.text((xa + xb) / 2, (ya + yb) / 2 + 0.12, lab, fontsize=7, color=col, ha="center",
                bbox=dict(fc="white", ec="none", pad=0.5, alpha=0.85))
    ax.text(0.2, 10.5, "Balone Mk4 - wiring", fontsize=14, weight="bold")
    ax.text(0.2, 1.2, "red = battery rail (3.0-4.2 V)   blue = control   green = I2C   purple = I2S\n"
            "No regulators on the airframe except the XIAO's own 3V3 LDO: everything runs from "
            "the cell. Dock 5 V reaches only the TP4056; the robot enters a low-power dock state "
            "(motors off, face dim, < 40 mA) so charge termination works.", fontsize=8.5)
    ax.text(14.9, 10.5, "pin table", fontsize=9, weight="bold", ha="right")
    for i, (d, g, use) in enumerate(PIN_TABLE):
        ax.text(14.9, 10.2 - i * 0.26, f"{d:>4s}  {g:<12s} {use}", fontsize=6.5, ha="right", family="monospace")
    fig.savefig(os.path.join(DRW, "mk4_wiring.pdf")); fig.savefig(os.path.join(DRW, "mk4_wiring.png"), dpi=120)


def budget_md():
    rows = [
        ("XIAO ESP32-S3 + Wi-Fi streaming camera", 0.25, 0.10),
        ("PDM mic, I2S amp idle", 0.02, 0.02),
        ("Speaker, talking (peaks 0.5 W)", 0.15, 0.03),
        ("Pixel face, ~20 % lit at 15 % brightness", 0.20, 0.12),
        ("4 x ESC + motor, cruise (3 gf each; ~0.3 W shaft + losses)", 0.25, 0.12),
        ("4 x ESC + motor, peak (6 gf each)", 0.80, 0.00),
        ("2 fin servos, moving", 0.20, 0.01),
        ("IMU + ToF", 0.02, 0.02),
    ]
    md = ["# Wiring and power\n", "_Phase 5c. `analysis/wiring.py` -> `outputs/drawings/mk4_wiring.pdf`._\n",
          "## Power budget (1S, nominal 3.7 V)\n",
          "| load | peak A | typical A |", "|---|---|---|"]
    for n, pk, ty in rows:
        md.append(f"| {n} | {pk:.2f} | {ty:.2f} |")
    pk = sum(r[1] for r in rows); ty = sum(r[2] for r in rows)
    md.append(f"| **total** | **{pk:.2f} A** | **{ty:.2f} A = {ty*3.7:.1f} W** |")
    md.append("")
    md.append(f"A 2000 mAh pouch rated 1-2 C delivers {pk:.1f} A peak without sag; typical draw "
              f"{ty*3.7:.1f} W gives {2.0*0.85/ty:.1f} h. The earlier runtime table assumed 2.2-2.8 W "
              "and still holds.\n")
    md.append("## Decisions in the schematic\n")
    md.append("* **Everything on the battery rail.** WS2812B-2020 runs from 3.5 V, 1S ESCs and "
              "1.7 g servos are 1S parts, the XIAO regulates its own 3.3 V. No boost converter in "
              "the air. Consequence: **flight cutoff 3.6 V**, so the LEDs never see less than 3.5 V "
              "after wire drop; that forfeits ~10 % of the cell's capacity. Verify the exact "
              "WS2812B-2020 revision's minimum Vdd on receipt.")
    md.append("* **Pin table above - no shared GPIOs.** The earlier draft put the LED data and the "
              "I2S DIN on the same GPIO1 (D0 = A0 on the XIAO). The two fin servos move to a "
              "PCA9632 4-channel I2C PWM chip (0.8 g with wires), which frees two GPIOs; the SD "
              "interface is disabled because it shares GPIO7-9 with I2S; D10 is kept as the battery "
              "ADC. Camera and PDM mic use the Sense board's own fixed pins.")
    md.append("* **Charging at 500 mA from a 1 A dock supply**, not 1 A from 500 mA: TP4056 "
              "R_prog = 2.4 k. Dissipation (5 - 3.7) V x 0.5 A = 0.65 W on a module mounted on the "
              "tray floor with air around it. A 2000 mAh cell charges in about 4.5 h - overnight on "
              "the dock. The TP4056 terminates on current, so the robot enters a **dock state** "
              "(motors off, face dim, radio idle: under 40 mA) while charging; a P-MOSFET "
              "load-share circuit (3 parts, ~0.3 g) keeps the system fed from the dock during that "
              "state. Dock leads are 26 AWG (0.2 ohm round trip at 1.6 m).")
    md.append("* **Protected cell + fuse.** The pouch is ordered with its protection PCB (over-"
              "discharge at 3.0 V, over-current); a 2 A polyfuse sits on the battery lead. The "
              "XIAO's own 100 mA charger is left unconnected to the dock path.")
    md.append("* **ESCs in BLHeli_S 3D (reversing) mode**, DShot from the ESP32-S3 RMT peripheral "
              "(4 channels). Centre throttle = stop. Reverse thrust and reversal time are measured "
              "on the bench, not assumed.")
    md.append("* **LED matrix fed from both ends** with 26 AWG so the far pixels do not brown out; "
              "data through a 470 R resistor; decoupling per the chosen revision's datasheet.")
    md.append("* **Wire gauge**: 32 AWG for signals and motors (0.1 A), 26 AWG for the battery to "
              "the LED rail, the ESC group and the dock. Total loom about 4.5 g (in the mass table).\n")
    open(os.path.join(OUT, "05c_wiring.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    os.makedirs(DRW, exist_ok=True)
    draw(); budget_md(); print("wiring written")
