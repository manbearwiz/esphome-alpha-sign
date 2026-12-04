# Phase C hardware options

Parts vetted on 2026-11-26 from their product pages. Prices are single-unit USD at that time, before shipping and tax. "Unverified" means the page blocked automated reading, so check it yourself.

The job is small: the sign talks **RS-232 at 9600 baud** on its RJ12 jack (pin 1 GND, 3 sign RXD, 4 sign TXD, 6 +5V 200 mA). So we need an ESP32 with one spare UART, an RS-232 level shifter, a way to reach the jack, and 5V.

## ESP32 board

| | Seeed **XIAO ESP32-C6** | Espressif **ESP32-C6-DevKitC-1-N8** (Adafruit 5672) | Adafruit **ESP32-C6 Feather** (DigiKey 5933) |
|---|---|---|---|
| Price | **$5.20** | $9.95 | $14.95 |
| Size | **21 × 17.8 mm** | Full-size devkit (several times larger) | Feather (~51 × 23 mm) |
| Antenna | Onboard **plus a U.FL connector for an external antenna** | PCB antenna only | Not stated |
| Radios | Wi-Fi 6, BLE 5, Thread/Zigbee | Same | Same |
| Flash | 4 MB | 8 MB | Not stated |
| Power in | USB-C 5V, battery pads + charger | USB-C ×2, 5V pin, 3V3 pin | Not stated (Feathers have a LiPo charger) |
| Notes | Single-sided, made to be soldered onto a carrier board; 0.1" header pins fit perfboard | Espressif's reference board. Adafruit's "ESP-IDF only" warning is fine, since ESPHome uses ESP-IDF on the C6. | Battery and STEMMA features we don't need |
| Verdict | ✅ **Pick this.** Smallest and cheapest, and the external-antenna option matters if it ends up inside the metal sign. | 🟡 Fine as a roomy bench board; too big for the end game | ❌ Pays for features we won't use |

Seeed's power figures (typical): modem-sleep 30 mA, light-sleep 3.1 mA. Using the U.FL antenna requires flipping the board's RF switch in config; Seeed's wiki documents the GPIOs, so check it when we get there.

## RS-232 level shifter

| | Adafruit **RS232 Pal** (5987) | SparkFun **Transceiver Breakout** (BOB-11189) | AliExpress **mini MAX3232** module |
|---|---|---|---|
| Price | $3.95 ($3.56 at 10+) | $7.26 | **$0.78** each (packs of 1–100) |
| Chip | Genuine **MAX3232E**, ±15 kV ESD | MAX3232 per the title, but the linked datasheet is for the SP3232 (an equivalent) | "MAX3232" (likely a clone) |
| Voltage | 3–5.5 V ✅ | 3–5.5 V ✅ | 3–5 V ✅ |
| Size | 20.4 × 17.8 mm | Not stated | Tiny, pads on both edges |
| Connectors | Header included, no DB9 ✅ | Headers sold separately | Solder pads, no DB9 ✅ |
| Stock | In stock | Backordered | 240 sold, 11 reviews (5.0) |
| Verdict | ✅ **Prototype with this.** Known-good chip, documented, about the same size as the XIAO. | ❌ Most expensive and backordered | ✅ **Fine for rollout.** Clone chips are a risk at high speeds, but 9600 baud is trivial. Buy a 5- or 10-pack. |

**Also considered: Seeed RS-232 To TTL Converter (MAX3232IDR), $3.90.** Its datasheet shows a **female DB9** and a 4-pin header (RX, TX, VCC, GND). It can reuse the existing DB9-to-RJ12 adapter, but that adapter is female too and presents the sign as a "device" (it receives on DB9 pin 3). Female-DB9 converter boards are conventionally wired the same way (transmit on pin 2), so connecting the two needs a **male-to-male null-modem adapter**, which crosses pins 2 and 3. A plain gender changer won't work. Seeed doesn't publish the DB9 pinout; to confirm it, power the module and measure pins 2 and 3 against pin 5. The transmit output idles at about −5 to −6 V; the receive input reads near 0 V.

