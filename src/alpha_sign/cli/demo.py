"""Walk through the 220C's features with each step labelled on the sign.

Watch the sign and note which step codes (e.g. "S7", "C11") look wrong or blank.

    alpha-demo                  # everything (~8 min), port from $ALPHA_PORT
    alpha-demo strings fixed    # just some sections

WARNING: the "strings" and "fixed" sections rewrite the sign's memory configuration,
which erases every stored message. "beeps" and "tones" are loud and turn the speaker on.
"""

import argparse
import time

from .. import protocol as alpha
from ..protocol import (CALL_TIME, call_string, color, font, read_string, set_memory_config,
                        string_file_entry, text_file_entry, tone, write_string, write_text)
from . import add_port_args, open_sign


def step(sign, code, *parts, wait, **kw):
    label = " ".join(str(p) for p in parts if isinstance(p, str))
    print(f"[{code}] {label} ({kw.get('mode', 'hold')})", flush=True)
    sign.send(write_text(f"{code} ", *parts, **kw))
    time.sleep(wait)


def modes(sign, wait):
    for i, name in enumerate(alpha.MODES, 1):
        step(sign, f"M{i}", name.upper(), mode=name, wait=wait)


def specials(sign, wait):
    for i, name in enumerate(alpha.SPECIALS, 1):
        step(sign, f"S{i}", name.upper(), mode=name, wait=wait + 3)


def colors(sign, wait):
    for i, name in enumerate(alpha.COLORS, 1):
        step(sign, f"C{i}", color(name), name.upper(), mode="hold", wait=wait / 2)


def fonts(sign, wait):
    for i, name in enumerate(alpha.FONTS, 1):
        step(sign, f"F{i}", font(name), name.upper(), mode="hold", wait=wait / 2)
    step(sign, "F7", alpha.WIDE_ON, "WIDE", mode="hold", wait=wait / 2)


def clock(sign, wait):
    print("[K] setting time/date/day from this computer", flush=True)
    sign.send(alpha.set_time(), alpha.set_date(), alpha.set_day_of_week(), alpha.set_time_format(False))
    replies, _ = sign.query(alpha.read_special(" "))
    print(f"    sign now reports time {replies}", flush=True)
    step(sign, "K1", color("amber"), CALL_TIME, mode="hold", wait=wait)


def strings(sign, wait):
    print("[T] setting memory: TEXT A (256 B) + STRING 1 (32 B). This erases stored messages.", flush=True)
    sign.send(set_memory_config(text_file_entry("A", 0x100), string_file_entry("1", 0x20)))
    time.sleep(1)
    sign.send(write_string("1", "--"))
    step(sign, "T1", color("green"), "TEMP ", color("amber"), call_string("1"), mode="hold", wait=2)
    for value in ["68F", "69F", "70F", "71F", "72F", "HOT!"]:
        print(f"    STRING 1 = {value}", flush=True)
        sign.send(write_string("1", value))
        time.sleep(2)
    replies, _ = sign.query(read_string("1"))
    print(f"    read back STRING 1: {replies}", flush=True)
    time.sleep(wait / 2)


def fixed(sign, wait):
    """Like `strings`, but fixed-width characters + padded values, so nothing shifts."""
    print("[V] setting memory: TEXT A (256 B) + STRING 1 (32 B). This erases stored messages.", flush=True)
    sign.send(set_memory_config(text_file_entry("A", 0x100), string_file_entry("1", 0x20)))
    time.sleep(1)
    sign.send(write_string("1", "  --"))
    step(sign, "V1", color("green"), "TEMP ", color("amber"), alpha.FIXED_WIDTH, call_string("1"),
         mode="hold", wait=2)
    for value in ["68F", "69F", "70F", "71F", "72F", "HOT!", "1F", "100F"]:
        padded = value.rjust(4)
        print(f"    STRING 1 = {padded!r}", flush=True)
        sign.send(write_string("1", padded))
        time.sleep(2.5)
    time.sleep(wait / 2)


def beeps(sign, wait):
    sign.send(alpha.speaker(True))
    for code, kind, label in [("B1", "beeps", "3 BEEPS"), ("B2", "long", "LONG TONE"),
                              ("B3", "custom", "CUSTOM TONE")]:
        step(sign, code, label, mode="hold", wait=0.5)
        sign.send(tone(kind, freq=0x40, duration=3, repeat=2))
        time.sleep(wait / 2)


def tones(sign, wait):
    """Long custom tones at different pitches, to check whether frequency changes anything."""
    sign.send(alpha.speaker(True))
    for i, freq in enumerate([0x10, 0x40, 0x80, 0xC0, 0xFE], 1):
        step(sign, f"P{i}", f"PITCH {freq:02X}", mode="hold", wait=0.5)
        sign.send(tone("custom", freq=freq, duration=0xF, repeat=0))  # ~1.5 s, once
        time.sleep(3)


SECTIONS = {"modes": modes, "specials": specials, "colors": colors, "fonts": fonts,
            "clock": clock, "strings": strings, "fixed": fixed, "beeps": beeps, "tones": tones}


def main():
    p = argparse.ArgumentParser(prog="alpha-demo", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("sections", nargs="*", help=f"any of: {' '.join(SECTIONS)} (default: all)")
    p.add_argument("--wait", type=float, default=7, help="seconds per step")
    add_port_args(p)
    args = p.parse_args()
    unknown = set(args.sections) - set(SECTIONS)
    if unknown:
        p.error(f"unknown section(s): {', '.join(sorted(unknown))}")

    with open_sign(p, args) as sign:
        for name in args.sections or SECTIONS:
            print(f"=== {name} ===", flush=True)
            SECTIONS[name](sign, args.wait)
        sign.send(write_text(color("green"), "DEMO DONE", mode="hold"))
        print("done", flush=True)


if __name__ == "__main__":
    main()
