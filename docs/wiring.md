# Wiring

## The sign's jack

The sign's data jack is a 6-pin modular (RJ12, 6P6C) socket. It carries RS-485, RS-232 and a small 5 V supply.

| Pin | Signal | Usual cord color |
|---|---|---|
| 1 | GND | Blue |
| 2 | RS-485 + | Yellow |
| 3 | Sign RXD (RS-232 data **into** the sign) | Green |
| 4 | Sign TXD (RS-232 data **out of** the sign) | Red |
| 5 | RS-485 − | Black |
| 6 | +5 V, fused, 200 mA max | White |

To count pins on a plug, hold it with the clip facing you and the cable hanging down: pin 1 is on the **right** and pin 6 on the left.

## RS-485 or RS-232?

**Use RS-485 for a new controller.** Seeed's ready-made board takes three wires in screw terminals, with nothing to solder. In Home Assistant, the sign works the same either way.

RS-232 still makes sense if:

- you're [testing a sign from a PC](#rs-232-from-a-pc), where USB-to-RS-232 adapters are common
- you already have a MAX3232 level shifter, or want to use the [custom PCB](../hardware/)
- your sign's jack only does RS-232

| | RS-485 | RS-232 |
|---|---|---|
| Sign pins | 1, 2, 5 | 1, 3, 4 |
| An ESP32 needs | An RS-485 transceiver, such as Seeed's board for XIAO | A MAX3232 level shifter |
| Longest cable (from the [manual](vendor/Networking.Alpha.Signs.pn.97000112.pdf)) | 4000 ft | 50 ft |

Both work on a 220C, which detects the one in use, so there's nothing to set. Some other models have an RS232/RS485 jumper inside or separate jacks: see appendices D and E of the [networking manual](vendor/Networking.Alpha.Signs.pn.97000112.pdf). **Unplug the sign from the wall before opening it.** Connect only one of the two at a time.

## The cord

Use a cord with **6 wires**: look for 6 contacts in the plug with 6 wires behind them. A 4-wire RJ11 phone cord leaves out pin 1 (ground) and won't work.

- **If you cut one plug off** (the RS-485 build), any 6-wire cord will do. Only the plug that's left matters.
- **If you use both plugs,** the cord must be **straight-through**. Hold the plugs side by side with the clips facing the same way: the colors should be in the same order. Most phone cords are reversed.

**Check the wires with a meter,** because colors vary, even between the sign maker's own cords. With the cord unplugged, use the continuity beep between each contact of the plug and each wire.

## RS-485 from a XIAO ESP32-C6

This is the recommended build: a Seeed XIAO ESP32-C6 plugged into Seeed's [RS485 board for XIAO](https://wiki.seeedstudio.com/XIAO-RS485-Expansion-Board/), **V1.2**. [Flash the XIAO over USB](esphome.md#install) before you connect it to the sign.

1. **Unplug the sign from the wall.**
2. Cut one plug off the cord, strip the wires and twist the ends tight, so no loose strand can touch the next screw.
3. Connect three wires to the board. With the XIAO's USB connector at the top, these are the screws on the right:

   | Screw | Sign pin | Usual color |
   |---|---|---|
   | **A** (top) | 2, RS-485 + | Yellow |
   | **B** (middle) | 5, RS-485 − | Black |
   | **GND** (bottom) | 1, GND | Blue |

4. Choose where the power comes from:
   - **From the sign** (one cable): connect pin 6, usually white, to the **5V** screw, in the middle on the left. **Don't use the 12V screw below it.** There's more in [Power from the sign](esphome.md#power-from-the-sign).
   - **From USB:** leave the left-hand screws empty and insulate pin 6.
5. Insulate the wires you didn't use, each one separately. Pins 3 and 4 carry RS-232 voltages.
6. Set the board's two switches: **5V** to **IN**, and **120R** to **NC**.
7. Plug the cord into the sign, then plug the sign into the wall. **Sign online** turns on in Home Assistant within about a minute.

**If the sign doesn't answer:**

- Swap A and B. Makers label them differently, and a swap does no harm.
- Check that your device lists the `xiao-c6-rs485.yaml` [build](esphome.md#install). The RS-232 build uses other pins.
- Check the board's version. V1.2 switches between sending and receiving by itself. V1.1 and earlier need a direction pin, which this build doesn't set.

**Long cables:** the manual calls for a 120 Ω resistor at both ends of a long line, which is what the 120R switch adds. Only a short cord with the switch on NC has been tested here.

**Use one controller per sign.** RS-485 lets signs share a cable, but this project sends everything to address `00`, which every sign obeys.

## RS-232 from a PC

For the [bench tools](python.md). You need a USB-to-RS-232 adapter (not a TTL "USB-serial" board; RS-232 swings to ±5 V or more) and a DB9-female to RJ12 modular adapter, wired like this:

| Sign RJ12 pin | Signal | DB9 pin (PC side) |
|---|---|---|
| 1 | GND | 5 |
| 3 | Sign RXD | 3 (PC TXD) |
| 4 | Sign TXD | 2 (PC RXD) |
| 2, 5, 6 | RS-485 +, RS-485 −, +5 V | not connected (**insulate pin 6**) |

Also jumper DB9 pins 7↔8 and 6↔1↔4, so adapters that care about handshake lines are happy. The vendor's diagram is in [vendor/db9f-rj-12-pinout.png](vendor/db9f-rj-12-pinout.png).

The modular adapters ship with loose pins you push into the DB9 holes. Check each RJ pin to its DB9 pin with a meter, because the wire colors inside vary.

**Adapter chips:** FTDI, CH340 and CP2102 adapters work everywhere. Older Prolific PL2303TA adapters are refused by Windows 11's driver; [python.md](python.md#prolific-pl2303ta-adapters-on-windows-11) has a workaround.

## RS-232 from an ESP32 or Raspberry Pi

A microcontroller's UART is 3.3 V logic, so it needs a level shifter in between. Use a **MAX3232** (works at 3.3 V), not a MAX232 (5 V only). The tested build uses a Seeed XIAO ESP32-C6, an Adafruit RS232 Pal and a SparkFun RJ11 breakout:

| From | To |
|---|---|
| XIAO 3V3 / GND | Pal Vin / GND |
| XIAO D6 (TX) | Pal LV T1 |
| XIAO D7 (RX) | Pal LV R1 |
| Pal HV T1 (RS-232 out) | RJ12 pin 3 (sign RXD) |
| Pal HV R1 (RS-232 in) | RJ12 pin 4 (sign TXD) |
| Pal GND | RJ12 pin 1 (GND) |
| RJ12 pin 6 | XIAO 5V, only when [powering from the sign](esphome.md#power-from-the-sign), which needs a capacitor on this build |

Leave Pal V+, V− and both T2/R2 unconnected, and RJ12 pins 2 and 5.

On the SparkFun breakout, pin 6 is the end next to the "Y" label, and pin 1 is next to "B", toward the mounting holes. Confirm with a meter before wiring: with the cord plugged into the sign and the sign on, pin 6 reads +5 V against pin 1.

In your ESPHome device, list the `xiao-c6-rs232.yaml` [build](esphome.md#install). For a permanent soldered version, see [perfboard.md](perfboard.md).

**Raspberry Pi:** its GPIO UART (pins 8 and 10, `/dev/serial0`) goes to a MAX3232 module the same way, but a USB-to-RS-232 adapter is simpler.
