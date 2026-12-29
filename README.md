# esphome-alpha-sign

Put an old **Alpha or BetaBrite LED sign** on your Wi-Fi and drive it from **Home Assistant**: an ESPHome component and config for a $15 ESP32 controller that plugs into the sign's data jack, and can run on the sign's own power.

Alpha signs (made by Adaptive Micro Systems of Milwaukee, which also made the BetaBrite) were everywhere in the '90s and 2000s: theaters, shops, offices. They're built like tanks and turn up cheap secondhand. They all speak the same serial protocol over a phone-style RJ12 jack, so a few dollars of parts is enough to control one. The jack carries both **RS-232 and RS-485**, and this project works with either.

Everything here was built and tested on an **Alpha 220C** (one line, 120 × 7 pixels, red/green/amber). Other Alpha and BetaBrite signs use the same protocol and will probably work.

## What you get in Home Assistant

- A **Message** box, with `|` for page breaks and tags like `{red}HOT {green}DOGS` or `{flash}SALE{/flash}`
- Three **Value** boxes for live numbers, like a temperature, that update without blanking the sign
- **Mode** and **Color** pickers: scroll, flash, fireworks, rainbow and 30-odd more
- A **Display** on/off switch, a **Speaker** switch and a **Sign online** sensor
- Actions for automations: timed alerts on top of the normal message, ending them early, and beeps
- The sign's clock kept set from Home Assistant, even after a power cut

```yaml
# Doorbell: flash "DOORBELL" in red for 30 seconds, then back to the normal message
action: esphome.alpha_sign_show_message
data:
  message: DOORBELL
  mode: flash
  color: red
  seconds: 30
```

## Build one

1. **Parts** ([parts.md](docs/parts.md)): a Seeed XIAO ESP32-C6, Seeed's ready-made RS485 expansion board for it, and a 6-wire RJ12 cord.
2. **Wiring** ([wiring.md](docs/wiring.md#rs-485-from-a-xiao-esp32-c6)): plug the XIAO into the board and put three of the cord's wires in its screw terminals. No soldering.
3. **Firmware** ([esphome.md](docs/esphome.md)): paste [example-device.yaml](esphome/example-device.yaml) into the ESPHome dashboard, add [rs485.yaml](docs/esphome.md#rs-485) to its package and your Wi-Fi and API key to its secrets, and flash. The rest of the config is pulled from this repo, so fixes reach your sign the next time you click Install.

**RS-232 works too,** with a MAX3232 level shifter instead of the RS485 board: see the [parts](docs/parts.md#the-rs-232-build) and [wiring](docs/wiring.md#from-an-esp32-or-a-raspberry-pis-gpio-uart). It takes some soldering, but it's the build with the most testing so far.

Use one controller per sign. They're cheap, and each sign gets its own message.

## Bench test from a PC (optional)

Before building the controller, you can check a sign from a computer with a USB-to-RS-232 adapter and a DB9-to-RJ12 modular adapter ([wiring](docs/wiring.md#from-a-pc-usb-serial-adapter)). The bench tools read its status, test every LED and tour its features:

```sh
pip install "alpha-sign @ git+https://github.com/manbearwiz/esphome-alpha-sign"
alpha-read --port COM3                 # firmware, clock, memory: proves both directions work
alpha-send --port COM3 "HELLO|WORLD" --mode hold --color green
alpha-pixels --port COM3               # dead-pixel test
```

See [python.md](docs/python.md). The same package is a small Python library too, if you'd rather script a sign directly.

## Docs

- [wiring.md](docs/wiring.md): the sign's RJ12 pinout, the cord, PC and ESP32 wiring
- [python.md](docs/python.md): the PC bench tools (`alpha-read`, `alpha-send`, `alpha-pixels`, `alpha-demo`) and the Python library, plus Raspberry Pi notes
- [esphome.md](docs/esphome.md): the ESP32 controller, Home Assistant entities and actions, powering it from the sign
- [parts.md](docs/parts.md): tested parts with part numbers, and alternatives
- [perfboard.md](docs/perfboard.md): a soldered layout for the ESP32 controller
- [protocol-notes.md](docs/protocol-notes.md): what works on a 220C, and the quirks the manual doesn't mention
- [vendor/](docs/vendor/): the original Alpha protocol and cabling manuals

## Status

Working on an Alpha 220C: messages, all modes, effects and colors, page breaks, the clock, STRING files, DOTS pictures, beeps, reading status back, and the ESPHome controller powered from the sign.

Over RS-485, reading status and showing a priority message work on the 220C from a PC, through the XIAO and Seeed's board.

Not tested yet:
- other Alpha sign models
- the ESPHome controller over RS-485 (the config is checked, but it hasn't run a sign yet)
- a long soak test of powering the ESP32 from the sign
- the flash and speed tags

Issues and reports from other sign models are welcome.

## Repository layout

| Path | What |
|---|---|
| [src/alpha_sign/](src/alpha_sign/) | The Python library and command-line tools |
| [esphome/](esphome/) | The ESPHome package, an example device, and the `alpha_sign` component |
| [docs/](docs/) | Guides, and the vendor manuals in `docs/vendor/` |
| [hardware/](hardware/) | KiCad project for a custom PCB, with ready-to-order JLCPCB files |
| [tests/](tests/) | `pytest` tests (protocol bytes, and that the ESPHome side matches the library) |
| [tools/perfboard_layout.py](tools/perfboard_layout.py) | Draws the perfboard layout (needs `matplotlib`) |
| [tools/icon_sheet.py](tools/icon_sheet.py) | Draws the `{icon:NAME}` pictures into `docs/icons.svg` |

## License

MIT for everything in this repo except [docs/vendor/](docs/vendor/), which holds the sign maker's manuals and example code under their own copyright.
