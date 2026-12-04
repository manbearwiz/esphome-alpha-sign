"""The Alpha sign's mode, color and font codes: the one copy everything uses.

- The Python library: alpha_sign.protocol imports it.
- The ESPHome component: esphome/components/alpha_sign/__init__.py loads this file by path
  and turns the tables into C++ at compile time.

Plain Python with no imports, so it loads anywhere (keep it that way). Names are what Home Assistant
and the command line use; codes are the bytes the sign expects.
"""

# Display modes: ESC <position> <code>.
MODES = {
    "rotate": "a", "hold": "b", "flash": "c",
    "roll-up": "e", "roll-down": "f", "roll-left": "g", "roll-right": "h",
    "wipe-up": "i", "wipe-down": "j", "wipe-left": "k", "wipe-right": "l",
    "scroll": "m", "auto": "o", "roll-in": "p", "roll-out": "q",
    "wipe-in": "r", "wipe-out": "s", "compressed-rotate": "t",
}

# Special modes: ESC <position> "n" <code>. On the 220C, slide and spray fall back to cycle-colors.
SPECIALS = {
    "twinkle": "0", "sparkle": "1", "snow": "2", "interlock": "3", "switch": "4",
    "slide": "5", "spray": "6", "starburst": "7", "welcome": "8", "slot-machine": "9",
    "cycle-colors": "C", "thank-you": "S", "no-smoking": "U", "dont-drink-drive": "V",
    "running-animal": "W", "fireworks": "X", "turbo-car": "Y", "cherry-bomb": "Z",
}

# Text colors: 1CH <code>.
COLORS = {
    "auto": "C", "red": "1", "green": "2", "amber": "3", "dim-red": "4", "dim-green": "5",
    "brown": "6", "orange": "7", "yellow": "8", "rainbow1": "9", "rainbow2": "A", "mix": "B",
}

# Fonts: 1AH <code>. (Only the PC tools use these so far.)
FONTS = {
    "five-high": "1", "five-stroke": "2", "seven-high": "3", "seven-stroke": "4",
    "seven-fancy": "5", "seven-shadow": "7",
}


def all_modes():
    """Plain and special modes in one table, with specials as "n" + code."""
    return {**MODES, **{name: "n" + code for name, code in SPECIALS.items()}}
