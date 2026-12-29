"""Keep the ESPHome side in step with src/alpha_sign/codes.py."""

from pathlib import Path

import yaml

from alpha_sign import codes

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "esphome" / "sign.yaml"
HEADER = ROOT / "esphome" / "components" / "alpha_sign" / "alpha_sign.h"


class _EsphomeLoader(yaml.SafeLoader):
    """Reads ESPHome YAML, treating its tags (!secret, !lambda, !include ...) as plain values."""


_EsphomeLoader.add_multi_constructor("!", lambda loader, suffix, node: None)


def _selects():
    config = yaml.load(PACKAGE.read_text(encoding="utf-8"), Loader=_EsphomeLoader)
    return {s["name"]: s["options"] for s in config["select"]}


def test_mode_select_lists_every_mode():
    assert sorted(_selects()["Mode"]) == sorted(codes.all_modes())


def test_color_select_lists_every_color():
    assert sorted(_selects()["Color"]) == sorted(codes.COLORS)


def test_every_value_tag_has_a_value_entity():
    # {valueN} calls STRING file "N"; the package's "Value N" text writes it.
    config = yaml.load(PACKAGE.read_text(encoding="utf-8"), Loader=_EsphomeLoader)
    texts = {t["name"] for t in config["text"]}
    tags = [t for t in codes.markup() if t.startswith("value")]
    assert tags
    for tag in tags:
        assert f"Value {tag[len('value'):]}" in texts
    assert f'VALUE_LABELS[] = "{"".join(t[len("value"):] for t in sorted(tags))}"' in HEADER.read_text(encoding="utf-8")


def test_header_has_no_hand_written_tables():
    # The tables are generated from codes.py by the component's __init__.py.
    header = HEADER.read_text(encoding="utf-8")
    assert "MODES[] = ALPHA_SIGN_MODES" in header
    assert '{"rotate"' not in header


def test_package_has_no_secrets():
    # Devices supply Wi-Fi and the API key; the shared package must not reference them.
    assert "!secret" not in PACKAGE.read_text(encoding="utf-8")


def _load(name):
    return yaml.load((ROOT / "esphome" / name).read_text(encoding="utf-8"), Loader=_EsphomeLoader)


def test_sign_has_no_hardware_in_it():
    # sign.yaml has to work on any board, so the chip, pins and GPIO entities live elsewhere.
    sign = _load("sign.yaml")
    assert "esp32" not in sign
    assert not {"tx_pin", "rx_pin"} & set(sign["uart"])
    for kind in ("switch", "binary_sensor"):
        assert "gpio" not in {entity["platform"] for entity in sign[kind]}


def test_builds_only_set_the_uart_pins():
    # The RS-485 and RS-232 builds are the same sign and board, wired to different pins.
    pins = set()
    for name in ("xiao-c6-rs485.yaml", "xiao-c6-rs232.yaml"):
        build = _load(name)
        assert set(build) == {"packages", "uart"}
        assert set(build["packages"]) == {"sign", "board"}
        assert set(build["uart"]) == {"id", "tx_pin", "rx_pin"}
        assert build["uart"]["id"] == _load("sign.yaml")["uart"]["id"]
        pins |= {build["uart"]["tx_pin"], build["uart"]["rx_pin"]}
    assert len(pins) == 4


def test_component_source_is_overridable():
    # A device that pins a version or uses a fork must be able to move the C++ helpers along with
    # the YAML, so the source has to come from the substitution and nowhere else.
    config = yaml.load(PACKAGE.read_text(encoding="utf-8"), Loader=_EsphomeLoader)
    assert [c["source"] for c in config["external_components"]] == ["${alpha_sign_source}"]
    assert config["substitutions"]["alpha_sign_source"] == "github://manbearwiz/esphome-alpha-sign@master"
