# Plan: Alpha 220C signs → Home Assistant

**Goal:** control the Alpha 220C signs (120×7, red/green/amber) from Home Assistant automations.

**Approach:**
- **Phase A:** prove serial control from a PC using the USB-serial adapter we already have.
- **Phase C:** the permanent setup, an ESP32 running ESPHome with a MAX3232 RS-232 module, one per sign.

Reference material lives in [`docs/`](docs/). The most important parts:
- `Alpha.Sign.Communication.Protocol.PN.97088061.pdf`: packet format, modes, colors, STRING files
- `M-Cables-Adapters-Interfaces.pdf`: RJ12 pinouts
- `db9f-rj-12-pinout.png`: how to wire the DB9-to-RJ12 adapter

### Key facts (so we don't have to rediscover them)

- **Sign RJ12 jack:** 1 = GND, 2 = RS485+, 3 = RXD, 4 = TXD, 5 = RS485−, 6 = +5V (200 mA max).
- **220C protocol support:** EZKEY II / Alpha 1.0 only (no Alpha 2.0/3.0). Baud rates are 1200–9600, framing is 8N1 or 7E2, and the sign detects the baud rate from 5 leading NULs.
- **Broadcast addressing:** type `Z` with address `00` reaches every sign.
- **Minimal text packet:** `NUL×5 SOH "Z" "00" STX "A" "A" ESC " " <mode> <text> EOT`. File label `A`, ESC, position " " (middle), then the mode, e.g. `a` = rotate or `b` = hold.
- **STRING files:** these let us update a value (like a temperature) without restarting the message, but memory has to be allocated first with the Write Special Function `$`.

---

## Phase 0: Inventory & safety

- [ ] Count the signs and the remotes, and give each sign a label (A, B, C…) with its serial number.
- [ ] Power each sign up on its own. Write down whatever it shows at boot (firmware version, memory, address) and whether it still has the theater's messages.
- [ ] Find the RJ12 jack on each sign and look for any RS232/RS485 switch or jumper you can reach from outside.
- [ ] Photograph the label, the jack and the boot screen for each sign. Save them to `docs/photos/`.

## Phase A: Bench test from a PC (USB-serial)

### A1. Get the cable right

- [x] **Phone cord:** check that it has **6 conductors**. Look at the plug: you want 6 contacts with 6 wires behind them. A 4-wire RJ11 cord leaves out pin 1, which is GND. *Result: 6 wires (white, black, red, green, yellow, blue).*
- [x] **Phone cord:** check that it is **straight-through, not reversed**. Hold both plugs side by side with the clips facing the same way; the wire colors should be in the same order. If it's 4-wire or reversed, buy or make a straight 6P6C cord. *Result: straight-through, so sign pin N = adapter jack pin N.*
- [x] **Gray DB9F-to-RJ12 adapter:** seat the loose pins as follows:
  - RJ pin 3 → DB9 pin 3
  - RJ pin 4 → DB9 pin 2
  - RJ pin 1 → DB9 pin 5
  - Jumper DB9 pins 7↔8 and 6↔1↔4
  - Leave RJ pins 2, 5 and 6 unconnected.
- [x] Check each RJ pin to its DB9 pin with a multimeter, because the wire colors in these adapters vary. Write the color map here.
  *Color map for the 6-wire gray adapter, confirmed working 2026-11-26. It follows the common blue/yellow/green/red/black/white code for RJ pins 1–6.*

  | Wire | RJ12 pin | Signal | DB9 hole |
  |---|---|---|---|
  | Blue | 1 | GND | 5 |
  | Yellow | 2 | RS485+ | unused |
  | Green | 3 | Sign RXD | 3 |
  | Red | 4 | Sign TXD | 2 |
  | Black | 5 | RS485− | unused |
  | White | 6 | **+5V** | unused, **insulate it** |
- [x] Check the USB-serial chipset (Device Manager → COM port → driver). FTDI or CH340 are fine. Counterfeit Prolific PL2303 chips often won't run on Windows 11. *Result: PL2303TA, blocked on Windows 11; worked around via WSL (see Notes).*
- [x] ~~**Loopback test:** short DB9 pins 2 and 3 on the USB adapter, open a serial terminal, type, and confirm the characters echo back.~~ *Skipped; the sign displayed text, which proves the transmit path.*

