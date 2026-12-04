# hacking-alpha-sign

Give an old **Alpha LED sign** a second life: send it messages from Python, or put it on your Wi-Fi and drive it from **Home Assistant**.

Alpha signs (made by Adaptive Micro Systems of Milwaukee, which also made the BetaBrite) were everywhere in the '90s and 2000s: theaters, shops, offices. They're built like tanks and turn up cheap secondhand. They all speak the same serial protocol over a phone-style RJ12 jack, so a few dollars of parts is enough to control one.

Everything here was built and tested on an **Alpha 220C** (one line, 120 × 7 pixels, red/green/amber). Other Alpha and BetaBrite signs use the same protocol and will probably work.

## Pick your path

| | You need | Start here |
|---|---|---|
| **From a computer** (Windows, Mac, Linux, Raspberry Pi) | A USB-to-RS-232 adapter, a DB9-to-RJ12 modular adapter, a 6-wire RJ12 cord | [Wiring](docs/wiring.md#from-a-pc-usb-serial-adapter), then the [Python library](docs/python.md) |
| **From Home Assistant** | An ESP32 (XIAO ESP32-C6), a MAX3232 level shifter, an RJ12 breakout: about $15 per sign. It can run on power from the sign. | [Parts](docs/parts.md), [wiring](docs/wiring.md#from-an-esp32-or-a-raspberry-pis-gpio-uart), then [ESPHome](docs/esphome.md) |

## Quick start: Python

```sh
pip install "alpha-sign @ git+https://github.com/manbearwiz/hacking-alpha-sign"
alpha-send --port COM3 "HELLO|WORLD" --mode hold --color green
```

```python
from alpha_sign import Sign

with Sign.open("/dev/ttyUSB0") as sign:
    sign.show("DOORBELL", mode="flash", color="red")
```

## Quick start: Home Assistant

Paste [esphome/example-device.yaml](esphome/example-device.yaml) into the ESPHome dashboard, add your Wi-Fi and API key to its secrets, and flash. The rest of the config comes from this repo. Then, from any automation:

```yaml
action: esphome.alpha_sign_show_message
data:
  message: DOORBELL
  mode: flash
  color: red
  seconds: 30
```

You also get a message box, mode and color pickers, a display on/off switch, a speaker switch and a "sign online" sensor, and the sign's clock is kept set, even after a power cut.

## Docs

- [wiring.md](docs/wiring.md): the sign's RJ12 pinout, the cord, PC and ESP32 wiring
- [python.md](docs/python.md): the library and the `alpha-send`, `alpha-read`, `alpha-pixels`, `alpha-demo` commands, plus Raspberry Pi notes
- [esphome.md](docs/esphome.md): the ESP32 controller, Home Assistant entities and actions, powering it from the sign
- [parts.md](docs/parts.md): tested parts with part numbers, and alternatives
- [perfboard.md](docs/perfboard.md): a soldered layout for the ESP32 controller
- [protocol-notes.md](docs/protocol-notes.md): what works on a 220C, and the quirks the manual doesn't mention
- [vendor/](docs/vendor/): the original Alpha protocol and cabling manuals

## Status

Working on an Alpha 220C: messages, all modes, effects and colors, page breaks, the clock, STRING files, DOTS pictures, beeps, reading status back, and the ESPHome controller powered from the sign.

Not tested yet:
- other Alpha sign models
- RS-485 (chaining several signs on one cable)
- a long soak test of powering the ESP32 from the sign
- the priority file (used for timed messages and the Display switch), and the flash and speed tags

Issues and reports from other sign models are welcome.

## Repository layout

| Path | What |
|---|---|
| [src/alpha_sign/](src/alpha_sign/) | The Python library and command-line tools |
| [esphome/](esphome/) | The ESPHome package, an example device, and the `alpha_sign` component |
| [docs/](docs/) | Guides, and the vendor manuals in `docs/vendor/` |
| [tests/](tests/) | `pytest` tests (protocol bytes, and that the ESPHome side matches the library) |
| [tools/perfboard_layout.py](tools/perfboard_layout.py) | Draws the perfboard layout (needs `matplotlib`) |

## License

MIT for everything in this repo except [docs/vendor/](docs/vendor/), which holds the sign maker's manuals and example code under their own copyright.