## RJ12 connection

Key fact: PCB modular jacks have pins on a fine staggered grid, not 0.1" spacing, so **bare jacks only suit a custom PCB**, not perfboard.

| | Same Sky **CRJ024-1-TH** (Mouser) | TE **5555140-1** (DigiKey) | Cermant breakout (Amazon) | AliExpress **jack with wire leads** | AliExpress **ARYAR FL-57** screw-terminal breakout |
|---|---|---|---|---|---|
| What | Bare PCB jack | Bare PCB jack, **6P6C**, right-angle, shielded, through-hole | Breakout/coupler | Jack with 15 cm leads already attached | **6P6C** jack on screw terminals (3.81 mm), with or without mounting holes |
| Price | Unverified | $2.35 ($2.00 at 10+) | Unverified | **$1.09 for 5** (new-shopper price) | $1.09 deal (1 per customer), normally **$5.41** |
| Watch out | Confirm it's 6P6C | Custom PCB only | Confirm 6P6C, not 4-wire | **Pick variant `623K 6x150mm`**. The others are 4- or 8-wire. Map wire colors with a meter. | Bulky |
| Verdict | ❓ Skip unless doing a PCB | ✅ For a custom PCB later | ❓ Check it yourself | ✅ **Good for hand-built units:** mount the jack in the enclosure wall | ✅ **Good for breadboarding** (no soldering) |

**Alternative: no jack at all.** Cut a straight 6-wire RJ12 cord in half and solder the three wires you need straight to the level shifter. The dongle then plugs directly into the sign. It's the cheapest and most compact option, but it needs strain relief (zip tie or hot glue).

## Power budget

| Part | Typical | Peak |
|---|---|---|
| ESP32-C6 on Wi-Fi | ~30 mA (modem-sleep) to ~100 mA (active) | **~300+ mA** for brief transmit bursts |
| MAX3232 | ~1 mA | a few mA |
| **Total** | **≈ 0.5 W** | **≈ 1.5–2 W bursts** |

Any 5V USB supply of 500 mA or more covers it with margin.

## Where the power can come from

1. **USB-C wall adapter** (known good). The downside is an extra plug and cable per sign.
2. **The sign's RJ12 pin 6 (+5V, fused, 200 mA max).** Adaptive designed it to power their own Ethernet adapter mounted on the back of the sign. The ESP32's average draw fits, but its Wi-Fi peaks don't. It might work with a 470–1000 µF capacitor across the 5V line, ESPHome `wifi: power_save_mode: light` and a lower `output_power`. **Unproven, so measure first.** The payoff is one cable per sign.
3. **The sign's internal power supply** (inside the end box with the power inlet). It surely has amps to spare on 5V, so it can power the ESP32 easily. This needs the sign opened (mains voltage inside: unplug first) and the right rail identified, with an inline fuse.

## End-game form factors

| | A. External dongle, USB power | B. External dongle, powered from pin 6 | C. Internal install | D. Custom PCB |
|---|---|---|---|---|
| Build | XIAO + shifter on perfboard, in a small box on the back, plugged into the RJ12 jack | Same, no wall adapter | Inside the sign, powered from its supply, wired to the jack or the internal RS-232 header the manual mentions; antenna out through the plastic end cap | Small board: XIAO footprint + SP/MAX3232 + jack, for A, B or C |
| Per sign | ~$10–15 | ~$10–15 | ~$10–15 | ~$5–10 at 5–10 boards (plus one-time setup) |
| Cables | Power + RJ12 | **RJ12 only** | **None extra** | — |
| Opens the sign? | No | No | **Yes** | — |
| Risk | Lowest | Brownouts under Wi-Fi peaks | Mains safety; work once per sign | PCB design time |
| When | **First build** | Test once A works | If the dongles bug you | At ~5+ signs |