### A2. First message

- [x] Write `tools/alpha_send.py` with pyserial: a CLI that takes a port, text, mode and color. First check whether an existing Python library (e.g. `alphasign`) still works before writing our own.
- [x] Send "HELLO" to address `00` at 9600 8N1. If nothing happens, try 7E2, then 2400 baud. *Worked first try at 9600 8N1.*
- [x] ~~If the sign still won't respond: swap TX and RX at the adapter, re-check GND, and try the other sign.~~ *Not needed.*
- [x] Record the exact settings that worked in the notes below.
- [ ] Send the same message to every other sign.

### A3. Explore what the 220C can do

- [x] Modes: rotate, hold, flash, roll, wipe, scroll, and the special effects. *All looked right in `tools/alpha_demo.py` (2026-11-26).*
- [x] Colors (red, green, amber, rainbow, mix) and fonts. *All worked.*
- [x] Allocate memory with `E$`, create a STRING file, embed it in a text message, and update it. **This is the key feature for live data.** *Works: the value updates in place without replaying the effect.*
  - **Gotcha:** text is proportional ("1" is narrower than "2") and the sign centers the line, so the whole message shifted whenever the value's width changed. The manual's fix is `alpha.FIXED_WIDTH` (`1EH "1"`) before the STRING call, with values padded to a constant length (e.g. `" 68F"`). Demo: `alpha_demo.py fixed`.
- [x] Set the time and date, and show the clock.
- [x] Beep / speaker. *Three beeps and the long tone work. The custom tone (`E(2`, freq 40, 0.3 s, repeat 2) sounded like the three beeps; try very different frequencies to see whether pitch is adjustable.*
  - [ ] **Pitch test, postponed (it's loud; run it when nobody's sleeping):** `alpha_demo.py tones` plays 1.5 s tones at freq 10/40/80/C0/FE.
  - The speaker was **muted** afterwards (`E!FF`, read back as `FF`). The `beeps` and `tones` demo sections turn it back on, and so does a power cycle.
  - For HA: keep the speaker off by default and turn it on only for alerts that should actually make noise.
- [x] Fixed-width STRING values (`alpha_demo.py fixed`). *Confirmed 2026-11-26: nothing shifts, even from "  1F" to "100F".*
- [ ] Dead-pixel check on each sign (`tools/alpha_pixels.py`: red, green and amber, each solid and then with a marker every 10th column).
  - **Sign #1 (the one on the bench; note its serial number):** green all good. **7 dead red pixels** in a corner-shaped cluster near the middle (X = dead):
    ```
    XXXX00000
    X00000000
    X00000000
    000000000
    000000000
    X00000000
    000000000
    ```
    Not a single column, so not one driver fault. It's probably a damaged LED module; replacing that module would be the repair.
- [x] DOTS pictures: a small bitmap such as an icon. *Works: full 7×120 three-color pictures (`I` write, `J` read, called from text with `14H` + label). Pixel values: 0 off, 1 red, 2 green, 3 amber.*
- [x] **Two-way:** send a read command (e.g. read the time or the memory config) to confirm the sign replies. ESPHome can then report status back to HA. *Works, and every checksum verifies. See the 2026-11-26 read-back in the Notes.*
- [x] Check whether messages survive a power cycle. *Tested 2026-11-26:*
  - **Kept:** text files, DOTS pictures and the memory configuration. At power-on the sign grows TEXT file A to fill the free memory (`0040` → `71A6`).
  - **Reset:** the clock (back to 01:00, 01/01/98, Monday) and the speaker (back to **on**, even after `E!FF`).
  - **For Phase C:** on boot, and whenever the sign reports date `010198`, re-send the time, date, day of week and speaker setting. Messages don't need re-sending.
- [ ] Repeat the basics on every sign.

### A4. Package the learnings

- [ ] Turn the script into a small, tested packet-builder module. Phase C ports this logic to C++.
- [ ] Fill in the "What works on the 220C" notes below.
- [ ] Commit.

### A5. (Optional) Interim HA hookup

