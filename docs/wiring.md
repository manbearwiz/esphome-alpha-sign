# Wiring

## The sign's RJ12 jack

The sign's data jack is a 6-pin modular (RJ12, 6P6C) socket. It carries RS-232, RS-485 and a small 5 V supply.

| Pin | Signal | Usual cord color |
|---|---|---|
| 1 | GND | Blue |
| 2 | RS-485 + | Yellow |
| 3 | Sign RXD (data **into** the sign) | Green |
| 4 | Sign TXD (data **out of** the sign) | Red |
| 5 | RS-485 − | Black |
| 6 | +5 V, fused, 200 mA max | White |

Cord colors vary, so check with a meter. With the sign on, pin 6 reads +5 V against pin 1.

Everything here uses RS-232: pins 1, 3 and 4. RS-485 (pins 2 and 5) is for chaining several signs and hasn't been tested.

## The cord

Use a **6-wire, straight-through** RJ12 cord:

- **6 wires:** look at the plug: 6 contacts with 6 wires behind them. A 4-wire RJ11 phone cord leaves out pin 1 (ground) and won't work.
- **Straight-through, not reversed:** hold both plugs side by side with the clips facing the same way. The wire colors should be in the same order. Most phone cords are reversed.

## From a PC (USB-serial adapter)

You need a USB-to-RS-232 adapter (not a TTL "USB-serial" board; RS-232 swings to ±5 V or more) and a DB9-female to RJ12 modular adapter, wired like this:

| Sign RJ12 pin | Signal | DB9 pin (PC side) |
|---|---|---|
| 1 | GND | 5 |
| 3 | Sign RXD | 3 (PC TXD) |
| 4 | Sign TXD | 2 (PC RXD) |
| 2, 5, 6 | RS-485 +, RS-485 −, +5 V | not connected (**insulate pin 6**) |

Also jumper DB9 pins 7↔8 and 6↔1↔4, so adapters that care about handshake lines are happy. The vendor's diagram is in [vendor/db9f-rj-12-pinout.png](vendor/db9f-rj-12-pinout.png).

The modular adapters ship with loose pins you push into the DB9 holes. Check each RJ pin to its DB9 pin with a meter, because the wire colors inside vary.

**Adapter chips:** FTDI, CH340 and CP2102 adapters work everywhere. Older Prolific PL2303TA adapters are refused by Windows 11's driver; [python.md](python.md#prolific-pl2303ta-adapters-on-windows-11) has a workaround.

## From an ESP32 (or a Raspberry Pi's GPIO UART)

A microcontroller's UART is 3.3 V logic, so it needs an RS-232 level shifter in between. Use a **MAX3232** (works at 3.3 V), not a MAX232 (5 V only). The tested build uses a Seeed XIAO ESP32-C6, an Adafruit RS232 Pal and a SparkFun RJ11 breakout:

| From | To |
|---|---|
| XIAO 3V3 / GND | Pal Vin / GND |
| XIAO D6 (GPIO16, TX) | Pal LV T1 |
| XIAO D7 (GPIO17, RX) | Pal LV R1 |
| Pal HV T1 (RS-232 out) | RJ12 pin 3 (sign RXD) |
| Pal HV R1 (RS-232 in) | RJ12 pin 4 (sign TXD) |
| Pal GND | RJ12 pin 1 (GND) |
| RJ12 pin 6 | XIAO 5V, only when powering from the sign ([esphome.md](esphome.md#power-from-the-sign)) |

Leave Pal V+, V− and both T2/R2 unconnected, and RJ12 pins 2 and 5.

On the SparkFun breakout, pin 6 is the end next to the "Y" label, and pin 1 is next to "B", toward the mounting holes. Confirm with a meter before wiring: with the cord plugged into the sign and the sign on, pin 6 reads +5 V against pin 1.

A Raspberry Pi works the same way: its GPIO UART (pins 8 and 10, `/dev/serial0`) goes to a MAX3232 module instead of the XIAO. A USB-RS-232 adapter on the Pi is simpler, though.

For a permanent soldered version, see [perfboard.md](perfboard.md).
