# Parts

What to buy for an ESP32 controller ([esphome.md](esphome.md)). The sign talks RS-232 or RS-485 at 9600 baud on its RJ12 jack, so you need an ESP32 with a spare UART, an RS-232 level shifter or an RS-485 transceiver, a way to plug into the jack, and 5 V.

Prices are rough single-unit USD from late 2026.

## The RS-485 build

The one to build: ready-made boards, few parts and no soldering. It works on a 220C, though it's newer and has had less testing than the RS-232 build.

| Qty per sign | Part |
|---|---|
| 1 | Seeed XIAO ESP32-C6 with pre-soldered headers (Mouser 713-102010636, ~$6.40) |
| 1 | Seeed [RS485 expansion board for XIAO](https://wiki.seeedstudio.com/XIAO-RS485-Expansion-Board/), V1.2 |
| 1 | 6-wire RJ12 cord with one plug cut off; three wires go in the screw terminals ([wiring.md](wiring.md#rs-485-from-a-xiao-esp32-c6)) |

Power it from the sign's pin 6 with a fourth wire and nothing else to buy ([esphome.md](esphome.md#power-from-the-sign)), or from a USB supply.

## The RS-232 build

Everything here plugs into a breadboard first and moves to perfboard later ([perfboard.md](perfboard.md)). No DB9 anywhere: a 6-wire RJ12 cord plugs into a SparkFun breakout, which brings the jack's pins out on a 0.1" row.

| Qty per sign | Part | Mouser # | ~Each |
|---|---|---|---|
| 1 | Seeed XIAO ESP32-C6 (pre-soldered headers for breadboarding; the 3-pack without headers, 713-102010574, for soldered builds) | 713-102010636 | $6.40 |
| 1 | Adafruit RS232 Pal (MAX3232E) | 485-5987 | $3.95 |
| ½ | SparkFun RJ11 breakout (2 boards per pack) | 474-BOB-14021 | $2.75 |
| 1 | SparkFun RJ11 6-pin jack, through-hole (for the breakout) | 474-PRT-00132 | $1.75 |
| 1 | Break-away male headers, 0.1" (the breakout has none) | 474-PRT-00116 | $1.75 / 40 |
| 1 | 1000 µF 16 V radial electrolytic, 0.2" lead spacing (only to power the ESP32 from the sign) | any, e.g. Panasonic EEU-FR1C102 | <$1 |
| 1 | 6-wire, **straight-through** RJ12 cord, 1–3 ft ([wiring.md](wiring.md#the-cord)) | | $2–4 |

Plus perfboard and wire for a permanent build, and a 5 V USB supply if you don't power it from the sign.

The Pal and the breakout need a little soldering (header pins, and the jack onto the breakout) before they go in a breadboard.

## Alternatives

### ESP32 board

| | Seeed **XIAO ESP32-C6** | Espressif **ESP32-C6-DevKitC-1** | Adafruit **ESP32-C6 Feather** |
|---|---|---|---|
| Price | **~$5** | ~$10 | ~$15 |
| Size | **21 × 17.8 mm** | Full-size devkit | Feather (~51 × 23 mm) |
| Antenna | Onboard **plus a U.FL connector** | PCB antenna only | Onboard |
| Verdict | ✅ Smallest and cheapest; the external antenna helps if it ends up inside the metal sign | 🟡 Roomy bench board, too big to mount | ❌ Pays for battery features you won't use |

Any ESP32 with a spare UART works (ESP32-WROOM DevKit, ESP32-C3 SuperMini…). Avoid the ESP8266: it has only one usable UART.

### RS-232 level shifter

It must be a **MAX3232** (or SP3232), which runs at 3.3 V. A MAX232 needs 5 V logic.

| | Adafruit **RS232 Pal** | SparkFun **Transceiver Breakout** (BOB-11189) | Generic **mini MAX3232** module |
|---|---|---|---|
| Price | ~$4 | ~$7 | <$1 each in packs |
| Chip | Genuine MAX3232E, ±15 kV ESD | SP3232 | Probably a clone |
| Verdict | ✅ Known good, documented, about the size of the XIAO | 🟡 Pricier, often backordered | ✅ Fine at 9600 baud, and cheap for several signs |

Boards with a DB9 connector work too, but the usual DB9-female to RJ12 adapter is also female, and the two need a **male-to-male null-modem adapter** (pins 2 and 3 crossed), not a plain gender changer. Skipping DB9 is simpler.

### RJ12 connection

PCB modular jacks have pins on a staggered grid that doesn't fit 0.1" perfboard, so bare jacks only suit a custom PCB.

| Option | Good for |
|---|---|
| **SparkFun RJ11 breakout + jack** (above) | Breadboard and perfboard |
| Screw-terminal RJ12 breakout (6P6C) | Breadboarding with no soldering; bulky |
| RJ12 jack with wire leads attached (pick a **6-wire** variant) | Mounting the jack in an enclosure wall; map the colors with a meter |
| A 6-wire cord cut in half, three wires soldered to the level shifter | The smallest dongle. Needs strain relief (zip tie or hot glue) |
| A bare 6P6C PCB jack (e.g. TE 5555140-1) | A custom PCB |

## Power

| Part | Typical | Peak |
|---|---|---|
| ESP32-C6 on Wi-Fi | ~30–100 mA | ~300 mA in brief transmit bursts |
| MAX3232 | ~1 mA | a few mA |

Where the 5 V can come from:

1. **A USB wall adapter** (500 mA or more). Always works, but it's an extra cable per sign.
2. **The sign's RJ12 pin 6** (+5 V, fused, 200 mA). One cable per sign. The RS-232 build uses a 1000 µF capacitor for the bursts; Seeed's RS485 board has worked without one. See [esphome.md](esphome.md#power-from-the-sign).
3. **The sign's internal 5 V supply.** Plenty of current, but you have to open the sign (mains inside: unplug it first), find the right rail and add an inline fuse.

## Form factors

| | External dongle, USB power | External dongle, pin-6 power | Inside the sign | Custom PCB |
|---|---|---|---|---|
| Build | Perfboard in a small box on the back, plugged into the jack | Same, no wall adapter | Powered from the sign's supply; antenna out through the plastic end cap | XIAO sockets + SP3232E + screw terminal ([hardware/](../hardware/)) |
| Cables | Power + RJ12 | **RJ12 only** | **None extra** | **One cord**, cut and wired into the terminal |
| Opens the sign? | No | No | **Yes** | — |
| Risk | Lowest | Brownouts under Wi-Fi peaks (none seen on a 220C) | Mains safety | Design time |

A more advanced internal option is to tap the sign's own logic-level serial signals, before its RS-232 chip, and skip the MAX3232 entirely. Those are likely 5 V logic, so the ESP32's input would need a resistor divider. Nobody has traced a 220C's board for this yet.