Skip this if Phase C follows soon.

- [ ] If the HA host is near a sign, plug the USB adapter into it and call the script from a `shell_command`. Otherwise, run a small Python MQTT bridge on the PC.

## Phase C: ESP32 + ESPHome (permanent)

### C1. Parts (per sign, plus one spare)

**See [docs/hardware-options.md](docs/hardware-options.md)** for the vetted parts, power budget, end-game form factors and the recommended first order. The generic list below is the short version.

Prices are rough (cheaper in multi-packs from AliExpress, faster from Amazon).

**Per sign**

| Qty | Part | ~Cost | Notes |
|---|---|---|---|
| 1 | **Seeed Studio XIAO ESP32-C6** (chosen) | $5–7 | Tiny, USB-C, u.FL jack for an external antenna, Wi-Fi 6 plus Thread. ESPHome supports it via ESP-IDF. Alternatives: ESP32-WROOM-32 DevKit or ESP32-C3 SuperMini. Avoid ESP8266 (only one usable UART). |
| 0–1 | *Optional:* 2.4 GHz u.FL antenna for the XIAO | $2–4 | Only if a sign ends up far from the Wi-Fi router. |
| 1 | **MAX3232** RS-232 module with header pins | $1–3 | Must be **MAX3232** (works at 3.3V), **not MAX232** (5V only). Skip the DB9 versions; header pins wire straight to the RJ12 breakout. |
| 1 | RJ12 **6P6C** breakout board with screw terminals | $1–3 | Must be 6-pin (6P6C), not 4-pin RJ11. |
| 1 | Short **6-wire, straight-through** RJ12 cord (1–3 ft) | $2–4 | Check it has 6 wires and isn't reversed (see A1). |
| 1 | 5V USB power supply (1A+) and a USB cable to match the board | $3–6 | The sign's pin 6 (+5V, 200 mA) is too weak for Wi-Fi peaks. |
| 1 | Small enclosure (~70×45×25 mm) plus Velcro or double-sided tape | $1–3 | To mount on the back of the sign. |

**One-time / bench**

| Qty | Part | ~Cost | Notes |
|---|---|---|---|
| 1 | Breadboard + Dupont jumper wires (M-M, M-F, F-F) | $5–8 | For prototyping before soldering. |
| 1 | Data-capable USB cable for flashing | — | Charge-only cables fail silently. |
| — | Soldering iron, solder, heat-shrink | — | If you don't have them. |
| — | Multimeter | — | If you don't have one. |
| 1 | *Optional:* FTDI or CH340 USB-to-RS232 adapter | $10–15 | Retires the PL2303/WSL workaround for bench testing. |
| 1–2 | *Optional:* **MAX3485** RS-485 module (3.3V; **not** MAX485) | $1–3 | Only to test chaining several signs on one ESP32 (RS-485 on RJ12 pins 2/5; may need an internal switch set in the sign). |

Buy one spare ESP32 and one spare MAX3232; they're cheap and the spare doubles as the bench unit.

### C2. Bench wiring

Bench parts: XIAO ESP32-C6 (pre-soldered), Adafruit RS232 Pal, SparkFun RJ11 breakout + jack, on a breadboard.

- [x] Find pins 1 and 6 on the RJ11 breakout with a meter (sign on, cord plugged in, nothing else wired): +5 V is pin 6 against pin 1. With standard phone colors (B=2, R=3, G=4, Y=5), expect pin 6 next to Y and pin 1 next to B.
- [x] Wire it:
  - XIAO 3V3 → Pal Vin; XIAO GND, Pal GND and breakout pin 1 → ground rail
  - XIAO D6 (GPIO16, TX) → Pal LV T1; XIAO D7 (GPIO17, RX) ← Pal LV R1
  - Pal HV T1 → breakout pin 3 (sign RXD); Pal HV R1 ← breakout pin 4 (sign TXD)
  - Leave Pal V+/V−, both T2/R2, and breakout pins 2, 5, 6 unconnected.

### C2b. Power from the sign's RJ12 pin 6 (no USB)

