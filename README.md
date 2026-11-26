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

Every script takes `--port` (default `$ALPHA_PORT`), `--baud` and `--framing`.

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
