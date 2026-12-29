"""Drive Alpha LED signs (Alpha 220C and friends) over RS-232 or RS-485.

    from alpha_sign import Sign

    with Sign.open("COM3") as sign:              # or "/dev/ttyUSB0", "/dev/serial0"
        sign.show("HELLO|WORLD", mode="hold", color="green")
        sign.set_clock()

For anything beyond show/set_clock/beep, build commands with alpha_sign.protocol and
pass them to Sign.send().
"""

from . import protocol
from .sign import FRAMINGS, Sign, open_port

__all__ = ["Sign", "open_port", "protocol", "FRAMINGS"]
