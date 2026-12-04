"""Alpha sign protocol: packet builders and reply parsing. Pure bytes, no I/O.

Builders return a *command*: the bytes between <STX> and <EOT>. `packet()` wraps a
command for sending; `alpha_sign.Sign` does that for you. Tested on an Alpha 220C
(Alpha protocol 1.0); other Alpha and BetaBrite signs speak the same protocol.
Reference: docs/vendor/Alpha.Sign.Communication.Protocol.PN.97088061.pdf
"""

from datetime import datetime

from .codes import COLORS, FONTS, MODES, SPECIALS, all_modes, markup

__all__ = [
    "MODES", "SPECIALS", "COLORS", "FONTS", "ALL_MODES", "MARKUP", "PIXEL",
    "NUL", "SOH", "STX", "ETX", "EOT", "ESC", "NEW_PAGE", "NEW_LINE", "CALL_TIME", "PAUSE",
    "PROPORTIONAL", "FIXED_WIDTH", "WIDE_ON", "WIDE_OFF", "FLASH_ON", "FLASH_OFF",
    "PRIORITY", "PRIORITY_SIZE",
    "printable", "color", "font", "speed", "call_string", "call_dots",
    "write_text", "write_priority", "clear_priority", "read_text", "write_string", "read_string",
    "write_dots",
    "text_file_entry", "string_file_entry", "dots_file_entry", "set_memory_config",
    "set_time", "set_date", "set_day_of_week", "set_time_format", "speaker", "tone",
    "soft_reset", "read_special", "packet", "parse_reply",
]

NUL, SOH, STX, ETX, EOT, ESC = b"\x00", b"\x01", b"\x02", b"\x03", b"\x04", b"\x1b"

ALL_MODES = all_modes()  # plain + special modes, specials as "n" + code
MARKUP = {tag: code.encode() for tag, code in markup().items()}  # {red}, {flash}, {speed3}...

# Not sent: tells Sign.send() to wait 100 ms at this point (DOTS pictures need it).
# 0xFF never appears in a real command, which is 7-bit ASCII.
PAUSE = b"\xff"

# The priority TEXT file: always exists and needs no memory setup. While it holds a message
# the sign shows only that; clearing it brings back whatever was running before.
PRIORITY = "0"
PRIORITY_SIZE = 125

# --- codes usable inside message text ---------------------------------------
NEW_PAGE = b"\x0c"  # start the next screenful (its own centered page)
NEW_LINE = b"\x0d"  # next line, on signs with more than one line
CALL_TIME = b"\x13"  # show the sign's clock
# Character spacing. Proportional (default) text re-centers whenever its width changes;
# for STRING values use FIXED_WIDTH and pad values to a constant length.
PROPORTIONAL, FIXED_WIDTH = b"\x1e0", b"\x1e1"
WIDE_ON, WIDE_OFF = b"\x12", b"\x11"
FLASH_ON, FLASH_OFF = b"\x071", b"\x070"  # flashing characters

# DOTS picture pixel values
PIXEL = {"off": "0", "red": "1", "green": "2", "amber": "3", "dim-red": "4",
         "dim-green": "5", "brown": "6", "orange": "7", "yellow": "8"}


def printable(text):
    """Turn message text into bytes for the sign. Same rules as the ESPHome component:
    - {tags} from MARKUP become control codes: "{red}HOT {green}DOGS", "{flash}SALE{/flash}";
      unknown {tags} stay as plain text
    - "|" and newlines start a new page; "\\r" is dropped
    - anything else outside printable ASCII becomes "?"."""
    out, i = bytearray(), 0
    while i < len(text):
        ch = text[i]
        if ch == "{":
            end = text.find("}", i + 1)
            if end != -1 and text[i + 1:end] in MARKUP:
                out += MARKUP[text[i + 1:end]]
                i = end + 1
                continue
        if ch in "|\n":
            out += NEW_PAGE
        elif ch != "\r":
            out += ch.encode() if " " <= ch <= "~" else b"?"
        i += 1
    return bytes(out)


