# Protocol notes: what works on an Alpha 220C

The [vendor manual](vendor/Alpha.Sign.Communication.Protocol.PN.97088061.pdf) covers every Alpha sign ever made. This page is what was actually tested on an **Alpha 220C** (one line, 120 × 7 pixels, red/green/amber), and the quirks the manual doesn't mention. Other Alpha and BetaBrite signs speak the same protocol, so most of this should carry over, but only the 220C has been tested.

## Serial basics

- **Protocol level:** EZKEY II / Alpha 1.0 only. Alpha 2.0 and 3.0 commands are ignored.
- **Settings:** 9600 baud, 8N1, no flow control, out of the box. The sign also accepts 1200–4800 baud and 7E2 framing.
- **RS-232 or RS-485:** the 220C answers on either, and detects which is in use. The protocol, settings and replies are the same.
- **Baud detection:** the sign works out the baud rate from the 5 NUL bytes that start each packet, so always send them.
- **Addressing:** type `Z` with address `00` reaches every sign on the line. Fine here, with one controller per sign.
- **Packet:** `NUL×5 SOH "Z00" STX <command> EOT`. `alpha_sign.protocol.packet()` builds it.
- **Pacing:** leave about 300 ms between packets. Both the library and the ESPHome component do.

## Replies

Read commands (`F` special functions, `B` text, `H` string, `J` dots) get a reply:

```
NUL×n  SOH "000" STX <data> ETX <cccc> EOT
```

- `cccc` is the sum of the bytes from STX through ETX, as 4 hex digits. On the 220C it has always been correct.
- The 220C sends a long run of NULs (about 26) before the SOH.
- Replies make a good "is the sign there?" check. The ESPHome component reads the date every 60 seconds.

A factory-fresh 220C read back (`alpha-read`) looks like this:

| Read | Value |
|---|---|
| Firmware | `10145001`, revision H |
| Memory pool | `76F3` bytes (about 30 KB) |
| Memory config | `AAU7601FF00` (TEXT A uses the whole pool, always shown) and `ADU07782000` (a 7×120 DOTS picture) |
| Speaker | `00` (on) |
| Time format | am/pm |
| Run sequence | `TUA` |

## Power cuts

The 220C has no clock battery. After losing power:

- **Kept:** text files, DOTS pictures and the memory configuration. At power-on the sign also grows TEXT file A to fill any free memory.
- **Reset:** the clock goes back to **01:00 on 01/01/98**, and the speaker turns back **on**, even if it was turned off.

So a controller only has to restore the clock and the speaker setting, not the messages. Reading the date and seeing `E;010198` is a reliable sign that the power was cut. The ESPHome component does exactly this.

## Text

- **Modes:** all of the standard modes work (rotate, hold, flash, scroll, roll-*, wipe-*, auto, compressed-rotate), and so do the special effects (twinkle, sparkle, snow, fireworks, running animal, and so on).
- **slide and spray** aren't supported by the 220C; it shows cycle-colors instead.
- **Colors:** all 12 work, including the rainbows and mix.
- **Fonts:** five-high, seven-high, the stroke/fancy/shadow variants, and wide text all work.
- **Page breaks:** byte `0CH` starts a new page, each centered on its own. The library's `printable()` and the ESPHome component turn `|` and newlines into page breaks.
- **Writing a TEXT file blanks the display** briefly while it's received. That's normal, but it means rewriting the whole message to change one value causes a flicker and restarts the effect. Use a STRING file instead (below).

## The priority TEXT file

Label `"0"` is a built-in 125-byte TEXT file that needs no memory setup. Writing to it makes the sign show only that message; writing it with no message (`"A0"`) makes the sign go back to its other files. That's a clean way to show an alert without touching the normal message, and the ESPHome component uses it for timed messages and the Display switch. It's in the manual for every Alpha sign but **hasn't been tested on a 220C yet**.

## Inline codes

