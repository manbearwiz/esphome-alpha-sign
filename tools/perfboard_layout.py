"""Draw the perfboard layout for one sign controller (XIAO ESP32-C6 + Adafruit RS232 Pal +
SparkFun RJ11 breakout + 1000 uF capacitor), on a 0.1" grid.

    pip install matplotlib
    python tools/perfboard_layout.py          # writes docs/perfboard-layout.png and .svg

Coordinates are (column, row) in 0.1" holes, seen from the component side, row 0 at the top.
Footprints come from the makers' design files:
  XIAO ESP32-C6: Seeed-Studio/OSHW-XIAO-Series (2 x 7 pins, rows 0.6" apart, board 21 x 17.8 mm)
  RS232 Pal:     adafruit/Adafruit-RS232-Pal-PCB (2 x 6 pins, rows 0.5" apart, board 0.7" x 0.8")
  RJ11 breakout: sparkfun/RJ11_Breakout (1 x 6 pins; board overhangs 0.05" past pin 6, 0.3" past pin 1)
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

COLS, ROWS = 28, 15  # board area drawn

# --- parts: outlines (x0, y0, x1, y1) and pins {(col, row): label} -----------------------
XIAO_PINS = {(1, 2 + i): f"D{i}" for i in range(7)}
XIAO_PINS.update({(7, 2): "5V", (7, 3): "GND", (7, 4): "3V3", (7, 5): "D10", (7, 6): "D9",
                  (7, 7): "D8", (7, 8): "D7"})
PAL_PINS = {(10, 2 + i): n for i, n in enumerate(["Vin", "GND", "R2", "T2", "R1", "T1"])}
PAL_PINS.update({(15, 2 + i): n for i, n in enumerate(["V+", "V-", "R2", "T2", "R1", "T1"])})
RJ_PINS = {(18, 4 + i): str(6 - i) for i in range(6)}  # pin 6 at the top, pin 1 at the bottom
CAP_PINS = {(13, 12): "+", (15, 12): "-"}

PARTS = [
    # name, outline, color, label position
    ("XIAO ESP32-C6\n(USB up)", (0.5, 0.9, 7.5, 9.1), "#2b2b2b", (4, 5.5)),
    ("RS232 Pal\nLV        HV", (9.0, 0.5, 16.0, 8.5), "#1d1d1d", (12.5, 4.6)),
    ("RJ11 breakout\n(jack faces right)", (17.5, 3.55, 25.6, 12.0), "#b5221b", (21.8, 10.6)),
]

# --- wires: (net, color, path, kind) -------------------------------------------------------
# kind: "bridge" = bare tinned wire / solder trail on the solder side
#       "wire"   = insulated wire (needed where runs are long or cross)
WIRES = [
    ("GND", "#222222", [(7, 3), (10, 3)], "bridge"),
    ("sign TX → Pal R1", "#0f9d8a", [(15, 6), (18, 6)], "bridge"),
    ("Pal T1 → sign RX", "#8e44ad", [(15, 7), (18, 7)], "bridge"),
    ("3V3", "#e67e22", [(7, 4), (8, 4), (8, 2), (10, 2)], "wire"),
    ("TX: D6 → Pal T1", "#1f6fd1", [(1, 8), (1, 9), (9, 9), (9, 7), (10, 7)], "wire"),
    ("RX: Pal R1 → D7", "#2e9d3a", [(7, 8), (8, 8), (8, 6), (10, 6)], "wire"),
    ("5V from sign", "#d62728", [(18, 4), (18, 1), (0, 1), (0, 12), (13, 12)], "wire"),
    ("5V", "#d62728", [(7, 1), (7, 2)], "bridge"),
    ("GND to sign", "#222222", [(10, 3), (12, 3), (12, 10), (18, 10), (18, 9)], "wire"),
    ("GND", "#222222", [(15, 12), (15, 10)], "bridge"),
]


def draw(ax, mirrored):
    fx = (lambda x: COLS - 2 - x) if mirrored else (lambda x: x)  # holes are columns 0..COLS-2
    ax.set_xlim(-1, COLS)
    ax.set_ylim(ROWS, -1.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_patch(Rectangle((-0.6, -0.6), COLS - 0.8, ROWS - 0.8, color="#c98d4b", zorder=0))
    for c in range(COLS - 1):
        for r in range(ROWS - 1):
            ax.add_patch(Circle((fx(c), r), 0.33, color="#d9a066", ec="#8a5a2b", lw=0.4, zorder=1))
            ax.add_patch(Circle((fx(c), r), 0.12, color="#3b2412", zorder=1))

    # parts: solid on the component side, dashed ghosts on the solder side
    for name, (x0, y0, x1, y1), color, (lx, ly) in PARTS:
        xa, xb = sorted((fx(x0), fx(x1)))
        ax.add_patch(FancyBboxPatch((xa, y0), xb - xa, y1 - y0, boxstyle="round,pad=0,rounding_size=0.3",
                                    fc=color if not mirrored else "none", ec=color,
                                    alpha=0.85 if not mirrored else 0.9,
                                    ls="-" if not mirrored else "--", lw=1.2, zorder=2))
        if not mirrored:
            ax.text(fx(lx), ly, name, ha="center", va="center", color="white", fontsize=7, zorder=6)
    # USB tab and jack
    ax.add_patch(Rectangle((min(fx(2.6), fx(5.4)), 0.2), 2.8, 0.7, fc="#9a9a9a" if not mirrored else "none",
                           ec="#777", ls="-" if not mirrored else "--", zorder=2))
    ax.add_patch(Rectangle((min(fx(20), fx(26.6)), 4.2), 6.6, 5.6, fc="#111" if not mirrored else "none",
                           ec="#111", ls="-" if not mirrored else "--", alpha=0.9, zorder=2))
    if not mirrored:
        ax.text(fx(23.3), 7.0, "RJ12\njack", ha="center", va="center", color="#ddd", fontsize=6.5, zorder=6)
    # capacitor (top view circle, stripe on the minus side)
    ax.add_patch(Circle((fx(14), 12), 1.97, fc="#1b3f8b" if not mirrored else "none", ec="#1b3f8b",
                        ls="-" if not mirrored else "--", zorder=2))
    if not mirrored:
        ax.add_patch(Rectangle((fx(14.9), 10.3), 0.6, 3.4, fc="#cfd8ea", zorder=3))
        ax.text(fx(14), 13.6, "1000 µF", ha="center", fontsize=6, color="white", zorder=6)

    # wires (on the solder side; faint on the component side)
    for net, color, path, kind in WIRES:
        xs = [fx(x) for x, _ in path]
        ys = [y for _, y in path]
        alpha = 0.95 if mirrored else 0.25
        lw = 4.2 if kind == "bridge" else 2.6
        if kind == "wire" and mirrored:
            ax.plot(xs, ys, color="white", lw=lw + 2.2, alpha=alpha, solid_capstyle="round", zorder=3)
        ax.plot(xs, ys, color=color, lw=lw, alpha=alpha, solid_capstyle="round",
                solid_joinstyle="round", zorder=4)

    # pins
    def pins(d, color, side):
        for (c, r), label in d.items():
            ax.add_patch(Circle((fx(c), r), 0.3, fc="#e8c37a", ec=color, lw=1.4, zorder=5))
            dx = {"L": -0.45, "R": 0.45}[side(c) if callable(side) else side]
            if mirrored:
                dx = -dx
            ax.text(fx(c) + dx, r, label, ha="right" if dx < 0 else "left", va="center", fontsize=5.6,
                    color="white" if not mirrored else "#111", zorder=6,
                    bbox=None if not mirrored else dict(fc="#f4e3c3", ec="none", pad=0.4, alpha=0.85))

    pins(XIAO_PINS, "#555", lambda c: "R" if c == 1 else "L")
    pins(PAL_PINS, "#555", lambda c: "R" if c == 10 else "L")
    pins(RJ_PINS, "#b5221b", "R")
    pins(CAP_PINS, "#1b3f8b", "L")

    title = ("Component side (parts on top)" if not mirrored
             else "Solder side (board flipped left-to-right): wiring")
    ax.text(-0.5, -1.2, title, fontsize=9, weight="bold", ha="left")
    for c in range(0, COLS - 1, 5):  # column ruler
        ax.text(fx(c), ROWS - 0.3, str(c), ha="center", fontsize=5, color="#5a3a1a")
    for r in range(0, ROWS - 1, 2):
        ax.text(fx(-0.9), r, str(r), ha="center", va="center",
                fontsize=5, color="#5a3a1a")


def legend(ax):
    ax.axis("off")
    rows = [
        ("#d62728", "5V from sign RJ12 pin 6 → XIAO 5V and capacitor +", "wire"),
        ("#222222", "GND: sign pin 1, Pal GND, XIAO GND, capacitor − (stripe)", "wire"),
        ("#e67e22", "3V3: XIAO 3V3 → Pal Vin (crosses GND: must be insulated)", "wire"),
        ("#1f6fd1", "TX: XIAO D6 (GPIO16) → Pal LV T1", "wire"),
        ("#2e9d3a", "RX: Pal LV R1 → XIAO D7 (GPIO17)", "wire"),
        ("#8e44ad", "Pal HV T1 → RJ12 pin 3 (sign RXD)", "bridge"),
        ("#0f9d8a", "RJ12 pin 4 (sign TXD) → Pal HV R1", "bridge"),
    ]
    for i, (color, text, kind) in enumerate(rows):
        y = 1 - i * 0.13
        ax.plot([0.0, 0.05], [y, y], color=color, lw=4.2 if kind == "bridge" else 2.6,
                transform=ax.transAxes)
        ax.text(0.07, y, text, va="center", fontsize=7.5, transform=ax.transAxes)
    ax.text(0.0, 1 - 7 * 0.13,
            "Thick = bare tinned wire / solder trail between neighboring pads.  Thin with white edge = insulated wire.\n"
            "Unconnected on purpose: Pal V+, V−, both T2/R2; RJ12 pins 2 and 5; XIAO D0–D5, D8–D10.\n"
            "Never plug USB into the XIAO while the sign cable is connected (its 5V pin is tied to USB power).",
            va="top", fontsize=7, transform=ax.transAxes)


def main():
    fig = plt.figure(figsize=(11, 12.5))
    gs = fig.add_gridspec(3, 1, height_ratios=[1, 1, 0.42], hspace=0.08)
    draw(fig.add_subplot(gs[0]), mirrored=False)
    draw(fig.add_subplot(gs[1]), mirrored=True)
    legend(fig.add_subplot(gs[2]))
    out = Path(__file__).resolve().parent.parent / "docs"
    for ext in ("png", "svg"):
        fig.savefig(out / f"perfboard-layout.{ext}", dpi=150, bbox_inches="tight")
    print("wrote", out / "perfboard-layout.png", "and .svg")


if __name__ == "__main__":
    main()
