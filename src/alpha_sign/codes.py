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


def markup():
    """Inline tags for message text, e.g. "{red}HOT {green}DOGS", "{flash}SALE{/flash}" or "{mode:snow}BRR".
    Tag name -> the control characters it stands for. Unknown {tags} are left as plain text."""
    tags = {name: "\x1c" + code for name, code in COLORS.items()}  # {red}, {amber}, {rainbow1}...
    tags.update({
        "flash": "\x071", "/flash": "\x070",  # flashing characters on / off
        "wide": "\x12", "/wide": "\x11",  # double-width characters on / off
        "time": "\x13",  # the sign's clock
        "nohold": "\x09",  # no pause after the mode effect
    })
    tags.update({f"speed{n}": chr(0x14 + n) for n in range(1, 6)})  # {speed1} slowest .. {speed5} fastest
    tags.update({f"value{n}": "\x10" + str(n) for n in range(1, 4)})  # STRING files "1".."3"
    # {mode:snow}, {mode:hold}...: a new mode field; what follows is a new section with that effect
    tags.update({f"mode:{name}": "\x1b " + code for name, code in all_modes().items()})
    return tags
