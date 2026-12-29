# Parts

What to buy for one [ESP32 controller](esphome.md). Prices are rough single-unit USD from late 2026.

## The RS-485 build (recommended)

About $15, with no soldering.

| Qty | Part | ~Each |
|---|---|---|
| 1 | Seeed XIAO ESP32-C6 with **pre-soldered headers** (Mouser 713-102010636) | $6.40 |
| 1 | Seeed [RS485 breakout board for XIAO](https://www.seeedstudio.com/RS485-Breakout-Board-for-XIAO-p-6306.html), **V1.2** (Seeed 113991354) | $5.90 |
| 1 | 6-wire RJ12 cord, 1–3 ft ([which kind](wiring.md#the-cord)). You cut one plug off. | $2–4 |

You also need a small screwdriver, wire strippers, electrical tape and a multimeter. The sign can power the controller, so you don't need a USB supply.

Next: [flash it](esphome.md#install), then [wire it up](wiring.md#rs-485-from-a-xiao-esp32-c6).

## The RS-232 build

This also comes to about $15, but takes some soldering. Choose it only if you [have a reason to](wiring.md#rs-485-or-rs-232).

Everything plugs into a breadboard first and can move to [perfboard](perfboard.md) later. A 6-wire RJ12 cord plugs into a SparkFun breakout, which brings the jack's pins out on a 0.1" row.

| Qty | Part | Mouser # | ~Each |
|---|---|---|---|
| 1 | Seeed XIAO ESP32-C6 (pre-soldered headers for breadboarding; the 3-pack without headers, 713-102010574, for soldered builds) | 713-102010636 | $6.40 |
| 1 | Adafruit RS232 Pal (MAX3232E) | 485-5987 | $3.95 |
| ½ | SparkFun RJ11 breakout (2 boards per pack) | 474-BOB-14021 | $2.75 |
| 1 | SparkFun RJ11 6-pin jack, through-hole (for the breakout) | 474-PRT-00132 | $1.75 |
| 1 | Break-away male headers, 0.1" (the breakout has none) | 474-PRT-00116 | $1.75 / 40 |
| 1 | 1000 µF 16 V radial electrolytic, 0.2" lead spacing (only to power the ESP32 from the sign) | any, e.g. Panasonic EEU-FR1C102 | <$1 |
| 1 | 6-wire, **straight-through** RJ12 cord, 1–3 ft ([which kind](wiring.md#the-cord)) | | $2–4 |

The Pal and the breakout need a little soldering (header pins, and the jack onto the breakout) before they go in a breadboard. A permanent build also needs perfboard and wire.

There's also a [custom PCB](../hardware/) for RS-232, designed but not yet made or tested.

### Other level shifters

It must be a **MAX3232** (or SP3232), which runs at 3.3 V. A MAX232 needs 5 V logic.

| | Adafruit **RS232 Pal** | SparkFun **Transceiver Breakout** (BOB-11189) | Generic **mini MAX3232** module |
|---|---|---|---|
| Price | ~$4 | ~$7 | <$1 each in packs |
| Chip | Genuine MAX3232E, ±15 kV ESD | SP3232 | Probably a clone |
| Verdict | ✅ Known good, documented, about the size of the XIAO | 🟡 Pricier, often backordered | ✅ Fine at 9600 baud, and cheap for several signs |

Boards with a DB9 connector work too, but the usual DB9-female to RJ12 adapter is also female, and the two need a **male-to-male null-modem adapter** (pins 2 and 3 crossed), not a plain gender changer. Skipping DB9 is simpler.

### Other ways to connect the jack

PCB modular jacks have pins on a staggered grid that doesn't fit 0.1" perfboard, so bare jacks only suit a custom PCB.

| Option | Good for |
|---|---|
| **SparkFun RJ11 breakout + jack** (above) | Breadboard and perfboard |
| Screw-terminal RJ12 breakout (6P6C) | Breadboarding with no soldering; bulky |
| RJ12 jack with wire leads attached (pick a **6-wire** variant) | Mounting the jack in an enclosure wall; map the colors with a meter |
| A 6-wire cord with one plug cut off, soldered to the level shifter | The smallest dongle. Needs strain relief (zip tie or hot glue) |

## Other ESP32 boards

The XIAO is the smallest and cheapest of the ones compared here, it fits Seeed's RS485 board, and its connector for an external antenna helps if it ends up inside the metal sign.

| | Seeed **XIAO ESP32-C6** | Espressif **ESP32-C6-DevKitC-1** | Adafruit **ESP32-C6 Feather** |
|---|---|---|---|
| Price | **~$6** | ~$10 | ~$15 |
| Size | **21 × 17.8 mm** | Full-size devkit | Feather (~51 × 23 mm) |
| Antenna | Onboard **plus a U.FL connector** | PCB antenna only | Onboard |
| Verdict | ✅ Use this one | 🟡 Roomy bench board, too big to mount | ❌ Pays for battery features you won't use |

Any ESP32 with a spare UART should work, with a [few lines of config](esphome.md#other-esp32-boards). Avoid the ESP8266, which has only one usable UART.

## Power

The ESP32-C6 uses about 30–100 mA on Wi-Fi, with brief bursts to about 300 mA. The 5 V can come from:

1. **The sign's RJ12 pin 6** (+5 V, fused, 200 mA). One cable per sign, and it works on both builds. See [Power from the sign](esphome.md#power-from-the-sign).
2. **A USB wall adapter** (500 mA or more). An extra cable per sign.
3. **The sign's internal 5 V supply.** Plenty of current, but you have to open the sign (mains inside: unplug it first), find the right rail and add an inline fuse. This hasn't been tried.
