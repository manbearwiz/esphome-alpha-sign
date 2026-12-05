# ESPHome and Home Assistant

An ESP32 running ESPHome sits on the back of the sign, joins your Wi-Fi, and shows up in Home Assistant with a message box, mode and color pickers, and actions you can call from automations. One ESP32 per sign.

## Hardware

The tested build costs about $15 per sign:

- **Seeed XIAO ESP32-C6.** Small, cheap, and has a connector for an external antenna.
- **Adafruit RS232 Pal** (a MAX3232E level shifter). Any 3.3 V MAX3232 module works.
- **SparkFun RJ11 breakout** with its 6-pin jack, and a short 6-wire straight-through RJ12 cord.
- **1000 µF 16 V capacitor**, if you power it from the sign (below).

Wiring is in [wiring.md](wiring.md#from-an-esp32-or-a-raspberry-pis-gpio-uart); a soldered layout is in [perfboard.md](perfboard.md); part numbers and alternatives are in [parts.md](parts.md).

Other ESP32 boards work too: change `esp32:` and the UART pins in your device YAML. Avoid the ESP8266, which has only one usable UART.

## Install

The config comes in two parts:

- [esphome/alpha-sign.yaml](../esphome/alpha-sign.yaml) is a **remote package** with all the logic. Your device pulls it from this repo, so fixes reach your sign the next time you click Install.
- [esphome/example-device.yaml](../esphome/example-device.yaml) is the short file you paste into the dashboard: a name, Wi-Fi, an API key and a pointer to the package.

1. In the ESPHome dashboard, create a device and replace its YAML with `example-device.yaml`. Change `name` and `friendly_name`.
2. Add `wifi_ssid`, `wifi_password` and `alpha_sign_api_key` to your ESPHome secrets ([secrets.yaml.example](../esphome/secrets.yaml.example) shows how to generate a key).
3. Flash it once over USB (Install → Plug into this computer). After that, updates go over Wi-Fi.
4. Home Assistant finds the device; adopt it with the API key.

Anything you add to your device YAML overrides the package, for example other UART pins:

```yaml
uart:
  tx_pin: GPIO21
  rx_pin: GPIO20
```

For more signs, add one device per sign, each with its own `name`.

## What you get in Home Assistant

| Entity | What it does |
|---|---|
| **Message** (text) | What the sign shows. `\|` or a newline starts a new page, and [tags](#styling-text) like `{red}` style it. Up to 125 characters of printable ASCII; anything else shows as `?`. |
| **Mode**, **Color** (selects) | How the message is shown. Changing either re-sends the message. |
| **Display** (switch) | Off blanks the sign; on brings the message back. The 220C has no standby mode, but the LEDs are most of its power draw. |
| **Speaker** (switch) | Off by default. Needed for beeps. |
| **Sign online** (binary sensor) | The ESP32 reads the sign's date every 60 s; off means no valid reply. |
| Send test message, Sync clock, Beep, Restart (buttons) | |
| Wi-Fi signal, Uptime, Reset reason (diagnostics) | Uptime and Reset reason make brownouts visible when powered from the sign. |
| External antenna (config switch) | Switches the XIAO to its U.FL antenna connector. |

The device also keeps the sign's clock set from Home Assistant's time: on connect, every hour, and right after a power cut. The sign loses its clock and turns its speaker back on whenever it loses power; the ESP32 notices (the date reads 01/01/98) and restores both.

## Automations

The device adds two actions, named after the device (these are for `name: alpha-sign`):

```yaml
# Flash "DOORBELL" in red for 30 seconds, then go back to the Message box's text
action: esphome.alpha_sign_show_message
data:
  message: DOORBELL
  mode: flash      # optional; default = the Mode select
  color: red       # optional; default = the Color select
  seconds: 30      # optional; on top of the Message box for this long. 0 (default) = replace the Message box
```

```yaml
action: esphome.alpha_sign_beep   # three loud beeps; needs the Speaker switch on
```

Only `message` is required. An unknown mode or color falls back to rotate / auto and logs a warning.

- **Modes:** rotate, hold, flash, scroll, roll-up, roll-down, roll-left, roll-right, wipe-up, wipe-down, wipe-left, wipe-right, auto, roll-in, roll-out, wipe-in, wipe-out, compressed-rotate, and the special effects twinkle, sparkle, snow, interlock, switch, slide, spray, starburst, welcome, slot-machine, cycle-colors, thank-you, no-smoking, dont-drink-drive, running-animal, fireworks, turbo-car, cherry-bomb. (The 220C shows slide and spray as cycle-colors.)
- **Colors:** auto, red, green, amber, dim-red, dim-green, brown, orange, yellow, rainbow1, rainbow2, mix.

### Styling text

Tags inside the text change color or style partway through a message, in the Message box and in `show_message`:

| Tag | Effect |
|---|---|
| `{red}`, `{green}`, `{amber}`, … (any color name) | Color of what follows |
| `{flash}` … `{/flash}` | Flashing characters |
| `{wide}` … `{/wide}` | Double-width characters |
| `{speed1}` … `{speed5}` | Effect speed, slowest to fastest (4 is the default) |
| `{time}` | The sign's clock |
| `{nohold}` | No pause after the mode's effect |

For example `{red}HOT {green}DOGS` or `{amber}OPEN{flash}!{/flash}`. Unknown tags show as typed.

### Timed messages and the Display switch

Both use the sign's **priority file**, a built-in message slot that shows on top of everything else and needs no setup. Clearing it brings back the normal message, so the Message box's text is never rewritten.

- A timed `show_message` (with `seconds`) goes in the priority file, and is cleared when the time is up.
- The Display switch, when off, puts a blank page in the priority file. Message box, Mode and Color changes still go to the sign, out of sight, and appear when you turn it back on.
- A timed `show_message` while the display is off shows, then goes back to blank. An untimed one replaces the Message box and turns the display back on.

The priority file is in the protocol manual for every Alpha sign, but it hasn't been tested on a 220C yet. `alpha-send "TEST" --priority` and `alpha-send --clear-priority` try it from a PC.

Blank the sign overnight:

```yaml
triggers:
  - trigger: time
    at: "23:00:00"
actions:
  - action: switch.turn_off
    target:
      entity_id: switch.alpha_sign_display
```

## Power from the sign

The sign's RJ12 pin 6 supplies +5 V (fused, 200 mA), which can power the ESP32, so each sign needs just one cable. The ESP32's average draw fits easily; its Wi-Fi transmit bursts are briefly higher, so a **1000 µF capacitor** across 5 V and GND covers them. This has worked on the bench; a long soak test is still to do.

- Wire RJ12 pin 6 to the XIAO's **5V** pin, and the capacitor across 5V and GND with its **stripe (−) to ground**.
- **Never plug USB into the XIAO while it's connected to the sign.** The XIAO's 5V pin is tied to USB power, so the PC and the sign would feed each other. Flash over USB first with the sign cable unplugged; after that, update over Wi-Fi. (The [custom PCB](../hardware/README.md#usb-and-the-5v-terminal-at-the-same-time) has a diode that makes this safe.)
- **Power up in this order:** connect the cord while the sign is unplugged from the wall, then plug the sign in. Hot-plugging a discharged 1000 µF capacitor onto pin 6 draws a current spike that could trip the sign's fuse.
- **If it browns out** (Uptime keeps resetting, Reset reason says Brownout): add `wifi: output_power: 10dB` and `power_save_mode: light` to your device YAML, or power the ESP32 from USB instead.

If the fuse does trip, data still works and nothing is damaged, but that sign then needs USB power if the fuse isn't self-resetting.

## How it's built

- The YAML package does almost everything with ESPHome's standard building blocks: template entities, scripts, an interval and Home Assistant time.
- The [alpha_sign component](../esphome/components/alpha_sign) is a small C++ header with the protocol helpers the lambdas call: packet framing, checksums and text cleanup.
- The mode and color tables aren't written in C++. At compile time, the component's `__init__.py` reads them from the Python library's [codes.py](../src/alpha_sign/codes.py) and generates them, so there's one copy for both.
