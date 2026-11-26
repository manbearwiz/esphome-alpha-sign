"""Read status from an Alpha sign (read-only; changes nothing on the sign).

    python tools/alpha_read.py                 # uses $ALPHA_PORT
    python tools/alpha_read.py --port COM3 --raw
"""

import argparse

import alpha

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
    p = argparse.ArgumentParser()
    p.add_argument("--raw", action="store_true", help="print raw reply bytes too")
    alpha.add_port_args(p)
    args = p.parse_args()

    with alpha.open_from_args(p, args) as port:
        sign = alpha.Sign(port)
        for label, name in READS:
            replies, raw = sign.query(alpha.read_special(label))
            if replies:
                for data, ok in replies:
                    print(f"{name:26} {data!r}{'' if ok else '  (BAD CHECKSUM)'}")
            else:
                print(f"{name:26} (no reply)")
            if args.raw:
                print(f"{'':26} raw={raw!r}")


if __name__ == "__main__":
    main()