An advanced variant of C: tap the sign's own logic-level serial signals (before its RS-232 chip) and drop the MAX3232 entirely. Those are likely 5V logic, so the ESP32's input would need a resistor divider. It needs one sign's board photographed and traced, but every 220C should then be the same.

## Chosen bench build (2026-11-26, one Mouser order)

No DB9 anywhere: the 6-wire RJ12 cord plugs into a SparkFun RJ11 breakout, which brings all 6 jack pins out to a labeled 0.1" row. That fits a breadboard now and perfboard later, which avoids the fine-pitch-jack problem above.

| Qty | Mouser # | Part | Each | For |
|---|---|---|---|---|
| 1 | 713-102010636 | Seeed XIAO ESP32-C6, pre-soldered headers | $6.38 | Breadboard |
| 1 | 713-102010574 | Seeed XIAO ESP32-C6, 3-pack, no headers | $15.87 | Soldered builds |
| 2 | 485-5987 | Adafruit RS232 Pal (MAX3232E), loose header | $3.95 | One each |
| 1 | 474-BOB-14021 | SparkFun RJ11 Breakout (2 boards per pack) | $2.75 | One each |
| 2 | 474-PRT-00132 | SparkFun RJ11 6-pin jack, through-hole | $1.75 | One per breakout board |
| 1–2 | 474-PRT-00116 | SparkFun break-away male headers, 40-pin, 0.1" | ~$1.75 | The RJ11 breakout (no header included) |
| 2 | Any 1000 µF 16 V radial electrolytic (e.g. Panasonic EEU-FR1C102) | | <$1 | Later pin-6 power test only |

About $40 in parts, plus about $5 estimated tariff and $8.49 shipping. The Pal and the breakout need a few minutes of soldering (header pins, and the jack onto the board) before they go in a breadboard. Bring your own breadboard, jumpers and perfboard. The existing 6-wire straight-through cord is enough for the bench.

Wiring (Pal labels: LV side = 3.3 V logic, HV side = RS-232):

| From | To |
|---|---|
| XIAO 3V3 / GND | Pal VIN / GND |
| XIAO D6 (TX, GPIO16) | Pal LV T1 |
| XIAO D7 (RX, GPIO17) | Pal LV R1 |
| Pal HV T1 (RS-232 out) | Breakout pin 3 (sign RXD) |
| Pal HV R1 (RS-232 in) | Breakout pin 4 (sign TXD) |
| Pal GND | Breakout pin 1 (GND) |
| Breakout pins 2, 5, 6 | Not connected for now (6 is +5V) |

Before wiring, check the numbering: with the cord plugged into the sign and the sign on, the breakout pin that reads +5 V against pin 1 must be pin 6. If it's the other end of the row, the numbering is mirrored, so swap 1↔6, 2↔5 and 3↔4.

Dropped from the first cart: SparkFun MAX3232 (BOB-11189) and Grove RS232 (both duplicate the Pal), the ESP32-C6-DevKitM-1 (duplicates the pre-soldered XIAO), and the null-modem adapter (no DB9 needed).

## Recommended first order (one sign + spares)

| Qty | Part | ~Cost |
|---|---|---|
| 2 | Seeed XIAO ESP32-C6 (one is the bench unit) | $10.40 |
| 1 | Adafruit RS232 Pal | $3.95 |
| 1 pack | AliExpress mini MAX3232 (5 pcs) | ~$4 |
| 1 | AliExpress ARYAR FL-57 RJ12 screw-terminal breakout | $1.09–5.41 |
| 1 lot | AliExpress jack with leads, variant `623K 6x150mm` (5 pcs) | ~$1–2 |
| 1 | 2.4 GHz U.FL antenna (only if it's going inside the sign or far from the router) | ~$3 |
| 1 | USB-C 5V power supply + cable | ~$5 |
| 2 | 470–1000 µF 10V+ electrolytic capacitors (for the pin-6 power test) | ~$1 |
| 1 | USB-C inline power meter (to measure real current draw) | ~$10–15 |
| — | Breadboard, jumper wires, perfboard, small project box | ~$10 |
