"""Show a message on an Alpha sign.

Examples (set ALPHA_PORT once, or pass --port):
    alpha-send "HELLO"
    alpha-send "HOT DOGS" --mode flash --color red
    alpha-send "GOOD|MORNING"              # "|" starts a new page
    alpha-send "{red}HOT {green}DOGS"      # {tags}: colors, {flash}, {wide}, {speed1}-{speed5}, {time}, {mode:snow}
    alpha-send "BOOM" --mode fireworks
    alpha-send "DOORBELL" --priority       # on top of the normal message...
    alpha-send --clear-priority            # ...until cleared
    alpha-send "HELLO" --port COM3 --framing 7E2 --baud 2400
    alpha-send --list-ports
"""

import argparse
import sys

from .. import protocol as p
from . import add_port_args, open_sign


def main():
    parser = argparse.ArgumentParser(prog="alpha-send", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("text", nargs="?", default="HELLO")
    parser.add_argument("--mode", choices=p.ALL_MODES, default="hold", metavar="MODE",
                        help="display mode, including special effects (default: hold): "
                             + ", ".join(p.ALL_MODES))
    parser.add_argument("--color", choices=p.COLORS, metavar="COLOR", help=", ".join(p.COLORS))
    parser.add_argument("--priority", action="store_true",
                        help="show it on top of the normal message, which isn't touched")
    parser.add_argument("--clear-priority", action="store_true",
                        help="remove the priority message and go back to the normal one")
    parser.add_argument("--list-ports", action="store_true", help="list serial ports and exit")
    add_port_args(parser)
    args = parser.parse_args()

    if args.list_ports:
        from serial.tools import list_ports
        for port in list_ports.comports():
            print(f"{port.device}\t{port.description}\t{port.hwid}")
        return 0

    with open_sign(parser, args) as sign:
        if args.clear_priority:
            sign.clear_priority()
        elif args.priority:
            sign.show_priority(args.text, mode=args.mode, color=args.color)
        else:
            sign.show(args.text, mode=args.mode, color=args.color)
    print(f"sent to {args.port}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
