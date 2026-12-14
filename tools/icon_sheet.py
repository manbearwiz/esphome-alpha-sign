"""Draw every {icon:NAME} picture from src/alpha_sign/codes.py as LEDs, for the docs.

    python tools/icon_sheet.py          # writes docs/icons.svg

No dependencies. Re-run it after changing an icon in codes.py.
"""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CODES = ROOT / "src" / "alpha_sign" / "codes.py"
OUT = ROOT / "docs" / "icons.svg"

LED = 12  # pixel pitch
GAP = 4 * LED  # between icons
COLORS = {"R": "#ff2a1e", "G": "#3ce63c", "A": "#ffaa00", ".": "#2d2d2d"}


def main():
    spec = importlib.util.spec_from_file_location("codes", CODES)
    codes = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(codes)

    parts, x = [], GAP // 2
    for name, rows in codes.ICONS.items():
        for y, row in enumerate(rows):
            for c, pixel in enumerate(row):
                parts.append(f'<circle cx="{x + c * LED + LED / 2}" cy="{LED + y * LED + LED / 2}" '
                             f'r="{LED * 0.4:g}" fill="{COLORS[pixel]}"/>')
        parts.append(f'<text x="{x}" y="{LED * 10}">{name}</text>')
        x += len(rows[0]) * LED + GAP
    width, height = x - GAP // 2, LED * 11
    OUT.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">\n'
        f'<rect width="100%" height="100%" fill="#111"/>\n'
        f'<g font-family="sans-serif" font-size="{LED}" fill="#ccc">\n' + "\n".join(parts) + "\n</g>\n</svg>\n",
        encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
