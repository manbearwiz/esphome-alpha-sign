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

Use either RS-232 or RS-485, not both. The sign speaks the same protocol on each:

| | RS-232 | RS-485 |
|---|---|---|
| Sign pins | 1, 3, 4 | 1, 2, 5 |
| ESP32 needs | A MAX3232 level shifter | An RS-485 transceiver, such as [Seeed's board for XIAO](#rs-485-from-a-xiao-esp32-c6) |
| Cable length (from the [manual](vendor/Networking.Alpha.Signs.pn.97000112.pdf)) | Up to 50 ft | Up to 4000 ft |
| Tested on a 220C | Yes | Yes |

The 220C detects which one is in use, so there's nothing to set. Some other models have an RS232/RS485 jumper inside or separate jacks: see appendices D and E of the [networking manual](vendor/Networking.Alpha.Signs.pn.97000112.pdf). **Unplug the sign from the wall before opening it.**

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

This is the RS-232 wiring. For RS-485, see [below](#rs-485-from-a-xiao-esp32-c6).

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

## RS-485 from a XIAO ESP32-C6

Tested with a Seeed XIAO ESP32-C6 plugged into Seeed's [RS485 expansion board for XIAO](https://wiki.seeedstudio.com/XIAO-RS485-Expansion-Board/), **V1.2**. Its screw terminals take the cord's wires directly:

| RS485 board | Sign RJ12 |
|---|---|
| A | pin 2 (RS-485 +) |
| B | pin 5 (RS-485 −) |
| GND | pin 1 (GND) |

- **Pin 6 (+5 V):** to power the XIAO from the sign, wire it to the board's **5V** terminal with the 5V switch on **IN** ([esphome.md](esphome.md#power-from-the-sign)). To power it over USB, insulate pin 6 and leave the 5V terminal empty.
- **Check pin numbers with a meter**, as for RS-232. The sign maker's own cords don't agree on colors.
- **120R switch:** NC (off) worked on a short cord. For a long cable, turn it on: the manual calls for termination at both ends of the line.
- **UART pins:** D4 (GPIO22) is TX and D5 (GPIO23) is RX. The board uses D4 and D5, not the D6 and D7 of the RS-232 build.
- **Direction:** V1.2 switches between sending and receiving by itself, so no direction pin is needed.
- **No reply?** Try swapping A and B. Makers label them differently, and it does no harm.

In your ESPHome device, list the `xiao-c6-rs485.yaml` build ([esphome.md](esphome.md#install)).

**Use one controller per sign.** RS-485 lets signs share a cable, but this project doesn't use that: everything goes to address `00`, which every sign obeys.
