# Custom PCB (work in progress)

A small board to replace the [perfboard build](../docs/perfboard.md). [JLCPCB](https://jlcpcb.com/) makes it and solders the tiny parts; you solder four big through-hole parts and plug in the XIAO.

**Status:** the schematic is done and checked: KiCad's electrical rules check is clean, and its netlist matches the perfboard wiring net for net. **The PCB layout isn't done yet**, and no board has been made or tested.

[esphome-alpha-sign.pdf](esphome-alpha-sign.pdf) shows the schematic without KiCad. To edit it, open `esphome-alpha-sign.kicad_pro` in [KiCad](https://www.kicad.org/) 10.

## The circuit

The same circuit as the perfboard, with a bare level-shifter chip in place of the RS232 Pal module:

- **U1**, an SP3232E (a MAX3232 equivalent), converts between the XIAO's 3.3 V UART and the sign's RS-232. C1 to C4 are its charge-pump capacitors and C5 decouples its supply.
- **U2**, the XIAO ESP32-C6, plugs into two 1×7 sockets. D6 is TX and D7 is RX, as in [wiring.md](../docs/wiring.md#from-an-esp32-or-a-raspberry-pis-gpio-uart).
- **J1** is the sign's RJ12 jack: pin 1 GND, pin 3 sign RXD, pin 4 sign TXD, pin 6 +5 V.
- **D1**, a Schottky diode, connects the sign's +5 V (pin 6) to the XIAO's 5V pin. It stops USB from feeding the sign, and stops a reversed cord from powering the board backwards. It drops about 0.4 V, leaving the XIAO about 4.6 V, which is plenty for its 3.3 V regulator.
- **C6**, 1000 µF, covers the XIAO's Wi-Fi bursts, as on the perfboard.

D1 only blocks one direction. If the sign's 5 V runs higher than the computer's USB 5 V, a little current can still flow from the sign into the computer. Unplugging the sign cord before flashing over USB is still the safe habit.

### TX/RX swap jumpers

JP1 and JP2 come with pads 1 and 2 joined by a thin copper trace, which is the tested wiring. If a sign ever needs TX and RX the other way round:

1. Cut the trace between pads 1 and 2 on **both** jumpers with a hobby knife.
2. Check with a meter that pads 1 and 2 no longer connect.
3. Join pads 2 and 3 on both jumpers with a solder blob.

### Test points

| Pad | Net | Expect |
|---|---|---|
| TP1 | +5V_SIGN (J1 pin 6) | about 5 V with the sign on |
| TP2 | +5V (XIAO 5V pin) | about 4.6 V (after D1) |
| TP3 | +3V3 | 3.3 V once the XIAO is plugged in |
| TP4 | GND | |
| TP5, TP6 | TX, RX | 3.3 V when idle |

## Parts

**JLC assembles these** (top side, from [jlc-bom.csv](jlc-bom.csv)):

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

## Bringing up a new board

1. **Before plugging anything in,** check with a meter on continuity:
   - TP1 to TP4 (+5V_SIGN to GND): no beep.
   - TP2 to TP4 (+5V to GND): no beep.
   - TP3 to TP4 (+3V3 to GND): no beep.
2. **With no XIAO in the sockets,** plug the cord into the sign while the sign is unplugged from the wall, then power the sign. TP1 should read about 5 V and TP2 about 4.6 V against TP4. If TP1 reads nothing, check the cord ([wiring.md](../docs/wiring.md#the-cord)).
3. Unplug the sign from the wall. Flash the XIAO over USB on its own, with no board, as in [esphome.md](../docs/esphome.md#install).
4. Plug the XIAO into the sockets, with its USB connector at the end marked **USB** on the board. Power the sign: the device should come online in Home Assistant with Sign online on.
5. If Sign online stays off, swap TX and RX with the jumpers (above).

## Ordering, once the layout is done

1. Lay out the board in KiCad's PCB editor. Guidelines:
   - All SMD parts go on the top side.
   - Keep C1–C5 close to U1, and C6 close to the XIAO's 5V pin.
   - Put J1 at a board edge with the opening facing out, and the XIAO's USB connector at an edge so it can still be flashed in place.
   - Keep copper pour and traces away from the XIAO's antenna.
   - Put the jumpers and test points somewhere reachable.
2. Export Gerbers, the BOM and the placement (CPL) file. JLC's site explains the formats, and KiCad plugins can produce them in one step.
3. Order with standard options: 2 layers, 1.6 mm, lead-free HASL. Add assembly for the top side only.

## Files

| File | What |
|---|---|
| `esphome-alpha-sign.kicad_pro`, `.kicad_sch` | The KiCad project and schematic |
| `esphome-alpha-sign.kicad_sym` | Project symbol library (the XIAO) |
| `esphome-alpha-sign.pretty/` | Project footprints: the socketed XIAO and the Adam Tech RJ12 jack |
| `sym-lib-table`, `fp-lib-table` | Point KiCad at the two project libraries |
| `esphome-alpha-sign.pdf` | The schematic as a PDF |
| `jlc-bom.csv` | The parts JLC assembles, in JLC's BOM format |

Every part except the XIAO and the RJ12 jack uses KiCad's standard libraries. Part numbers are in each symbol's `LCSC` and `MPN` fields.
