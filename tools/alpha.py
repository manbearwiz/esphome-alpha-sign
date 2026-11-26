"""Alpha sign protocol: the EZKEY II / Alpha 1.0 subset an Alpha 220C supports.

Packet builders return the bytes between <STX> and <EOT> (a "command");
`packet()` wraps a command for transmission. `Sign` sends commands and
parses replies. Reference: docs/Alpha.Sign.Communication.Protocol.PN.97088061.pdf
"""

import os
import time
from datetime import datetime

NUL, SOH, STX, ETX, EOT, ESC = b"\x00", b"\x01", b"\x02", b"\x03", b"\x04", b"\x1b"

# --- codes usable inside message text ---------------------------------------
MODES = {
    "rotate": "a", "hold": "b", "flash": "c",
    "roll-up": "e", "roll-down": "f", "roll-left": "g", "roll-right": "h",
    "wipe-up": "i", "wipe-down": "j", "wipe-left": "k", "wipe-right": "l",
    "scroll": "m", "auto": "o", "roll-in": "p", "roll-out": "q",
    "wipe-in": "r", "wipe-out": "s", "compressed-rotate": "t",
}
# Special modes: ESC <pos> "n" <code>. On the 220C, slide and spray fall back to cycle-colors.
SPECIALS = {
    "twinkle": "0", "sparkle": "1", "snow": "2", "interlock": "3", "switch": "4",
    "slide": "5", "spray": "6", "starburst": "7", "welcome": "8", "slot-machine": "9",
    "cycle-colors": "C", "thank-you": "S", "no-smoking": "U", "dont-drink-drive": "V",
    "running-animal": "W", "fireworks": "X", "turbo-car": "Y", "cherry-bomb": "Z",
}
COLORS = {
    "red": "1", "green": "2", "amber": "3", "dim-red": "4", "dim-green": "5",
    "brown": "6", "orange": "7", "yellow": "8", "rainbow1": "9", "rainbow2": "A",
    "mix": "B", "auto": "C",
}
FONTS = {
    "five-high": "1", "five-stroke": "2", "seven-high": "3", "seven-stroke": "4",
    "seven-fancy": "5", "seven-shadow": "7",
}


def color(name):
    return b"\x1c" + COLORS[name].encode()


def font(name):
    return b"\x1a" + FONTS[name].encode()


def call_string(label):
    return b"\x10" + label.encode()


CALL_TIME = b"\x13"
# Character spacing. Proportional (default) text re-centers whenever its width changes;
# for STRING values use FIXED_WIDTH and pad values to a constant length.
PROPORTIONAL, FIXED_WIDTH = b"\x1e0", b"\x1e1"
WIDE_ON, WIDE_OFF = b"\x12", b"\x11"


def _b(x):
    return x if isinstance(x, bytes) else x.encode("ascii", errors="replace")


# --- command builders ---------------------------------------------------------
def write_text(*parts, label="A", mode="rotate", special=None, position=" "):
    """Write TEXT file. `parts` are str/bytes (text and inline codes) joined in order."""
    mode_bytes = b"n" + SPECIALS[special].encode() if special else MODES[mode].encode()
    return b"A" + _b(label) + ESC + _b(position) + mode_bytes + b"".join(_b(p) for p in parts)


def write_string(label, text):
    return b"G" + _b(label) + _b(text)


def read_string(label):
    return b"H" + _b(label)


def read_text(label="A"):
    return b"B" + _b(label)


def text_file_entry(label, size, start="FF", stop="00", locked=False):
    """Memory config entry for a TEXT file. start FF = always, FE = never."""
    return f"{label}A{'L' if locked else 'U'}{size:04X}{start}{stop}".encode()


def string_file_entry(label, size):
    return f"{label}BL{size:04X}0000".encode()


def dots_file_entry(label, rows, cols, colors=3):
    """Memory config entry for a SMALL DOTS PICTURE file (colors: 1, 3 or 8)."""
    status = {1: "1000", 3: "2000", 8: "4000"}[colors]
    return f"{label}DU{rows:02X}{cols:02X}{status}".encode()


# DOTS pixel values
PIXEL = {"off": "0", "red": "1", "green": "2", "amber": "3", "dim-red": "4",
         "dim-green": "5", "brown": "6", "orange": "7", "yellow": "8"}


def write_dots(label, rows):
    """Write SMALL DOTS PICTURE file. `rows` is a list of equal-length strings of PIXEL values."""
    return (b"I" + _b(label) + f"{len(rows):02X}{len(rows[0]):02X}".encode()
            + b"".join(_b(r) + b"\r" for r in rows))


