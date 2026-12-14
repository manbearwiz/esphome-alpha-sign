"""Protocol tests: byte-exact packets that are known to work on an Alpha 220C."""

from datetime import datetime

import pytest

from alpha_sign import protocol as p


def test_packet_framing():
    assert p.packet(b"E!00") == b"\x00" * 5 + b"\x01Z00\x02E!00\x04"


def test_write_text_with_color_and_special_mode():
    cmd = p.write_text(p.color("red"), "HI", mode="fireworks")
    assert cmd == b"AA\x1b nX\x1c1HI"


def test_write_text_plain_mode_and_label():
    assert p.write_text("X", mode="hold", label="B") == b"AB\x1b bX"


def test_unknown_mode_raises():
    with pytest.raises(KeyError):
        p.write_text("X", mode="nope")


@pytest.mark.parametrize("text, expected", [
    ("GOOD|MORNING", b"GOOD\x0cMORNING"),
    ("A\r\nB", b"A\x0cB"),
    ("café", b"caf?"),
    ("tab\there", b"tab?here"),
])
def test_printable(text, expected):
    assert p.printable(text) == expected


def test_clock_commands():
    dt = datetime(2026, 12, 3, 7, 5)  # a Thursday
    assert p.set_time(dt) == b"E 0705"
    assert p.set_date(dt) == b"E;120326"
    assert p.set_day_of_week(dt) == b"E&5"  # 1 = Sunday


def test_speaker_and_tone():
    assert p.speaker(True) == b"E!00"
    assert p.speaker(False) == b"E!FF"
    assert p.tone("beeps") == b"E(1"
    assert p.tone("custom", freq=0x40, duration=3, repeat=2) == b"E(2403" + b"2"


def _reply(data):
    body = p.STX + data + p.ETX
    return b"\x00" * 5 + p.SOH + b"000" + body + f"{sum(body) & 0xFFFF:04X}".encode() + p.EOT


def test_parse_reply_good_checksum():
    assert p.parse_reply(_reply(b"E;120326")) == [(b"E;120326", True)]


def test_parse_reply_bad_checksum():
    raw = _reply(b"E;120326").replace(b"E;12", b"E;13")
    assert p.parse_reply(raw) == [(b"E;130326", False)]


def test_parse_reply_ignores_noise_and_finds_every_frame():
    raw = b"junk" + _reply(b"E;010198") + _reply(b"E!00")
    assert [d for d, ok in p.parse_reply(raw) if ok] == [b"E;010198", b"E!00"]


@pytest.mark.parametrize("text, expected", [
    ("{red}HOT {green}DOGS", b"\x1c1HOT \x1c2DOGS"),
    ("{flash}SALE{/flash}!", b"\x071SALE\x070!"),
    ("{speed5}FAST", b"\x19FAST"),
    ("IT IS {time}", b"IT IS \x13"),
    ("HI{mode:snow}BRR", b"HI\x1b n2BRR"),  # a new section in another mode
    ("{mode:hold}X", b"\x1b bX"),
    ("{icon:sun}28F", b"\x14B28F"),  # the first icon is file B
    ("{icon:sunny}", b"\x14B"),  # Home Assistant's weather names work too
    ("{nope} {red", b"{nope} {red"),  # unknown or unclosed tags stay as text
])
def test_printable_markup(text, expected):
    assert p.printable(text) == expected


def test_priority_file():
    assert p.write_priority("ALERT", mode="flash") == b"A0\x1b cALERT"
    assert p.clear_priority() == b"A0"  # the manual's "disable priority TEXT file" packet


def test_write_dots_pauses_after_size_bytes():
    cmd = p.write_dots("R", ["12", "21"])
    assert cmd == b"IR0202" + p.PAUSE + b"12\r21\r"


def test_icons_fit_the_sign():
    from alpha_sign import codes
    files = codes.icon_files()
    assert len(files) == len(codes.ICONS) <= len(codes.ICON_LABELS)
    assert not set(files) & {"A", "0", "1", "2", "3"}  # labels the firmware already uses
    for label, rows in files.items():
        assert len(rows) == 7, label  # the 220C is 7 pixels tall
        assert len({len(r) for r in rows}) == 1, label
        assert set("".join(rows)) <= set("0123"), label
    assert set(codes.ICON_ALIASES.values()) <= set(codes.ICONS)


def test_speed_range():
    assert p.speed(1) == b"\x15"
    with pytest.raises(ValueError):
        p.speed(6)
