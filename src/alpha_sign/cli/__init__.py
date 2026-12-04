"""Command-line tools: alpha-send, alpha-read, alpha-pixels, alpha-demo.

Every tool takes --port (default: the ALPHA_PORT environment variable), --baud and --framing.
"""

import os

from ..sign import FRAMINGS, Sign


def add_port_args(parser):
    parser.add_argument("-p", "--port", default=os.environ.get("ALPHA_PORT"),
                        help="COM3, /dev/ttyUSB0, or pl2303 (default: $ALPHA_PORT)")
    parser.add_argument("--baud", type=int, default=9600, choices=[1200, 2400, 4800, 9600])
    parser.add_argument("--framing", choices=FRAMINGS, default="8N1")


def open_sign(parser, args, **kw):
    if not args.port:
        parser.error("no port: pass --port or set ALPHA_PORT (e.g. COM3, /dev/ttyUSB0, pl2303)")
    return Sign.open(args.port, args.baud, args.framing, **kw)
