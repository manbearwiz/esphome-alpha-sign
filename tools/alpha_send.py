"""Send a text message to an Alpha sign over serial (Alpha protocol 1.0 / EZ95).

Examples (set ALPHA_PORT once, or pass --port):
    python tools/alpha_send.py "HELLO"
    python tools/alpha_send.py "HOT DOGS" --mode flash --color red
    python tools/alpha_send.py "BOOM" --special fireworks
    python tools/alpha_send.py "HELLO" --port COM3 --framing 7E2 --baud 2400
    python tools/alpha_send.py --list-ports
"""

import argparse
import sys

import alpha


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("text", nargs="?", default="HELLO")
    p.add_argument("--mode", choices=alpha.MODES, default="rotate")
    p.add_argument("--special", choices=alpha.SPECIALS, help="special mode (overrides --mode)")
    p.add_argument("--color", choices=alpha.COLORS)
    p.add_argument("--list-ports", action="store_true", help="list serial ports and exit")
    alpha.add_port_args(p)
    args = p.parse_args()

    if args.list_ports:
        from serial.tools import list_ports
        for port in list_ports.comports():
            print(f"{port.device}\t{port.description}\t{port.hwid}")
        return 0

    parts = ([alpha.color(args.color)] if args.color else []) + [args.text]
    command = alpha.write_text(*parts, mode=args.mode, special=args.special)
    with alpha.open_from_args(p, args) as port:
        print(f"{args.port} {args.baud} {args.framing} -> {alpha.packet(command)!r}")
        alpha.Sign(port).send(command)
    print("sent")
    return 0


if __name__ == "__main__":
    sys.exit(main())
