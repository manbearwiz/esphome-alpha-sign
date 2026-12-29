# esphome-alpha-sign

Put an old **Alpha or BetaBrite LED sign** on your Wi-Fi and drive it from **Home Assistant**: an ESPHome component and config for a $15 ESP32 controller that plugs into the sign's data jack, and can run on the sign's own power.

Alpha signs (made by Adaptive Micro Systems of Milwaukee, which also made the BetaBrite) were everywhere in the '90s and 2000s: theaters, shops, offices. They're built like tanks and turn up cheap secondhand. They all speak the same serial protocol over a phone-style RJ12 jack, so a few dollars of parts is enough to control one.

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

No soldering, and about $15 per sign:

1. **Buy the parts** ([parts.md](docs/parts.md)): a Seeed XIAO ESP32-C6, Seeed's RS485 board for it, and a 6-wire RJ12 cord.
2. **Flash the XIAO** ([esphome.md](docs/esphome.md#install)): paste [example-device.yaml](esphome/example-device.yaml) into the ESPHome dashboard, add your Wi-Fi and API key to its secrets, and install over USB. The rest of the config is pulled from this repo, so fixes reach your sign the next time you click Install.
3. **Wire it to the sign** ([wiring.md](docs/wiring.md#rs-485-from-a-xiao-esp32-c6)): plug the XIAO into the board and put four of the cord's wires in its screw terminals. The fourth powers it from the sign, so there's no other cable.

Use one controller per sign, so each gets its own message.

RS-232 works too, but it takes more parts and some soldering. See [when it makes sense](docs/wiring.md#rs-485-or-rs-232).

## Bench test from a PC (optional)

Before building the controller, you can check a sign from a computer with a USB-to-RS-232 adapter and a DB9-to-RJ12 modular adapter ([wiring](docs/wiring.md#rs-232-from-a-pc)). The bench tools read its status, test every LED and tour its features:

```sh
pip install "alpha-sign @ git+https://github.com/manbearwiz/esphome-alpha-sign"
alpha-read --port COM3                 # firmware, clock, memory: proves both directions work
alpha-send --port COM3 "HELLO|WORLD" --mode hold --color green
alpha-pixels --port COM3               # dead-pixel test
```

See [python.md](docs/python.md). The same package is a small Python library too, if you'd rather script a sign directly.

## Docs

Building one:

- [parts.md](docs/parts.md): what to buy, with part numbers and alternatives
- [esphome.md](docs/esphome.md): flashing, powering it from the sign, and everything in Home Assistant, with example automations
- [wiring.md](docs/wiring.md): the sign's jack, the cord, and RS-485 and RS-232 wiring

Reference:

- [python.md](docs/python.md): the PC bench tools and the Python library
- [protocol-notes.md](docs/protocol-notes.md): what works on a 220C, and the quirks the manual doesn't mention
- [perfboard.md](docs/perfboard.md): a soldered layout for the RS-232 build
- [hardware/](hardware/): a custom PCB for RS-232, designed but not yet made
- [vendor/](docs/vendor/): the original Alpha protocol and cabling manuals

## Status

Working on an Alpha 220C: messages, modes, effects and colors, page breaks, live values, icons, timed messages, the clock, beeps and reading status back. The ESPHome controller works over RS-485 and RS-232, and can run on the sign's own power with either.

Not tested yet:

- other Alpha sign models
- the `{flash}` and `{nohold}` tags

Issues and reports from other sign models are welcome.

## Repository layout

| Path | What |
|---|---|
| [src/alpha_sign/](src/alpha_sign/) | The Python library and command-line tools |
| [esphome/](esphome/) | The ESPHome package, an example device, and the `alpha_sign` component |
| [docs/](docs/) | Guides, and the vendor manuals in `docs/vendor/` |
| [hardware/](hardware/) | KiCad project for a custom RS-232 PCB, with ready-to-order JLCPCB files |
| [tests/](tests/) | `pytest` tests (protocol bytes, and that the ESPHome side matches the library) |
| [tools/perfboard_layout.py](tools/perfboard_layout.py) | Draws the perfboard layout (needs `matplotlib`) |
| [tools/icon_sheet.py](tools/icon_sheet.py) | Draws the `{icon:NAME}` pictures into `docs/icons.svg` |

## License

MIT for everything in this repo except [docs/vendor/](docs/vendor/), which holds the sign maker's manuals and example code under their own copyright.
