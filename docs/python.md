# PC bench tools and Python library

Check a sign from a computer, over RS-232 or RS-485, before building the ESP32 controller: read its status, test every LED, try every mode and color. The same package is a small Python library for scripting a sign directly. It runs on anything with Python 3.10+ and a serial port: Windows, Mac, Linux, a Raspberry Pi. Wire it up first ([wiring.md](wiring.md#from-a-pc-usb-serial-adapter)).

## Install

```sh
pip install "alpha-sign @ git+https://github.com/manbearwiz/esphome-alpha-sign"
```

That installs the library and four commands. The only dependency is `pyserial`.

Then tell the tools which port the sign is on, once per shell:

```sh
export ALPHA_PORT=/dev/ttyUSB0      # Linux / Raspberry Pi with a USB adapter
```
```powershell
$env:ALPHA_PORT = "COM3"            # Windows
```

`alpha-send --list-ports` lists the serial ports it can see. Every command also takes `--port`, `--baud` and `--framing`.

## Commands

| Command | What it does |
|---|---|
| `alpha-send "HELLO"` | Show a message. `--mode flash`, `--mode fireworks`, `--color red`; `"GOOD\|MORNING"` shows two pages, and `"{red}HOT {green}DOGS"` mixes colors ([tags](esphome.md#styling-text)). `--priority` shows it on top of the normal message until `--clear-priority`. |
| `alpha-read` | Read-only status: firmware, clock, memory, speaker. A good first test: if it prints values, both directions work. |
| `alpha-pixels` | Dead-pixel test: each color solid, then with a marker every 10th column. **Erases stored messages.** |
| `alpha-demo [sections…]` | A labelled tour of modes, effects, colors, fonts, the clock and STRING files. `strings` and `fixed` erase stored messages; `beeps` and `tones` are loud. |

`alpha-send --help` lists every mode and color.

## Library

```python
from alpha_sign import Sign

with Sign.open("COM3") as sign:                     # or "/dev/ttyUSB0", "/dev/serial0"
    sign.show("HELLO|WORLD", mode="hold", color="green")
    sign.set_clock()                                # from this computer's clock
```

`show`, `show_priority` / `clear_priority`, `set_clock` and `beep` cover the common cases. Text goes through `protocol.printable()`, so `|` page breaks and `{red}`-style [tags](esphome.md#styling-text) work. For everything else, build commands with `alpha_sign.protocol` and send them:

```python
from alpha_sign import Sign, protocol as p

with Sign.open("/dev/ttyUSB0") as sign:
    # A STRING file holds a value that updates in place, with no flicker.
    sign.send(p.set_memory_config(p.text_file_entry("A", 0x100),
                                  p.string_file_entry("1", 0x20)))      # erases stored messages
    sign.send(p.write_text(p.color("green"), "TEMP ", p.color("amber"),
                           p.FIXED_WIDTH, p.call_string("1"), mode="hold"))
    sign.send(p.write_string("1", " 68F"))

    replies, raw = sign.query(p.read_special(";"))                      # read the date
    print(replies)                                                      # [(b'E;120326', True)]
```

- `alpha_sign.protocol` is pure bytes with no I/O. You can use it over a TCP serial bridge or anything else that moves bytes; `Sign` only needs an object with `write`, `flush`, `read` and `close`.
- Mode, color and font names are in `protocol.ALL_MODES`, `protocol.COLORS` and `protocol.FONTS`.
- [protocol-notes.md](protocol-notes.md) has what works on a 220C and its quirks.

## RS-485

The tools send the same bytes over RS-485, so a USB-to-RS-485 adapter that switches direction by itself should work like any other port. Wire A to RJ12 pin 2, B to pin 5 and GND to pin 1. This was tested with a XIAO and Seeed's RS485 board passing bytes through from USB, not with an off-the-shelf adapter.

## Raspberry Pi

**With a USB-RS-232 adapter** (simplest): plug it in and use `/dev/ttyUSB0`. Add yourself to the `dialout` group so you don't need `sudo`:

```sh
sudo usermod -aG dialout $USER     # then log out and back in
```

**With the GPIO UART** and a MAX3232 module ([wiring.md](wiring.md#from-an-esp32-or-a-raspberry-pis-gpio-uart)): run `sudo raspi-config`, then Interface Options → Serial Port. Answer **No** to a login shell over serial and **Yes** to the serial port hardware. After a reboot, use `/dev/serial0`.

## Prolific PL2303TA adapters on Windows 11

Prolific's Windows 11 driver refuses older PL2303TA chips. The device shows up as *"PL2303TA DO NOT SUPPORT WINDOWS 11…"* and the COM port won't open. The easiest fix is a different adapter (FTDI, CH340 or CP2102).

To keep using the PL2303, pass it into WSL and use the library's raw-USB driver (the stock WSL kernel has no `pl2303` module):

1. One-time setup:
   - In Windows: `winget install dorssel.usbipd-win`.
   - Find the adapter's BUSID (`067b:2303`) with `usbipd list`, then run `usbipd bind --busid <BUSID>` as admin.
   - In WSL: `sudo apt install libusb-1.0-0`, then install the library with the extra: `pip install "alpha-sign[pl2303] @ git+https://github.com/manbearwiz/esphome-alpha-sign"`.
2. Each session, in Windows: `wsl -e true` to make sure WSL is running, then `usbipd attach --wsl --busid <BUSID>`. WSL drops the device when it goes idle, so re-run this whenever the port goes missing.
3. In WSL, use the port name `pl2303`:
   ```sh
   sudo alpha-send --port pl2303 "HELLO"
   ```
   Root is needed for raw USB access unless you add a udev rule for `067b:2303`.

## Developing

```sh
git clone https://github.com/manbearwiz/esphome-alpha-sign
cd esphome-alpha-sign
pip install -e ".[dev]"
pytest
```

The mode, color and font codes live in [src/alpha_sign/codes.py](../src/alpha_sign/codes.py). The ESPHome component reads the same file, so change them there only; `pytest` checks the ESPHome selects still match.
