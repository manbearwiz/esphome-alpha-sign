# Custom PCB (RS-232)

**Starting from scratch?** The [RS-485 build](../docs/wiring.md#rs-485-from-a-xiao-esp32-c6) uses a ready-made board that you can buy now. This one is for RS-232.

A 47 × 22 mm board to replace the [perfboard build](../docs/perfboard.md). [JLCPCB](https://jlcpcb.com/) makes it and solders every part on it, including the terminal and the XIAO's sockets. You plug in the XIAO and wire the terminal's plug.

![Top of the board](images/board-top.png)

**Status:** rev 0.4, designed and checked, **not yet made or tested**.

- **Schematic:** KiCad's electrical rules check is clean, and the netlist matches the intended circuit net for net.
- **Layout:** KiCad's design rules check is clean with every check turned on: no clearance problems, no unconnected pads, and no differences from the schematic.

[CI](../.github/workflows/hardware.yml) runs both checks on every change under `hardware/`.

[esphome-alpha-sign.pdf](esphome-alpha-sign.pdf) shows the schematic without KiCad. To edit either one, open `esphome-alpha-sign.kicad_pro` in [KiCad](https://www.kicad.org/) 10.

## The circuit

The same circuit as the perfboard, with a bare level-shifter chip in place of the RS232 Pal module, a terminal in place of the RJ12 jack, and two activity LEDs:

- **U1**, an SP3232E (a MAX3232 equivalent with ±15 kV ESD protection), converts between the XIAO's 3.3 V UART and RS-232. C1 to C4 are its charge-pump capacitors and C5 decouples its supply. It uses the chip's second channel, which has its 3.3 V pins on one side and its RS-232 pins on the other; the unused first channel's input is tied to ground.
- **U2**, the XIAO ESP32-C6, plugs into two 1×7 sockets, J2 and J3. D6 is TX and D7 is RX, as in [wiring.md](../docs/wiring.md#rs-232-from-an-esp32-or-raspberry-pi).
- **J1**, a 4-way pluggable terminal. Top to bottom: **GND**, **TX** (RS-232 out), **RX** (RS-232 in), **5V** in.
- **D1**, a Schottky diode, connects the terminal's 5V to the XIAO's 5V pin.
- **C6**, 1000 µF, covers the XIAO's Wi-Fi bursts, as on the perfboard.
- **D2 and D3**, red LEDs with 1 kΩ resistors, flicker while the XIAO sends (TX) and while the device answers (RX). Each draws about 1.5 mA while lit.

### Wiring the terminal

The plug half of the terminal pulls off the board, so you can wire it in your hand. TX is the board's output, so it goes to the device's receive pin.

| Terminal | Alpha sign (RJ12 pin) | DB9 on a PC-style port |
|---|---|---|
| GND | 1 | 5 |
| TX | 3 (sign RXD) | 2 (RXD) |
| RX | 4 (sign TXD) | 3 (TXD) |
| 5V | 6 (optional) | — (power the XIAO over USB) |

For an Alpha sign, cut one plug off a 6-wire RJ12 cord ([wiring.md](../docs/wiring.md#the-signs-jack) has the pinout). Wire colors aren't standard, so with the cord unplugged, use a meter's continuity beep between each contact of the remaining plug and the cut wires, and note which wire goes to pins 1, 3, 4 and 6. Cut back the other two.

If a device doesn't answer, swap the TX and RX wires. RS-232 outputs are current-limited, so getting them backwards does no harm. Some DB9 devices (modem-style ones) have pins 2 and 3 the other way round.

On the board, **GND** and **5V** are printed beside the top and bottom pins, **GND TX RX 5V** under the terminal, and each pin's name on the bottom.

### USB and the 5V terminal at the same time

On the perfboard the XIAO's 5V pin connects straight to the sign, so USB and the sign feed each other. D1 fixes that on this board:

- **USB can't feed the terminal.** The diode blocks that direction.
- **The sign won't feed the computer.** Measured on a 220C, the sign supplies 4.95 V and the XIAO's USB 5V pin sits at 5.2 V. After D1's drop of about 0.3 to 0.4 V, the sign side is at about 4.6 V, well below USB, so no current flows that way.

So this board can be flashed over USB with the sign connected. About 4.6 V is plenty for the XIAO's 3.3 V regulator. D1 also stops reversed 5V and GND wires from powering the board backwards.

For a device that doesn't supply 5 V, leave the 5V terminal empty and power the XIAO over USB.

### Test point

TP1, the round pad marked **5V** below the LEDs, is the XIAO's 5V, after D1. Expect about 4.6 V from the sign alone. The terminal's screws are the other probe points.

## The layout

- **Left:** the terminal, opening out of the left edge.
- **Middle:** C6 and D1, then the two LEDs and TP1 in the gap before the XIAO, where you can see them.
- **Right:** the XIAO, with its USB connector at the right edge. U1 and C1 to C5 sit under it, between its two sockets; they're well under the sockets' 8.5 mm height.
- **Antenna:** the XIAO's antenna is at the end away from USB. There's no copper pour around that end, and C6's metal can sits about 4 mm away from it.
- **Layers:** two, both poured with ground. The bottom layer carries only three traces: TX between U1 and the XIAO, 3.3 V to the LED resistors, and a ground link past the antenna gap.
- **No mounting holes,** to keep it small.

![Bottom of the board](images/board-bottom.png)

## Parts

**JLC assembles all of these** (from [jlc/jlc-bom.csv](jlc/jlc-bom.csv)):

| Ref | Part | LCSC | JLC type |
|---|---|---|---|
| U1 | SP3232EEY-L/TR, TSSOP-16 | C13482 | Basic |
| C1–C5 | 100 nF X7R 0805 | C49678 | Basic |
| C6 | 1000 µF 16 V electrolytic, 10 × 10 mm SMD (Lelon RVT1C102M1010) | C3359 | Extended |
| D1 | SS34 Schottky, SMA | C8678 | Basic |
| D2, D3 | Red LED, 0805 | C84256 | Basic |
| R1, R2 | 1 kΩ 0805 | C17513 | Basic |
| J1 | 4-way pluggable terminal header, 3.81 mm, right angle (Kangnex WJ15EDGRC-3.81-04P) | C7245 | Extended |
| J2, J3 | 1×7 female header, 2.54 mm, 8.5 mm tall (Kinghelm KH-2.54FH-1X7P-H8.5) | C2932672 | Extended |

JLC has no Basic electrolytic capacitors, terminals or sockets, so C6, J1 and the sockets are Extended parts. Each adds a small loading fee, once per order.

**You buy these:**

| Part | Example part number |
|---|---|
| The terminal's plug: 4-way, 3.81 mm, to match J1 | Kangnex WJ15EDGK-3.81-04P ([LCSC C7244](https://www.lcsc.com/product-detail/C7244.html)) |
| Seeed XIAO ESP32-C6 with pin headers | |

Other 3.81 mm pluggable plugs (often sold as 15EDGK) usually fit, but one from the same series as the header is the safe choice.

## Ordering from JLCPCB

Everything JLC needs is in [jlc/](jlc/):

1. Upload [esphome-alpha-sign-gerbers.zip](jlc/esphome-alpha-sign-gerbers.zip). The defaults are fine: 2 layers, 1.6 mm, any color, lead-free HASL.
2. Turn on **PCB Assembly**, top side, and upload [jlc-bom.csv](jlc/jlc-bom.csv) and [jlc-cpl.csv](jlc/jlc-cpl.csv). J1, J2 and J3 are through-hole parts, which JLC solders by hand: that adds a labor fee once per order and a small fee per soldered pin.
3. **Check the placement preview.** JLC sometimes draws a part rotated differently from KiCad. Check the parts that have a direction, and rotate them in the preview if needed:
   - **U1:** its pin 1 dot should be at the lower right, nearest C1.
   - **D1:** its stripe (the cathode) should face right, toward TP1.
   - **C6:** its marked side (−) should face up, toward the top edge.
   - **D2:** its cathode mark should face up, toward the top edge. **D3:** its cathode mark should face down, toward the bottom edge.
   - **J1:** its opening should face the left edge, with its pins on the pads.
   - **J2, J3:** each should cover its row of 7 pads under the XIAO's outline.
4. Order the plug and the XIAO (above) from any distributor.

The capacitors C1 to C5 and the resistors don't care which way round they go.

If you change the board, regenerate the files from KiCad: File → Fabrication Outputs, or a plugin such as *JLCPCB Tools* or *Fabrication Toolkit* from KiCad's Plugin and Content Manager. The placement file gives the through-hole parts' positions at the center of their pins, not at pin 1 where KiCad puts their origin.

## Bringing up a new board

1. **Before plugging anything in,** check with a meter on continuity that the terminal's 5V and GND screws don't beep, and that TP1 doesn't beep to GND.
2. **With no XIAO in the sockets,** wire the plug ([above](#wiring-the-terminal)), plug it in, and power the sign. The terminal should read about 5 V between 5V and GND, and TP1 about 4.6 V against GND. If the terminal reads nothing, check the cord.
3. Unplug the sign from the wall. Plug the XIAO into the sockets, with its USB connector at the edge marked **USB**. Flash it over USB as in [esphome.md](../docs/esphome.md#install).
4. Power the sign: the device should come online in Home Assistant with Sign online on. The TX LED flickers when the XIAO sends; the RX LED flickers when the sign answers.
5. If TX flickers but RX never does, swap the TX and RX wires at the terminal.

## Revisions

- **0.4:** JLC solders the terminal header and the XIAO's sockets too. The XIAO turns so its USB connector is at a short edge. The terminal order becomes GND, TX, RX, 5V. 47 × 22 mm.
- **0.3:** a pluggable terminal in place of the RJ12 jack, TX and RX activity LEDs, and every surface-mount part (including a surface-mount C6) placed by JLC. U1 moves to a TSSOP package, a Basic part at JLC. 40.5 × 22 mm. Never made.
- **0.2:** U1 under the XIAO, no swap jumpers or mounting holes. 48 × 22 mm. Never made.
- **0.1:** the first layout, with an RJ12 jack and TX/RX swap jumpers. 66 × 28 mm. Never made.

## Files

| File | What |
|---|---|
| `esphome-alpha-sign.kicad_pro`, `.kicad_sch`, `.kicad_pcb` | The KiCad project, schematic and board |
| `esphome-alpha-sign.kicad_sym` | Project symbol library (the XIAO) |
| `esphome-alpha-sign.pretty/` | Project footprint: the terminal header, KiCad's Phoenix MC footprint with the Kangnex part's 1.4 mm holes |
| `sym-lib-table`, `fp-lib-table` | Point KiCad at the two project libraries |
| `esphome-alpha-sign.pdf` | The schematic as a PDF |
| `jlc/` | Gerbers and drill file, BOM and placement file for JLCPCB |
| `images/` | 3D renders of the board |

The XIAO is on the schematic but not on the board: it plugs into J2 and J3, which carry its pins. Every part except the XIAO and the terminal uses KiCad's standard libraries. Part numbers are in each part's `LCSC` and `MPN` fields.
