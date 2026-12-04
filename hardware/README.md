# Custom PCB

A 48 × 22 mm board to replace the [perfboard build](../docs/perfboard.md). [JLCPCB](https://jlcpcb.com/) makes it and solders the tiny parts; you solder four big through-hole parts and plug in the XIAO.

![Top of the board](images/board-top.png)

**Status:** designed and checked, **not yet made or tested**.

- **Schematic:** KiCad's electrical rules check is clean, and the netlist matches the perfboard wiring net for net.
- **Layout:** KiCad's design rules check is clean with every check turned on: no clearance problems, no unconnected pads, and no differences from the schematic.

[esphome-alpha-sign.pdf](esphome-alpha-sign.pdf) shows the schematic without KiCad. To edit either one, open `esphome-alpha-sign.kicad_pro` in [KiCad](https://www.kicad.org/) 10.

## The circuit

The same circuit as the perfboard, with a bare level-shifter chip in place of the RS232 Pal module:

- **U1**, an SP3232E (a MAX3232 equivalent), converts between the XIAO's 3.3 V UART and the sign's RS-232. C1 to C4 are its charge-pump capacitors and C5 decouples its supply. It uses the chip's second channel, which has its 3.3 V pins on one side and its RS-232 pins on the other; the unused first channel's input is tied to ground.
- **U2**, the XIAO ESP32-C6, plugs into two 1×7 sockets. D6 is TX and D7 is RX, as in [wiring.md](../docs/wiring.md#from-an-esp32-or-a-raspberry-pis-gpio-uart).
- **J1** is the sign's RJ12 jack: pin 1 GND, pin 3 sign RXD, pin 4 sign TXD, pin 6 +5 V.
- **D1**, a Schottky diode, connects the sign's +5 V (pin 6) to the XIAO's 5V pin.
- **C6**, 1000 µF, covers the XIAO's Wi-Fi bursts, as on the perfboard.

### USB and the sign at the same time

On the perfboard the XIAO's 5V pin connects straight to the sign, so USB and the sign feed each other. D1 fixes that on this board:

- **USB can't feed the sign.** The diode blocks that direction.
- **The sign won't feed the computer.** Measured on a 220C, the sign supplies 4.95 V and the XIAO's USB 5V pin sits at 5.2 V. After D1's drop of about 0.3 to 0.4 V, the sign side is at about 4.6 V, well below USB, so no current flows that way.

So this board can be flashed over USB with the sign cord plugged in. About 4.6 V is plenty for the XIAO's 3.3 V regulator. D1 also stops a reversed cord from powering the board backwards.

### No TX/RX swap

Every Alpha sign uses the same RJ12 pinout, so the board doesn't offer a TX/RX swap. A cord wired the other way round swaps 5 V and ground as well as TX and RX, so the fix is a straight-through cord ([wiring.md](../docs/wiring.md#the-cord)), not a different board.

### Test points

| Pad | Label | Net | Expect |
|---|---|---|---|
| TP1 | 5VS | +5V_SIGN (J1 pin 6) | about 5 V with the sign on |
| TP2 | 5V | +5V (XIAO 5V pin) | about 4.6 V from the sign alone, 5.2 V on USB |
| TP3 | GND | GND | |

All three are along the top edge, left of the XIAO.

## The layout

- **Left:** the RJ12 jack, opening out of the left edge, with D1 and the test points above it.
- **Middle:** C6.
- **Right:** the XIAO, with its USB connector at the top edge. U1 and C1 to C5 sit under it, between its two sockets; they're well under the sockets' 8.5 mm height. There's no copper pour at the XIAO's far end, to keep its antenna clear.
- **Layers:** two, both poured with ground. The bottom layer carries only two traces, 5 V and TX, so its ground plane stays almost whole.
- **No mounting holes,** to keep it small.

![Bottom of the board](images/board-bottom.png)

## Parts

**JLC assembles these** (top side, from [jlc/jlc-bom.csv](jlc/jlc-bom.csv)):

| Ref | Part | LCSC | JLC type |
|---|---|---|---|
| U1 | SP3232EEN-L/TR, SOIC-16 | C9378 | Extended (a small one-time loading fee) |
| C1–C5 | 100 nF X7R 0805 | C49678 | Basic |
| D1 | SS34 Schottky, SMA | C8678 | Basic |

**You solder these** (all through-hole on a 2.54 mm or larger pitch):

| Ref | Part | Example part number |
|---|---|---|
| J1 | RJ12 6P6C jack, right angle, tab down | Adam Tech MTJ-660X1 |
| U2 sockets | Two 1×7 female headers, 2.54 mm | Sullins PPTC071LFBN-RC, or any 1×7 2.54 mm female header |
| C6 | 1000 µF 16 V electrolytic, 10 mm diameter, 2.5 or 5 mm lead spacing | Panasonic EEU-FR1C102 |
| U2 | Seeed XIAO ESP32-C6 with pin headers | |

The footprint for J1 follows the Adam Tech datasheet (its hole pattern is the same as the Amphenol 54601's, which is discontinued). Another RJ12 jack only fits if its datasheet shows the same pattern: contacts on a 1.27 mm pitch in two rows 2.54 mm apart, and two 3.2 mm posts 10.16 mm apart.

## Ordering from JLCPCB

Everything JLC needs is in [jlc/](jlc/):

1. Upload [esphome-alpha-sign-gerbers.zip](jlc/esphome-alpha-sign-gerbers.zip). The defaults are fine: 2 layers, 1.6 mm, any color, lead-free HASL.
2. Turn on **PCB Assembly**, top side, and upload [jlc-bom.csv](jlc/jlc-bom.csv) and [jlc-cpl.csv](jlc/jlc-cpl.csv).
3. **Check the placement preview.** JLC sometimes draws a part rotated differently from KiCad. Look at two parts and rotate them in the preview if needed:
   - **U1:** its pin 1 dot should be at the upper left, near C1 and the USB edge.
   - **D1:** its stripe (the cathode) should face right, toward the XIAO.
4. Order your through-hole parts (above) from any distributor.

The capacitors don't care which way round they go.

If you change the board, regenerate the files from KiCad: File → Fabrication Outputs, or a plugin such as *JLCPCB Tools* or *Fabrication Toolkit* from KiCad's Plugin and Content Manager.

## Bringing up a new board

1. **Solder** J1, C6 (stripe, which is −, away from the **+** on the board) and the two sockets. Seat the sockets straight; plugging the XIAO in while you solder them helps.
2. **Before plugging anything in,** check with a meter on continuity:
   - 5VS to GND: no beep.
   - 5V to GND: no beep.
3. **With no XIAO in the sockets,** plug the cord into the sign while the sign is unplugged from the wall, then power the sign. 5VS should read about 5 V and 5V about 4.6 V against GND. If TP1 reads nothing, check the cord ([wiring.md](../docs/wiring.md#the-cord)).
4. Unplug the sign from the wall. Plug the XIAO into the sockets, with its USB connector at the edge marked **USB**. Flash it over USB as in [esphome.md](../docs/esphome.md#install).
5. Power the sign: the device should come online in Home Assistant with Sign online on.
6. If Sign online stays off, check that the cord is straight-through ([wiring.md](../docs/wiring.md#the-cord)) and read the device's logs in ESPHome.

## Files

| File | What |
|---|---|
| `esphome-alpha-sign.kicad_pro`, `.kicad_sch`, `.kicad_pcb` | The KiCad project, schematic and board |
| `esphome-alpha-sign.kicad_sym` | Project symbol library (the XIAO) |
| `esphome-alpha-sign.pretty/` | Project footprints: the socketed XIAO and the Adam Tech RJ12 jack |
| `sym-lib-table`, `fp-lib-table` | Point KiCad at the two project libraries |
| `esphome-alpha-sign.pdf` | The schematic as a PDF |
| `jlc/` | Gerbers and drill file, BOM and placement file for JLCPCB |
| `images/` | 3D renders of the board |

Every part except the XIAO and the RJ12 jack uses KiCad's standard libraries. Part numbers are in each part's `LCSC` and `MPN` fields.