Goal: one cable per sign. Pin 6 is +5 V, fused, rated 200 mA. The ESP32's average draw fits; its Wi-Fi transmit bursts (a few hundred mA for well under a millisecond) may not, so a 1000 µF capacitor at the XIAO covers the bursts.

Worst case: the sign's fuse opens (pin-6 power stops; data still works) or the sign resets (the firmware sees 01/01/98 and restores the clock). Neither damages anything, but if the fuse isn't self-resetting, that sign stays on USB power.

2026-12-03: first try works: XIAO + Pal powered only from pin 6 with the 1000 µF capacitor, no USB. The 24 h soak (Uptime, Reset reason) is still to do.

- [ ] Baseline on USB through the power meter: note the current idle and while sending messages and during an OTA update. Stop here if the average is above ~150 mA.
- [ ] Flash the firmware with the Uptime and Reset reason sensors (already in alpha-sign.yaml), over Wi-Fi.
- [ ] Unplug the sign from mains **and** unplug USB from the XIAO. Never connect both: the XIAO's 5V pin is tied to USB power, so the PC and the sign would back-feed each other.
- [ ] Wire: breakout pin 6 → XIAO **5V** pin (right side, top). Capacitor across 5V and the ground rail, **stripe (−) to ground**.
- [ ] Plug the sign in. Powering up with everything connected lets the sign's supply charge the capacitor gently; hot-plugging a discharged 1000 µF onto pin 6 makes a current spike that could trip the fuse.
- [ ] Check: device online in HA, Sign online on, no "01/01/98" warning in the logs. With a meter, pin 6 to pin 1 should stay above ~4.75 V.
- [ ] Stress: send messages, run an OTA update (the heaviest Wi-Fi load), check Uptime didn't reset.
- [ ] Soak 24 h: Uptime keeps counting, Reset reason isn't Brownout, no sign resets.
- [ ] If it browns out: `wifi: output_power: 10dB` and `power_save_mode: light`, then retry. If it passes, optionally retry without the capacitor to see whether it's needed.

### C2c. Perfboard build

- [ ] Build the perfboard version: layout, wiring list and checks in [docs/perfboard.md](docs/perfboard.md).

### C3. ESPHome firmware

First version: [esphome/alpha-sign.yaml](esphome/alpha-sign.yaml), with the protocol helpers in an external component, [esphome/components/alpha_sign](esphome/components/alpha_sign), that the dashboard fetches from GitHub. Not yet flashed.

- [x] `uart:` at 9600 8N1 on GPIO16/17; logs kept on USB.
- [x] Packet builder ported to a C++ header; all writes go through one queued script with a 300 ms gap.
- [x] HA entities: Message (text), Mode and Color (selects), Speaker (switch), Send test message / Sync clock / Beep / Restart (buttons), Sign online (binary sensor), Wi-Fi signal.
- [x] Clock set from HA time on connect and hourly (time, date, day of week).
- [x] Polls the sign's date every 60 s: no reply → Sign online off; 01/01/98 → power was cut, so it restores the clock and speaker.
- [x] Flash it and test on the bench. 2026-12-03: built in the ESPHome dashboard (flash 48%, RAM 31%), flashed over USB, joined Wi-Fi (−68 dBm on the bench). Two-way serial confirmed: the sign answers the date poll with a valid checksum (`E;010898`, i.e. its clock had run 7 days from 01/01/98 since the last power-up).
- [x] Adopt in Home Assistant, then check the clock sync and "Send test message". 2026-12-03: adopted; HA time synced and the sign's date poll changed from `E;010898` to `E;120326`; test message, Message text, Color select and Speaker switch all work from HA.
- [x] HA actions `show_message(message, mode?, color?, seconds?)` (temporary messages revert to the Message box) and `beep`. Works on the bench (2026-12-03). Note: `text` is a reserved ESPHome name, and action strings arrive as `StringRef` (use `.str()`).
- [ ] Display switch (off = blank page; the 220C has no standby command, and dimming (`E/`, `E@`) is only on Solar/Eclipse signs). Added; not yet checked on the sign.
- [ ] Remote package: `alpha-sign.yaml` is pulled from GitHub; devices paste `example-device.yaml`. Mode/color codes generated from `alpha_codes.py` (shared with `tools/alpha.py`) via ESPHome codegen. Validated and code-generated locally; not yet compiled or moved onto the bench device.
- [ ] Later: `set_string(slot, text)` for STRING files, inline colors in the message, and memory config.