Besides color (`1CH`), the manual lists flash on/off (`07H` + `"1"`/`"0"`), wide on/off (`12H`/`11H`), speed (`15H`–`19H`), no-hold (`09H`) and call-time (`13H`). The library and the ESPHome component expose these as `{tags}` in message text. Colors, wide text, call-time and speed work on the 220C (in hold mode, a slower speed keeps each page up longer); flash and no-hold haven't been checked yet.

A TEXT file can also hold more than one mode field (`ESC` position mode), each starting a section shown with its own mode; the `{mode:NAME}` tags write one mid-message. This works on the 220C (checked with snow after two hold pages).

## STRING files: live values without flicker

A STRING file holds a short value (a temperature, a count). A text message embeds it with `10H <label>`, and writing the STRING updates the value in place without replaying the effect.

- Memory has to be allocated first with `set_memory_config()` (`E$`). **That erases every stored message.**
- **Proportional text shifts:** "1" is narrower than "2", and the sign centers the line, so the whole message moves when the value's width changes. The fix is `FIXED_WIDTH` (`1EH "1"`) before the STRING call, with values padded to a constant length (`" 68F"`). `alpha-demo fixed` shows the difference.

## DOTS pictures

Full 7×120, three-color pictures work. Write one with `I`, read it back with `J`, and show it from a text message with `14H <label>`. Pixel values: 0 off, 1 red, 2 green, 3 amber. `alpha-pixels` uses this for a dead-pixel test.

Small pictures work inline too: `14H <label>` partway through a line shows the picture there, between the text around it. The `{icon:NAME}` tags use this for 7-pixel-tall weather icons, which the ESPHome firmware writes to the sign at startup.

Right after a new memory configuration, the 220C drops some picture writes without saying so: with 20 pictures sent 0.3 s apart, only the first 8 stuck, while the same writes 3.5 s apart all did, and so did a burst with no new memory configuration before it. Reading a picture back (`J` + label) answers `I` + label alone for an empty file. The firmware waits 1 s after each picture, and all 20 stick.

The manual asks for **at least 100 ms between the picture's size bytes and its pixel rows**. `write_dots()` marks that spot and `Sign.send()` waits there. Early versions didn't, which may be why pictures sometimes needed a second try.

## Speaker

- `E!00` turns the speaker on and `E!FF` turns it off. A power cut turns it back on.
- The three-beep (`E(1`) and long-tone (`E(0`) commands work. The custom tone (`E(2`) works too, but whether its frequency setting changes the pitch hasn't been checked yet.
- It's loud. Keep it off by default and turn it on for alerts that should actually make noise.

## Not supported on the 220C

- **Standby or power-off:** there's no command for it. Blanking the display (writing a single space in hold mode) is the closest thing; the LEDs are most of the power draw. The ESPHome Display switch does this.
- **Dimming:** the manual's dimming commands (`E/`, `E@`) are for Solar and AlphaEclipse signs only.

## Quirks worth knowing

- **A write sent while the sign is answering a read is dropped,** with no error. On a 220C, writes sent within 50 ms of a read request were lost 3 times in 3, one sent 400 ms after it stuck, and the same writes with no read before them all stuck. The ESPHome firmware holds its writes until its once-a-minute read has been answered.
- **The first packet after opening a port can get lost** with some USB adapters (seen with a PL2303). Send a few extra NULs first, or verify important writes by reading them back. `alpha-pixels` reads back every write.
- **DTR:** many USB adapters raise DTR when the port opens, which reportedly resets some signs. `open_port()` keeps DTR low.
- **The RJ12 jack's pin 6 carries +5 V** (fused, 200 mA). Don't let it touch anything on a PC adapter. It can power an ESP32 controller; see [esphome.md](esphome.md#power-from-the-sign).
- **4-wire RJ11 phone cords don't work:** they leave out pin 1, which is ground. Use a 6-wire, straight-through cord ([wiring.md](wiring.md)).
