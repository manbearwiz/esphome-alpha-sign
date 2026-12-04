"""Talking to a sign over a serial port."""

import time

from . import protocol as p

# Alpha signs ship at 9600 8N1; some older ones are set to 7E2.
FRAMINGS = {"8N1": (8, "N", 1), "7E2": (7, "E", 2)}


def open_port(port, baud=9600, framing="8N1"):
    """Open a serial port for a sign: "COM3", "/dev/ttyUSB0", "/dev/serial0", or "pl2303"
    for the raw-USB PL2303 driver (needs the [pl2303] extra)."""
    bytesize, parity, stopbits = FRAMINGS[framing]
    if port == "pl2303":
        from .pl2303 import PL2303
        return PL2303(baud, bytesize, parity, stopbits)
    import serial
    return serial.Serial(port, baud, bytesize=bytesize, parity=parity, stopbits=stopbits,
                         timeout=0.2, write_timeout=2, rtscts=False, dsrdtr=False, xonxoff=False)


class Sign:
    """A sign on a serial port (anything with write/flush/read, e.g. a pyserial Serial).

        with Sign.open("COM3") as sign:
            sign.show("HELLO|WORLD", mode="hold", color="green")
    """

    def __init__(self, port, type_code=b"Z", address=b"00", gap=0.3):
        self.port, self.type_code, self.address, self.gap = port, type_code, address, gap

    @classmethod
    def open(cls, port, baud=9600, framing="8N1", **kw):
        return cls(open_port(port, baud, framing), **kw)

    def close(self):
        self.port.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def send(self, *commands):
        """Send commands (from alpha_sign.protocol), pausing between them so the sign keeps up."""
        for cmd in commands:
            self.port.write(p.packet(cmd, self.type_code, self.address))
            self.port.flush()
            time.sleep(self.gap)

    def query(self, command, wait=2.0):
        """Send a read command. Returns (replies, raw): replies is a list of (data, checksum_ok)."""
        self.port.read(4096)  # drop anything stale
        self.port.write(p.packet(command, self.type_code, self.address))
        self.port.flush()
        raw, deadline = b"", time.monotonic() + wait
        while time.monotonic() < deadline:
            raw += self.port.read(64)
            if _reply_complete(raw):
                break
        return p.parse_reply(raw), raw

    # --- conveniences --------------------------------------------------------------
    def show(self, text, mode="hold", color=None, label="A"):
        """Show plain text. "|" or a newline starts a new page; mode and color are names
        from protocol.ALL_MODES and protocol.COLORS."""
        parts = ([p.color(color)] if color else []) + [p.printable(text)]
        self.send(p.write_text(*parts, mode=mode, label=label))

    def set_clock(self, dt=None):
        """Set the sign's time, date and day of week (default: this computer's clock).
        The sign has no clock battery: after a power cut it reads 01/01/98."""
        self.send(p.set_time(dt), p.set_date(dt), p.set_day_of_week(dt))

    def beep(self):
        """Three short beeps (loud). Turns the speaker on first."""
        self.send(p.speaker(True), p.tone("beeps"))


def _reply_complete(raw):
    """True once a whole reply frame (SOH ... EOT) has arrived."""
    return p.SOH in raw and p.EOT in raw.split(p.SOH, 1)[-1]
