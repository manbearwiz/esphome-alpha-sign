"""Read status from an Alpha sign (read-only; changes nothing on the sign).

    alpha-read                 # uses $ALPHA_PORT
    alpha-read --port COM3 --raw
"""

import argparse

from .. import protocol as p
from . import add_port_args, open_sign

READS = [
    ('"', "general info"),
    (" ", "time of day"),
    (";", "date"),
    ("&", "day of week (1=Sun)"),
    ("'", "time format"),
    ("!", "speaker (00=on, FF=off)"),
    ("#", "memory pool"),
    ("$", "memory config"),
    (".", "run sequence"),
]


def main():
    parser = argparse.ArgumentParser(prog="alpha-read", description=__doc__)
    parser.add_argument("--raw", action="store_true", help="print raw reply bytes too")
    add_port_args(parser)
    args = parser.parse_args()

    with open_sign(parser, args) as sign:
        for label, name in READS:
            replies, raw = sign.query(p.read_special(label))
            if replies:
                for data, ok in replies:
                    print(f"{name:26} {data!r}{'' if ok else '  (BAD CHECKSUM)'}")
            else:
                print(f"{name:26} (no reply)")
            if args.raw:
                print(f"{'':26} raw={raw!r}")


if __name__ == "__main__":
    main()