def call_dots(label):
    return b"\x14" + _b(label)


def set_memory_config(*entries):
    """WARNING: replaces the sign's whole file table (erases every stored message).
    With no entries, just clears memory."""
    return b"E$" + b"".join(entries)


def set_time(dt=None):
    return b"E " + (dt or datetime.now()).strftime("%H%M").encode()


def set_date(dt=None):
    return b"E;" + (dt or datetime.now()).strftime("%m%d%y").encode()


def set_day_of_week(dt=None):
    dt = dt or datetime.now()
    return b"E&" + str(dt.isoweekday() % 7 + 1).encode()  # 1 = Sunday


def set_time_format(military=False):
    return b"E'" + (b"M" if military else b"S")


def speaker(enabled=True):
    return b"E!" + (b"00" if enabled else b"FF")


def tone(kind="beeps", freq=0x80, duration=5, repeat=1):
    """kind: 'long' (~2 s tone), 'beeps' (3 short beeps), or 'custom'."""
    if kind == "long":
        return b"E(0"
    if kind == "beeps":
        return b"E(1"
    return f"E(2{freq:02X}{duration:X}{repeat:X}".encode()


def soft_reset():
    return b"E,"


def read_special(label):
    """' ' time, '!' speaker, '"' general info, '#' memory pool, '$' memory config,
    '&' day of week, "'" time format, '.' run sequence, ';' date."""
    return b"F" + _b(label)


def packet(command, type_code=b"Z", address=b"00"):
    return NUL * 5 + SOH + type_code + address + STX + command + EOT


# --- replies --------------------------------------------------------------------
def parse_reply(raw):
    """Parse sign replies: <NUL>... <SOH> "000" <STX> data <ETX> cccc <EOT>.
    Returns a list of (data_bytes, checksum_ok)."""
    out = []
    for frame in raw.split(SOH)[1:]:
        if STX not in frame or ETX not in frame:
            continue
        data = frame[frame.index(STX) + 1:frame.index(ETX)]
        cksum = frame[frame.index(ETX) + 1:frame.index(ETX) + 5]
        expected = (sum(STX + data + ETX) & 0xFFFF)
        try:
            ok = int(cksum, 16) == expected
        except ValueError:
            ok = False
        out.append((data, ok))
    return out


# --- transport --------------------------------------------------------------------
FRAMINGS = {"8N1": (8, "N", 1), "7E2": (7, "E", 2)}


def add_port_args(parser):
    """Common CLI options. The port defaults to the ALPHA_PORT environment variable."""
    parser.add_argument("-p", "--port", default=os.environ.get("ALPHA_PORT"),
                        help="COM3, /dev/ttyUSB0, or pl2303 (default: $ALPHA_PORT)")
    parser.add_argument("--baud", type=int, default=9600, choices=[1200, 2400, 4800, 9600])
    parser.add_argument("--framing", choices=FRAMINGS, default="8N1")


def open_from_args(parser, args):
    if not args.port:
        parser.error("no port: pass --port or set ALPHA_PORT (e.g. COM3, /dev/ttyUSB0, pl2303)")
    return open_port(args.port, args.baud, args.framing)


def open_port(port, baud=9600, framing="8N1"):
    bytesize, parity, stopbits = FRAMINGS[framing]
    if port == "pl2303":  # raw-USB driver for PL2303 chips no OS driver will run
        from pl2303 import PL2303
        return PL2303(baud, bytesize, parity, stopbits)
    import serial
    return serial.Serial(port, baud, bytesize=bytesize, parity=parity, stopbits=stopbits,
                         timeout=0.2, write_timeout=2, rtscts=False, dsrdtr=False, xonxoff=False)


class Sign:
    def __init__(self, port, type_code=b"Z", address=b"00", gap=0.3):
        self.port, self.type_code, self.address, self.gap = port, type_code, address, gap

    def send(self, *commands):
        for cmd in commands:
            self.port.write(packet(cmd, self.type_code, self.address))
            self.port.flush()
            time.sleep(self.gap)  # give the sign time to process

    def query(self, command, wait=2.0):
        """Send a read command; return a list of (data, checksum_ok) replies."""
        self.port.read(4096)  # drop anything stale
        self.port.write(packet(command, self.type_code, self.address))
        self.port.flush()
        raw, deadline = b"", time.monotonic() + wait
        while time.monotonic() < deadline:
            raw += self.port.read(64)
            if EOT in raw.split(SOH, 1)[-1] and SOH in raw:
                break
        return parse_reply(raw), raw
