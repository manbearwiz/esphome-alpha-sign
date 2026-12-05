# Custom PCB

A 40.5 × 22 mm board to replace the [perfboard build](../docs/perfboard.md). [JLCPCB](https://jlcpcb.com/) makes it and solders every surface-mount part; you solder a 4-way terminal and two sockets, then plug in the XIAO.

![Top of the board](images/board-top.png)

**Status:** rev 0.3, designed and checked, **not yet made or tested**.

- **Schematic:** KiCad's electrical rules check is clean, and the netlist matches the intended circuit net for net.
- **Layout:** KiCad's design rules check is clean with every check turned on: no clearance problems, no unconnected pads, and no differences from the schematic.

[esphome-alpha-sign.pdf](esphome-alpha-sign.pdf) shows the schematic without KiCad. To edit either one, open `esphome-alpha-sign.kicad_pro` in [KiCad](https://www.kicad.org/) 10.

## The circuit

The same circuit as the perfboard, with a bare level-shifter chip in place of the RS232 Pal module, a terminal in place of the RJ12 jack, and two activity LEDs:

- **U1**, an SP3232E (a MAX3232 equivalent with ±15 kV ESD protection), converts between the XIAO's 3.3 V UART and RS-232. C1 to C4 are its charge-pump capacitors and C5 decouples its supply. It uses the chip's second channel, which has its 3.3 V pins on one side and its RS-232 pins on the other; the unused first channel's input is tied to ground.
- **U2**, the XIAO ESP32-C6, plugs into two 1×7 sockets. D6 is TX and D7 is RX, as in [wiring.md](../docs/wiring.md#from-an-esp32-or-a-raspberry-pis-gpio-uart).
- **J1**, a 4-way pluggable terminal. Top to bottom: **5V** in, **TX** (RS-232 out), **RX** (RS-232 in), **GND**.
- **D1**, a Schottky diode, connects the terminal's 5V to the XIAO's 5V pin.
- **C6**, 1000 µF, covers the XIAO's Wi-Fi bursts, as on the perfboard.
- **D2 and D3**, red LEDs with 1 kΩ resistors, flicker while the XIAO sends (TX) and while the device answers (RX). Each draws about 1.5 mA while lit.

### Wiring the terminal

The plug half of the terminal pulls off the board, so you can wire it in your hand. TX is the board's output, so it goes to the device's receive pin.

| Terminal | Alpha sign (RJ12 pin) | DB9 on a PC-style port |
|---|---|---|
| 5V | 6 (optional) | — (power the XIAO over USB) |
| TX | 3 (sign RXD) | 2 (RXD) |
| RX | 4 (sign TXD) | 3 (TXD) |
| GND | 1 | 5 |

For an Alpha sign, cut one plug off a 6-wire RJ12 cord ([wiring.md](../docs/wiring.md#the-cord) has the pinout). Wire colors aren't standard, so with the cord unplugged, use a meter's continuity beep between each contact of the remaining plug and the cut wires, and note which wire goes to pins 1, 3, 4 and 6. Cut back the other two.

If a device doesn't answer, swap the TX and RX wires. RS-232 outputs are current-limited, so getting them backwards does no harm. Some DB9 devices (modem-style ones) have pins 2 and 3 the other way round.

On the board, **5V** and **GND** are printed beside the top and bottom pins, **5V TX RX GND** under the terminal, and each pin's name on the bottom.

### USB and the 5V terminal at the same time

On the perfboard the XIAO's 5V pin connects straight to the sign, so USB and the sign feed each other. D1 fixes that on this board:

- **USB can't feed the terminal.** The diode blocks that direction.
- **The sign won't feed the computer.** Measured on a 220C, the sign supplies 4.95 V and the XIAO's USB 5V pin sits at 5.2 V. After D1's drop of about 0.3 to 0.4 V, the sign side is at about 4.6 V, well below USB, so no current flows that way.

So this board can be flashed over USB with the sign connected. About 4.6 V is plenty for the XIAO's 3.3 V regulator. D1 also stops reversed 5V and GND wires from powering the board backwards.

For a device that doesn't supply 5 V, leave the 5V terminal empty and power the XIAO over USB.

### Test point

TP1 is the XIAO's 5V, after D1. It sits under the XIAO, by the USB end, so measure it with the XIAO unplugged. Expect about 4.6 V from the sign alone. The terminal's screws are the other probe points.

## The layout

- **Left:** the terminal, opening out of the left edge.
- **Middle:** D1 at the top, C6, and the two LEDs at the bottom, where you can see them beside the XIAO.
- **Right:** the XIAO, with its USB connector at the top edge. U1, C1 to C5 and TP1 sit under it, between its two sockets; they're well under the sockets' 8.5 mm height. There's no copper pour at the XIAO's far end, to keep its antenna clear.
- **Layers:** two, both poured with ground. The bottom layer carries only two traces, 3.3 V to the LED resistors and TX, so its ground plane stays almost whole.
- **No mounting holes,** to keep it small.

![Bottom of the board](images/board-bottom.png)

## Parts

**JLC assembles these** (top side, from [jlc/jlc-bom.csv](jlc/jlc-bom.csv)):

| Ref | Part | LCSC | JLC type |
|---|---|---|---|
| U1 | SP3232EEY-L/TR, TSSOP-16 | C13482 | Basic |
| C1–C5 | 100 nF X7R 0805 | C49678 | Basic |
| C6 | 1000 µF 16 V electrolytic, 10 × 10 mm SMD (Lelon RVT1C102M1010) | C3359 | Extended |
| D1 | SS34 Schottky, SMA | C8678 | Basic |
| D2, D3 | Red LED, 0805 | C84256 | Basic |
| R1, R2 | 1 kΩ 0805 | C17513 | Basic |

JLC has no Basic electrolytic capacitors at any value, so C6 is the one Extended part and adds a small one-time loading fee.

**You solder these** (all through-hole on a 2.54 mm or larger pitch):

| Ref | Part | Example part number |
|---|---|---|
| J1 | 4-way pluggable terminal, 3.81 mm pitch, right angle: a header and its plug | Phoenix Contact 1803293 (header) and 1803594 (plug) |
| U2 sockets | Two 1×7 female headers, 2.54 mm | Sullins PPTC071LFBN-RC, or any 1×7 2.54 mm female header |
| U2 | Seeed XIAO ESP32-C6 with pin headers | |

Generic 3.81 mm pluggable terminals (often sold as 15EDG or KF2EDG) use the same pin spacing as the Phoenix part. Check that their pins fit the board's 1.2 mm holes.

## Ordering from JLCPCB

Everything JLC needs is in [jlc/](jlc/):

1. Upload [esphome-alpha-sign-gerbers.zip](jlc/esphome-alpha-sign-gerbers.zip). The defaults are fine: 2 layers, 1.6 mm, any color, lead-free HASL.
2. Turn on **PCB Assembly**, top side, and upload [jlc-bom.csv](jlc/jlc-bom.csv) and [jlc-cpl.csv](jlc/jlc-cpl.csv).
3. **Check the placement preview.** JLC sometimes draws a part rotated differently from KiCad. Check the parts that have a direction, and rotate them in the preview if needed:
   - **U1:** its pin 1 dot should be at the upper right, nearest C1.
   - **D1:** its stripe (the cathode) should face right, toward the XIAO.
   - **C6:** its marked side (−) should face down, toward the LEDs.
   - **D2, D3:** their cathode marks should face right, toward the XIAO.
4. Order your through-hole parts (above) from any distributor.

The capacitors C1 to C5 and the resistors don't care which way round they go.

If you change the board, regenerate the files from KiCad: File → Fabrication Outputs, or a plugin such as *JLCPCB Tools* or *Fabrication Toolkit* from KiCad's Plugin and Content Manager.

## Bringing up a new board

1. **Solder** the terminal header and the two sockets. Seat the sockets straight; plugging the XIAO in while you solder them helps.
2. **Before plugging anything in,** check with a meter on continuity that the terminal's 5V and GND screws don't beep, and that TP1 doesn't beep to GND.
3. **With no XIAO in the sockets,** wire the plug ([above](#wiring-the-terminal)), plug it in, and power the sign. The terminal should read about 5 V between 5V and GND, and TP1 about 4.6 V against GND. If the terminal reads nothing, check the cord.
4. Unplug the sign from the wall. Plug the XIAO into the sockets, with its USB connector at the edge marked **USB**. Flash it over USB as in [esphome.md](../docs/esphome.md#install).
5. Power the sign: the device should come online in Home Assistant with Sign online on. The TX LED flickers when the XIAO sends; the RX LED flickers when the sign answers.
6. If TX flickers but RX never does, swap the TX and RX wires at the terminal.

## Revisions

- **0.3:** a pluggable terminal in place of the RJ12 jack, TX and RX activity LEDs, and every surface-mount part (including a surface-mount C6) placed by JLC. U1 moves to a TSSOP package, a Basic part at JLC. 40.5 × 22 mm.
- **0.2:** U1 under the XIAO, no swap jumpers or mounting holes. 48 × 22 mm. Never made.
- **0.1:** the first layout, with an RJ12 jack and TX/RX swap jumpers. 66 × 28 mm. Never made.

## Files

| File | What |
|---|---|
| `esphome-alpha-sign.kicad_pro`, `.kicad_sch`, `.kicad_pcb` | The KiCad project, schematic and board |
| `esphome-alpha-sign.kicad_sym` | Project symbol library (the XIAO) |
| `esphome-alpha-sign.pretty/` | Project footprint: the socketed XIAO |
| `sym-lib-table`, `fp-lib-table` | Point KiCad at the two project libraries |
| `esphome-alpha-sign.pdf` | The schematic as a PDF |
| `jlc/` | Gerbers and drill file, BOM and placement file for JLCPCB |
| `images/` | 3D renders of the board |

Every part except the XIAO uses KiCad's standard libraries. Part numbers are in each part's `LCSC` and `MPN` fields.
