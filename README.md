# hacking-alpha-sign

Giving old Alpha 220C LED signs (Adaptive Micro Systems, 120×7, red/green/amber) a second life as Home Assistant displays.

- [PLAN.md](PLAN.md): the roadmap, a checklist and everything learned so far
- [docs/](docs/): the vendor protocol, cabling and networking manuals, and a DB9-to-RJ12 pinout
- [tools/](tools/): Python tools for talking to the sign over serial

## Wiring

The sign's RJ12 jack carries RS-232 (and RS-485). Use a **6-wire, straight-through** RJ12 cord into a DB9-female modular adapter wired like this:

| Sign RJ12 pin | Signal | DB9 pin (PC side) |
|---|---|---|
| 1 | GND | 5 |
| 3 | Sign RXD | 3 (PC TXD) |
| 4 | Sign TXD | 2 (PC RXD) |
| 2, 5, 6 | RS485+, RS485−, +5V | not connected (insulate pin 6) |

Settings: 9600 baud, 8N1, no flow control. Address `Z00` reaches every sign.

## Tools

```sh
pip install -r requirements.txt
export ALPHA_PORT=/dev/ttyUSB0        # PowerShell: $env:ALPHA_PORT = "COM3"
```

| Script | What it does |
|---|---|
| `tools/alpha_send.py "HELLO" --mode hold --color green` | Show a message (`--special fireworks` etc. too) |
| `tools/alpha_read.py` | Read-only status: firmware, clock, memory, speaker |
| `tools/alpha_demo.py [sections…]` | Labelled tour of modes, effects, colors, fonts, clock, STRING files. `strings`/`fixed` erase stored messages; `beeps`/`tones` are loud. |
| `tools/alpha_pixels.py` | Dead-pixel test: each color solid, then with a marker every 10th column |
| `tools/alpha.py` | The protocol library the scripts share |
| `tools/perfboard_layout.py` | Draws [docs/perfboard-layout.png](docs/perfboard-layout.png) for the perfboard build (needs `matplotlib`) |

Every script takes `--port` (default `$ALPHA_PORT`), `--baud` and `--framing`.

## ESPHome (Home Assistant)

[esphome/alpha-sign.yaml](esphome/alpha-sign.yaml) runs a sign from a Seeed XIAO ESP32-C6 and a MAX3232 RS-232 level shifter (bench wiring is in [PLAN.md](PLAN.md), phase C2). It gives Home Assistant a message box, mode and color pickers, a display on/off switch, a speaker switch, a "sign online" sensor, and it keeps the sign's clock set, including after a power cut.

The config is split in two:

- [esphome/alpha-sign.yaml](esphome/alpha-sign.yaml) is a **remote package** with all the logic. Devices pull it from this repo, so a fix pushed here reaches every sign the next time you click Install.
- [esphome/example-device.yaml](esphome/example-device.yaml) is what you paste into the dashboard: a name, Wi-Fi, the API key and a pointer to the package (about 25 lines). Anything you add to it overrides the package, for example other UART pins.

1. In the ESPHome dashboard, create a device and replace its YAML with `example-device.yaml`. Change `name` and `friendly_name`. The protocol helpers ([esphome/components/alpha_sign](esphome/components/alpha_sign)) are also pulled from this repo, so there's nothing else to copy.
2. Add the keys from [secrets.yaml.example](esphome/secrets.yaml.example) to your ESPHome secrets.
3. Flash once over USB (ESPHome dashboard → Install → Plug into this computer), then over Wi-Fi after that.
4. Home Assistant finds the device; adopt it with the API key from your secrets.

For more signs, add one device per sign with its own `name`. To move an existing device to the package, keep its `name` so Home Assistant sees the same device.

The mode and color codes live in one place, [alpha_codes.py](esphome/components/alpha_sign/alpha_codes.py). The component's `__init__.py` turns them into C++ tables at compile time, and `tools/alpha.py` imports the same file.

### Using it from automations

The device adds two Home Assistant actions (named after the device; these are for `alpha-sign`):

```yaml
# Flash "DOORBELL" in red for 30 seconds, then go back to the Message box's text
action: esphome.alpha_sign_show_message
data:
  message: DOORBELL
  mode: flash      # optional; default = the Mode select
  color: red       # optional; default = the Color select
  seconds: 30      # optional; default 0 = keep it up (and copy it into the Message box)
```

```yaml
action: esphome.alpha_sign_beep   # three loud beeps; needs the Speaker switch on
```

Only `message` is required. An unknown mode or color falls back to rotate / auto and logs a warning.

The **Display** switch blanks the sign (the 220C has no standby mode, but the LEDs are most of its power draw). While it's off, Message box edits are saved but not shown; `show_message` still gets through, and a timed one goes back to blank. An untimed `show_message` turns the display back on. For example, to blank the sign overnight:

```yaml
triggers:
  - trigger: time
    at: "23:00:00"
actions:
  - action: switch.turn_off
    target:
      entity_id: switch.alpha_sign_display
```

- **Modes:** rotate, hold, flash, scroll, roll-up, roll-down, roll-left, roll-right, wipe-up, wipe-down, wipe-left, wipe-right, auto, roll-in, roll-out, wipe-in, wipe-out, compressed-rotate, and the special effects twinkle, sparkle, snow, interlock, switch, starburst, welcome, slot-machine, cycle-colors, thank-you, no-smoking, dont-drink-drive, running-animal, fireworks, turbo-car, cherry-bomb.
- **Colors:** auto, red, green, amber, dim-red, dim-green, brown, orange, yellow, rainbow1, rainbow2, mix.
- **Text:** printable ASCII only, up to 125 characters; anything else shows as `?`. A `|` or a newline starts a new page (the sign's 0CH code), so `GOOD|MORNING` shows "GOOD", then "MORNING", each centered. This works in the Message box too.

### Prolific PL2303TA adapters on Windows 11

Prolific's Windows 11 driver refuses older PL2303TA chips (the device shows up as *"PL2303TA DO NOT SUPPORT WINDOWS 11…"* and the COM port won't open). The easiest fix is an FTDI, CH340 or CP2102 USB-to-RS232 adapter. To keep using the PL2303 instead, pass it into WSL and use the raw-USB driver in `tools/pl2303.py` (the stock WSL kernel has no `pl2303` module):

1. One-time setup:
   - In Windows: `winget install dorssel.usbipd-win`.
   - Find the adapter's BUSID (`067b:2303`) with `usbipd list`, then run `usbipd bind --busid <BUSID>` as admin.
   - In WSL: `sudo apt install python3-usb`.
2. Each session, in Windows: `wsl -e true` to make sure WSL is running, then `usbipd attach --wsl --busid <BUSID>`. WSL drops the device when it goes idle, so re-run this whenever the port goes missing.
3. From the repo folder in Windows:
   ```powershell
   wsl -u root python3 tools/alpha_send.py --port pl2303 "HELLO"
   ```
   Root is needed for raw USB access unless you add a udev rule for `067b:2303`. Add `-d <distro>` (e.g. `wsl -d Ubuntu …`) if your default WSL distro isn't the one with `python3-usb`.