### C4. Home Assistant

- [ ] Adopt the device; name it after the sign's label.
- [ ] Dashboard controls: a `text` input plus `select`s for mode and color.
- [ ] First automations, for example: doorbell → flash "DOORBELL", weather/temperature in a STRING file, laundry done, a countdown.
- [ ] Rate limits: update STRING files for frequent values and leave the full message alone, to avoid restart flicker.

### C5. Hardening & rollout

- [ ] Power-loss recovery: when HA reconnects, re-send memory config and messages.
- [ ] Mount the enclosure on the sign; use OTA updates from then on.
- [ ] Roll out to the remaining signs.
- [ ] Optional: move to RS-485 (MAX3485) with one ESP32 per group of signs, each sign at its own address.
- [ ] Optional: package it as an ESPHome external component and publish it.

---

## Open questions

- Where does HA run (HA OS on a Pi or NUC, Docker…), and is there a Thread border router?
- How many signs are there in total, and do they all work?

## Decisions

- **2026-11-26:** Build **one sign** first. Signs will be spread out, so it's **one ESP32 per sign** over RS-232; the RS-485 bus idea is shelved.
- **2026-11-26:** Use a **XIAO ESP32-C6** on **Wi-Fi**. **Matter is out:** it has no text-display device type, so HA couldn't send arbitrary text. **Thread** (ESPHome over OpenThread on the C6) is possible later if Wi-Fi reach is a problem, but it needs a Thread border router and is less mature.

## Notes / results

<!-- Fill in as we go: cable color map, working serial settings, what each feature did on the 220C. -->

- **2026-11-26: the USB-serial adapter is a Prolific PL2303TA (VID 067B, PID 2303).** On Windows 11, Prolific driver 3.9.6.0 lists it as COM3 but refuses to open it ("A device which does not exist was specified"), so no bytes reached the sign. The wiring is still unverified. Ways around this: an FTDI/CH340/CP2102 USB-RS232 adapter, an older 3.8.x Prolific driver, or attaching it to WSL/Linux, where the kernel `pl2303` driver supports it.
- **Workaround in use: WSL + usbipd + a raw-USB driver.** The WSL2 kernel (5.15.153.1) has no `pl2303` module, so `tools/pl2303.py` drives the chip directly with pyusb, using the same init sequence as the Linux driver. Setup steps are in the [README](README.md#prolific-pl2303ta-adapters-on-windows-11).
  - **2026-11-26 read-back** (`tools/alpha_read.py`). Replies arrive as 26 NULs, then `SOH "000" STX data ETX checksum EOT`.
    - **Firmware:** 10145001, revision H, dated 05/03.
    - **Memory pool:** 0x76F3 bytes total (about 30 KB), 0x75ED free.
    - **Memory config:** `AAU7601FF00` (TEXT A, the whole pool, always on) and `ADU07782000` (DOTS 7×120, 3-color). This looks like the factory default; none of the theater's messages remain.
    - **Speaker:** enabled (`00`). **Time format:** am/pm. **Run sequence:** `TUA`.
    - **Clock:** 01:37 on **01/01/98**. The power-cycle test (A3) confirmed the clock resets at power-on, so HA/ESPHome must re-send the time.
  - **Bug found and fixed (2026-11-26):** the first packet after opening the adapter was sometimes silently lost, which made the first pixel-test run show nothing. `pl2303.py` now skips a redundant SET_CONFIGURATION (it resets USB data toggles) and sends 16 NULs to prime the line; 8 of 8 reopens then answered their first command. Lesson for Phase C: verify important writes by reading them back. `alpha_pixels.py` does this.
  - **WSL drops the adapter when it goes idle.** Re-run `usbipd attach` before each session; the "already attached" error is harmless.
  - **2026-11-26: it works.** "HELLO FROM CLAUDE" at 9600 8N1, address `Z00`, mode HOLD, color green appeared correctly on the sign. This confirms the adapter wiring, the cord and the packet format.
