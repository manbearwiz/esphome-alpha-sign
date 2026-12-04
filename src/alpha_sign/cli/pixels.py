"""Dead-pixel test: light every LED in one color at a time.

For each color it shows:
  1. the whole sign solid (look for dark dots), then
  2. the same color with a "ruler": every 10th column lit in a contrasting color,
     so you can say "row 3, 2 columns right of the 4th ruler line".
Amber = red + green LEDs together. A dot that looks green during amber has a dead
red LED; one that looks red has a dead green LED.

    alpha-pixels                          # port from $ALPHA_PORT
    alpha-pixels --colors red --wait 30

WARNING: rewrites the sign's memory configuration (erases stored messages).
"""

import argparse
import time

from .. import protocol as alpha
from . import add_port_args, open_sign

ROWS, COLS = 7, 120
RULER = {"red": "green", "green": "red", "amber": "green"}
LABELS = {"red": "R", "green": "G", "amber": "Y"}


def solid(c):
    return [alpha.PIXEL[c] * COLS for _ in range(ROWS)]


def ruler(c):
    row = "".join(alpha.PIXEL[RULER[c]] if x % 10 == 9 else alpha.PIXEL[c] for x in range(COLS))
    return [row] * ROWS


def write_verified(sign, command, read_cmd, expected, what, tries=3):
    for attempt in range(1, tries + 1):
        sign.send(command)
        time.sleep(1)
        replies, _ = sign.query(read_cmd, wait=4)
        got = replies[0][0] if replies else b""
        if got.rstrip(b"\r") == expected.rstrip(b"\r"):
            print(f"  {what}: verified", flush=True)
            return
        print(f"  {what}: attempt {attempt} did not stick (read back {got[:40]!r}...)", flush=True)
    raise SystemExit(f"{what} would not stick after {tries} tries")


def main():
    p = argparse.ArgumentParser(prog="alpha-pixels", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--colors", nargs="+", choices=list(RULER), default=list(RULER))
    p.add_argument("--wait", type=float, default=15, help="seconds per pattern")
    add_port_args(p)
    args = p.parse_args()

    with open_sign(p, args, gap=0.5) as sign:
        entries = [alpha.text_file_entry("A", 0x40)]
        for c in args.colors:
            entries += [alpha.dots_file_entry(LABELS[c], ROWS, COLS),
                        alpha.dots_file_entry(LABELS[c].lower(), ROWS, COLS)]
        print("setting memory config (erases stored messages)", flush=True)
        write_verified(sign, alpha.set_memory_config(*entries), alpha.read_special("$"),
                       b"E$" + b"".join(entries), "memory config")
        for c in args.colors:
            for label, rows in [(LABELS[c], solid(c)), (LABELS[c].lower(), ruler(c))]:
                command = alpha.write_dots(label, rows)
                expected = command.replace(alpha.PAUSE, b"")  # read-back echoes the bytes sent
                write_verified(sign, command, b"J" + label.encode(), expected, f"picture {label}")

        for c in args.colors:
            print(f"{c.upper()}: solid ({args.wait:g}s)", flush=True)
            sign.send(alpha.write_text(alpha.call_dots(LABELS[c]), mode="hold"))
            time.sleep(args.wait)
            print(f"{c.upper()}: with a {RULER[c]} line every 10th column ({args.wait:g}s)", flush=True)
            sign.send(alpha.write_text(alpha.call_dots(LABELS[c].lower()), mode="hold"))
            time.sleep(args.wait)

        sign.send(alpha.write_text(alpha.color("green"), "PIXEL TEST DONE", mode="hold"))
        print("done", flush=True)


if __name__ == "__main__":
    main()