def color(name):
    return b"\x1c" + COLORS[name].encode()


def font(name):
    return b"\x1a" + FONTS[name].encode()


def speed(n):
    """Effect speed for what follows: 1 (slowest) to 5 (fastest); 4 is the default."""
    if not 1 <= n <= 5:
        raise ValueError("speed is 1 to 5")
    return bytes([0x14 + n])


def call_string(label):
    return b"\x10" + _b(label)


def call_dots(label):
    return b"\x14" + _b(label)


def _b(x):
    return x if isinstance(x, bytes) else x.encode("ascii", errors="replace")


# --- command builders ---------------------------------------------------------
def write_text(*parts, label="A", mode="rotate", position=" "):
    """Write a TEXT file. `parts` are str/bytes (text and inline codes such as color()) joined
    in order; str parts are sent as-is, so use printable() for text from users.
    `mode` is any name in ALL_MODES, e.g. "hold", "scroll" or the special "fireworks"."""
    return b"A" + _b(label) + ESC + _b(position) + ALL_MODES[mode].encode() + b"".join(_b(p) for p in parts)


def write_priority(*parts, mode="hold", position=" "):
    """Show a message on top of everything else (see PRIORITY). Up to PRIORITY_SIZE bytes."""
    return write_text(*parts, label=PRIORITY, mode=mode, position=position)


def clear_priority():
    """Clear the priority TEXT file; the sign goes back to its other messages."""
    return b"A" + PRIORITY.encode()


def read_text(label="A"):
    return b"B" + _b(label)


def write_string(label, text):
    return b"G" + _b(label) + _b(text)


def read_string(label):
    return b"H" + _b(label)


def write_dots(label, rows):
    """Write a SMALL DOTS PICTURE file. `rows` is a list of equal-length strings of PIXEL values.
    The sign needs 100 ms after the size bytes, so the command carries a PAUSE there."""
    return (b"I" + _b(label) + f"{len(rows):02X}{len(rows[0]):02X}".encode() + PAUSE
            + b"".join(_b(r) + b"\r" for r in rows))


def text_file_entry(label, size, start="FF", stop="00", locked=False):
    """Memory config entry for a TEXT file. start FF = always, FE = never."""
    return f"{label}A{'L' if locked else 'U'}{size:04X}{start}{stop}".encode()


def string_file_entry(label, size):
    return f"{label}BL{size:04X}0000".encode()


def dots_file_entry(label, rows, cols, colors=3):
    """Memory config entry for a SMALL DOTS PICTURE file (colors: 1, 3 or 8)."""
    status = {1: "1000", 3: "2000", 8: "4000"}[colors]
    return f"{label}DU{rows:02X}{cols:02X}{status}".encode()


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
    """kind: 'long' (~2 s tone), 'beeps' (3 short beeps), or 'custom'. Needs the speaker on."""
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
    """Wrap a command for sending. The leading NULs let the sign detect the baud rate.
    Type "Z" + address "00" reaches every sign on the line."""
    return NUL * 5 + SOH + _b(type_code) + _b(address) + STX + command + EOT


# --- replies --------------------------------------------------------------------
def parse_reply(raw):
    """Parse sign replies: <NUL>... <SOH> "000" <STX> data <ETX> cccc <EOT>, where cccc is the
    hex sum of the bytes from <STX> through <ETX>. Returns a list of (data, checksum_ok)."""
    out = []
    for frame in raw.split(SOH)[1:]:
        if STX not in frame or ETX not in frame:
            continue
        data = frame[frame.index(STX) + 1:frame.index(ETX)]
        cksum = frame[frame.index(ETX) + 1:frame.index(ETX) + 5]
        expected = sum(STX + data + ETX) & 0xFFFF
        try:
            ok = int(cksum, 16) == expected
        except ValueError:
            ok = False
        out.append((data, ok))
    return out
