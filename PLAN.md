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

- [ ] ESP32 dev board (classic DevKit, C3 or S3; any of them has a spare UART): ~$5
- [ ] MAX3232 RS-232 module, 3.3V-compatible: ~$2
- [ ] RJ12 6P6C breakout, or a straight cord cut in half: ~$2
- [ ] USB power supply and a small enclosure. Plan on powering the ESP32 separately, because the sign's 200 mA from pin 6 isn't enough for Wi-Fi.

### C2. Bench wiring

- [ ] Wire the ESP32 to the MAX3232 to the RJ12:
  - ESP32 TX → MAX3232 T1IN; T1OUT → RJ pin 3 (sign RXD)
  - RJ pin 4 (sign TXD) → MAX3232 R1IN; R1OUT → ESP32 RX
  - GND → RJ pin 1
- [ ] Loopback-test the MAX3232 side before connecting the sign.

### C3. ESPHome firmware

- [ ] `uart:` at the baud and framing found in A2.
- [ ] Port the packet builder into a C++ header included from a lambda.
- [ ] `api: actions:` so HA can call `show_message(text, mode, color)`, `set_string(slot, text)`, `set_time`, `beep` and `clear`.
- [ ] On boot / API connect: allocate memory and set the clock from HA's time.
- [ ] (Optional) Parse the sign's replies into a "sign online" binary sensor.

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

- Where does HA run (HA OS on a Pi or NUC, Docker…), and how close is it to where the signs will go?
- Where will the signs be mounted? This decides one ESP32 per sign vs. an RS-485 bus.
- How many signs are there in total, and do they all work?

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
