# ESPHome and Home Assistant

An ESP32 running ESPHome sits on the back of the sign, joins your Wi-Fi, and shows up in Home Assistant with a message box, mode and color pickers, and actions you can call from automations. One ESP32 per sign.

## Hardware

The sign's jack carries both RS-485 and RS-232, and either works.

**RS-485** is the simplest to build:

- **Seeed XIAO ESP32-C6** with pre-soldered headers. Small, cheap, and has a connector for an external antenna.
- **Seeed RS485 expansion board for XIAO** (V1.2). The XIAO plugs into it.
- A short 6-wire RJ12 cord with one plug cut off; three wires go in the board's screw terminals ([wiring](wiring.md#rs-485-from-a-xiao-esp32-c6)).

The config needs [one more file](#rs-485) for it.

**RS-232** has had the most testing, and costs about $15 per sign:

- **Seeed XIAO ESP32-C6**, as above.
- **Adafruit RS232 Pal** (a MAX3232E level shifter). Any 3.3 V MAX3232 module works.
- **SparkFun RJ11 breakout** with its 6-pin jack, and a short 6-wire straight-through RJ12 cord.
- **1000 µF 16 V capacitor**, if you power it from the sign (below).

RS-232 wiring is in [wiring.md](wiring.md#from-an-esp32-or-a-raspberry-pis-gpio-uart); a soldered layout is in [perfboard.md](perfboard.md); part numbers and alternatives are in [parts.md](parts.md).

[Other ESP32 boards](#other-esp32-boards) work too. Avoid the ESP8266, which has only one usable UART.

## Install

The config comes in two parts:

- [esphome/alpha-sign.yaml](../esphome/alpha-sign.yaml) is a **remote package** with all the logic. Your device pulls it from this repo, so fixes reach your sign the next time you click Install.
- [esphome/example-device.yaml](../esphome/example-device.yaml) is the short file you paste into the dashboard: a name, Wi-Fi, an API key and a pointer to the package.

1. In the ESPHome dashboard, create a device and replace its YAML with `example-device.yaml`. Change `name` and `friendly_name`.
2. Add `wifi_ssid`, `wifi_password` and `alpha_sign_api_key` to your ESPHome secrets ([secrets.yaml.example](../esphome/secrets.yaml.example) shows how to generate a key).
3. Flash it once over USB (Install → Plug into this computer). After that, updates go over Wi-Fi.
4. Home Assistant finds the device; adopt it with the API key.

Anything you add to your device YAML overrides the package, for example other UART pins:

```yaml
uart:
  tx_pin: D8
  rx_pin: D9
```

For more signs, add one device per sign, each with its own `name`.

### RS-485

The package is set up for the RS-232 wiring. For Seeed's RS485 expansion board, add [esphome/rs485.yaml](../esphome/rs485.yaml) to your device's package, after `alpha-sign.yaml`:

```yaml
    files: [esphome/alpha-sign.yaml, esphome/rs485.yaml]
```

The order matters: listed first, it's silently ignored. It only moves the UART to the pins that board uses. Everything else is the same. With a different RS-485 board, set the pins in your device YAML as above. If the board needs a direction (DE) pin, add `flow_control_pin` under `uart:`.

### Other ESP32 boards

You don't need to fork the repo. Change the board and pins in your device YAML, and drop what only the XIAO ESP32-C6 has. This is for a classic ESP32 DevKit (it compiles, but hasn't been run on a sign):

```yaml
esp32:
  board: esp32dev
logger:
  hardware_uart: UART0
uart:
  tx_pin: GPIO17
  rx_pin: GPIO16
switch: # the XIAO's antenna switch
  - id: !remove rf_switch_enable
  - id: !remove external_antenna
binary_sensor:
  - id: !extend boot_button
    pin:
      number: GPIO0
```

### Pinning a version, or using a fork

By default your device follows this repo's `master`. The package has two halves, the YAML and its C++ helpers, so to pin a version or use a fork, set both to the same place:

```yaml
substitutions:
  alpha_sign_source: github://YOUR-NAME/esphome-alpha-sign@YOUR-REF # the C++ helpers

packages:
  alpha_sign:
    url: https://github.com/YOUR-NAME/esphome-alpha-sign # the YAML
    ref: YOUR-REF # a branch, a tag or a full commit hash
```

### Debugging tools

[esphome/debug.yaml](../esphome/debug.yaml) adds a `send_command` action that sends the sign any [protocol command](protocol-notes.md) and a **Sign reply** sensor that shows its answer. They're for checking what the sign actually stored: for example, `B0` reads the priority file and `F$` the file table. To add them, list the file in your device's package:

```yaml
    files: [esphome/alpha-sign.yaml, esphome/debug.yaml]
```

Nothing runs until you call the action, so it's fine to leave them in. The only standing cost is under 1 KB of RAM for a larger receive buffer.

## What you get in Home Assistant

| Entity | What it does |
|---|---|
| **Message** (text) | What the sign shows. `\|` or a newline starts a new page, and [tags](#styling-text) like `{red}` style it. Up to 250 characters of printable ASCII; anything else shows as `?`. |
| **Value 1**, **Value 2**, **Value 3** (text) | Values that change often, like a temperature or the song playing. The Message box shows them with `{value1}` to `{value3}`, and changing one updates the sign in place, with no blank and no restart of the pages. Up to 125 characters, no tags. |
| **Mode**, **Color** (selects) | How the message is shown. Changing either re-sends the message. |
| **Display** (switch) | Off blanks the sign; on brings the message back. The 220C has no standby mode, but the LEDs are most of its power draw. |
| **Speaker** (switch) | Off by default. Needed for beeps. |
| **Sign online** (binary sensor) | The ESP32 reads the sign's date every 60 s; off means no valid reply. |
| **Button** (event) | Fires `press` when the XIAO's BOOT button is pressed. The press also [dismisses a timed message](#timed-messages-and-the-display-switch) on the sign. |
| Send test message, Sync clock, Beep, Restart (buttons) | |
| Wi-Fi signal, Uptime, Reset reason (diagnostics) | Uptime and Reset reason make brownouts visible when powered from the sign. |
| External antenna (config switch) | Switches the XIAO to its U.FL antenna connector. |

The examples below use the entity IDs you get with the package's default names (`switch.alpha_sign_display`, `text.alpha_sign_value_1`, …). If you renamed the device in Home Assistant, or it had another name before, yours may differ: check under Settings → Devices & services → Entities.

The device also keeps the sign's clock set from Home Assistant's time: on connect, every hour, and right after a power cut. The sign loses its clock and turns its speaker back on whenever it loses power; the ESP32 notices (the date reads 01/01/98) and restores both.

## Automations

The device adds three actions, named after the device (these are for `name: alpha-sign`):

```yaml
# Flash "DOORBELL" in red for 30 seconds, then go back to the Message box's text
action: esphome.alpha_sign_show_message
data:
  message: DOORBELL
  mode: flash      # optional; default = the Mode select
  color: red       # optional; default = the Color select
  seconds: 30      # optional; on top of the Message box for this long. 0 (default) = replace the Message box
```

```yaml
action: esphome.alpha_sign_clear_message   # end a timed message now
```

```yaml
action: esphome.alpha_sign_beep   # three loud beeps; needs the Speaker switch on
```

Only `message` is required. An unknown mode or color falls back to rotate / auto and logs a warning.

- **Modes:** rotate, hold, flash, scroll, roll-up, roll-down, roll-left, roll-right, wipe-up, wipe-down, wipe-left, wipe-right, auto, roll-in, roll-out, wipe-in, wipe-out, compressed-rotate, and the special effects twinkle, sparkle, snow, interlock, switch, slide, spray, starburst, welcome, slot-machine, cycle-colors, thank-you, no-smoking, dont-drink-drive, running-animal, fireworks, turbo-car, cherry-bomb. (The 220C shows slide and spray as cycle-colors.)
- **Colors:** auto, red, green, amber, dim-red, dim-green, brown, orange, yellow, rainbow1, rainbow2, mix.

### Styling text

Tags inside the text change color or style partway through a message, in the Message box and in `show_message`:

| Tag | Effect |
|---|---|
| `{red}`, `{green}`, `{amber}`, … (any color name) | Color of what follows |
| `{flash}` … `{/flash}` | Flashing characters |
| `{wide}` … `{/wide}` | Double-width characters |
| `{speed1}` … `{speed5}` | Effect speed, slowest to fastest (4 is the default). In hold mode, slower also means each page stays up longer. |
| `{mode:snow}`, `{mode:starburst}`, … (any mode name) | Starts a new section shown with that mode, like a page break with its own effect |
| `{time}` | The sign's clock |
| `{value1}`, `{value2}`, `{value3}` | The Value 1 to 3 entities |
| `{icon:sun}`, `{icon:rain}`, … | A small picture; see [Icons](#icons) |
| `{nohold}` | No pause after the mode's effect |

For example `{red}HOT {green}DOGS`, `{amber}OPEN{flash}!{/flash}` or `{green}OPEN{mode:snow}{red}BRR`. Unknown tags show as typed. The Mode select sets the mode of the first section; after the last, the sign starts over from the first.

#### Icons

The firmware stores these pictures in the sign when it starts (about half a minute, one at a time), and `{icon:NAME}` shows one in the middle of a line, like `{icon:sun}28F`. They're 7 pixels tall, the height of the 220C.

![The icons: sun, moon, partly, cloud, rain, pouring, snow, sleet, storm, fog, wind, alert, and arrows in 8 directions](icons.svg)

The arrows are `arrow-up`, `arrow-up-right`, `arrow-right` and so on around to `arrow-up-left`. Home Assistant's weather conditions work as names too (`sunny`, `clear-night`, `partlycloudy`, `cloudy`, `rainy`, `snowy`, `snowy-rainy`, `hail`, `lightning`, `lightning-rainy`, `windy`, `windy-variant` and `exceptional`), so a template can write `{icon:{{ states('weather.forecast_home') }}}`. An unknown name shows as typed. The pictures live in `src/alpha_sign/codes.py`; [tools/icon_sheet.py](../tools/icon_sheet.py) redraws this sheet after a change.

This works on the 220C, in the middle of a line of text.

### Timed messages and the Display switch

Both use the sign's **priority file**, a built-in message slot that shows on top of everything else and needs no setup. Clearing it brings back the normal message, so the Message box's text is never rewritten.

- A timed `show_message` (with `seconds`) goes in the priority file, and is cleared when the time is up, or by `clear_message`.
- The Display switch, when off, puts a blank page in the priority file. Message box, Mode and Color changes still go to the sign, out of sight, and appear when you turn it back on.
- A timed `show_message` while the display is off shows, then goes back to blank. An untimed one replaces the Message box and turns the display back on.

Only one timed message shows at a time: a new one replaces the last, and `clear_message` clears whichever is showing.

Pressing the XIAO's **BOOT** button does the same as `clear_message`, right on the device, so it works even when Home Assistant is down. It also fires the Button event, so an automation can mark whatever the alert was about as done (see the laundry example below). Don't hold BOOT while the board powers up or restarts: that starts it in flashing mode.

The priority file is in the protocol manual for every Alpha sign, and it works on the 220C. `alpha-send "TEST" --priority` and `alpha-send --clear-priority` try it from a PC.

Blank the sign at bedtime. Here bedtime starts when everyone who's home has their phone on its charger in the evening, and ends when one of them unplugs. Put that in one **Bedtime** helper so other automations can use it too, and a new phone means editing one line. Under Settings → Devices & services → Helpers → Template → Binary sensor, name it **Bedtime**, with this state template:

```jinja
{#- Bedtime starts once everyone who's home has their phone plugged in
    between 8 PM and 4 AM, and lasts until one of them unplugs. -#}
{%- set people = {
  'person.person_1': 'sensor.phone_1_charger_type',
  'person.person_2': 'sensor.phone_2_charger_type',
} -%}
{%- set ns = namespace(home=0, plugged=0) -%}
{%- for person, charger in people.items() if is_state(person, 'home') -%}
  {%- set ns.home = ns.home + 1 -%}
  {%- if states(charger) != 'none' %}{% set ns.plugged = ns.plugged + 1 %}{% endif -%}
{%- endfor -%}
{%- set everyone_plugged_in = ns.home > 0 and ns.plugged == ns.home -%}
{%- set evening = now().hour >= 20 or now().hour < 4 -%}
{{ everyone_plugged_in and (evening or this.state == 'on') }}
```

It uses the Home Assistant Companion app's `charger_type` sensors, because `is_charging` can turn off while a phone is still plugged in, for example when it pauses charging at 80%. Someone who's away doesn't hold up bedtime, and a phone charging during the day doesn't start it. Once bedtime starts, `this.state` keeps it on past 4 AM until someone unplugs.

Then one automation turns the sign off five minutes into bedtime and back on when it ends. Add other things to turn off, like lamps, to the same action:

```yaml
alias: Bedtime
mode: queued
triggers:
  - trigger: state
    entity_id: binary_sensor.bedtime
    to: "on"
    for: { minutes: 5 }
    id: start
  - trigger: state
    entity_id: binary_sensor.bedtime
    from: "on"
    to: "off"
    id: end
actions:
  - choose:
      - conditions:
          - condition: trigger
            id: start
        sequence:
          - action: switch.turn_off
            target:
              entity_id: switch.alpha_sign_display
      - conditions:
          - condition: trigger
            id: end
          - condition: state
            entity_id: switch.alpha_sign_display
            state: "off"
        sequence:
          - action: switch.turn_on
            target:
              entity_id: switch.alpha_sign_display
```

For a fixed bedtime instead, trigger on `time` (`at: "23:00:00"`) and turn the Display off.

### A dashboard with alerts

A pattern that works well: the Message box holds a dashboard that the sign pages through by itself, with the Mode select on **hold**, so Home Assistant doesn't need a rotation timer. The dashboard's live numbers go in the Value entities, so updating them doesn't blank the sign or restart the pages. Alerts are timed `show_message`s on top, and `clear_message` ends them.

This dashboard shows the weather on one page (a [weather icon](#icons), `28F`, then an arrow for where the wind is blowing and `12-20MPH`, sustained and gusts), the song playing on a speaker, and a Christmas countdown in December. `weather.forecast_home` is the Met.no weather that Home Assistant sets up by default; any weather entity works. Set the Mode select to **hold** first, then run the automation once from its menu (⋮ → Run actions) so the dashboard shows right away:

```yaml
alias: Sign dashboard
mode: queued
triggers:
  - trigger: state
    entity_id: weather.forecast_home # any change, attributes included
  - trigger: time
    at: "00:00:05" # a new day for the countdown
  - trigger: homeassistant
    event: start
  - trigger: state
    entity_id: binary_sensor.alpha_sign_sign_online
    to: "on" # back after a power cut
  - trigger: state
    entity_id: media_player.kitchen_speaker # play, pause, and each new song
variables:
  w: weather.forecast_home
  p: media_player.kitchen_speaker
  facing: 270 # the compass direction you face when you read the sign (270 = west)
  # The temperature; the condition's icon is in the Message, since Values can't hold tags.
  weather_text: >-
    {%- if has_value(w) -%}
    {{ state_attr(w, 'temperature') | round(0) | int }}{{ (state_attr(w, 'temperature_unit') or 'F') | replace('°', '') }}
    {%- else -%}NO WEATHER{%- endif -%}
  # An arrow pointing where the wind is blowing, as you see it facing `facing`: the bearing is
  # where it comes from, so +180.
  wind_arrow: >-
    {%- set b = state_attr(w, 'wind_bearing') -%}
    {%- if b is number -%}
    {%- set arrows = ['up', 'up-right', 'right', 'down-right', 'down', 'down-left', 'left', 'up-left'] -%}
    {icon:arrow-{{ arrows[((b + 180 - facing) % 360 / 45) | round(0) | int % 8] }}}
    {%- endif -%}
  wind_text: >-
    {%- set s = state_attr(w, 'wind_speed') -%}
    {%- set g = state_attr(w, 'wind_gust_speed') -%}
    {%- if s is number -%}
    {{ s | round(0) | int }}{% if g is number and g > s %}-{{ g | round(0) | int }}{% endif %}{{ (state_attr(w, 'wind_speed_unit') or '') | upper | replace(' ', '') }}
    {%- endif -%}
  # "Title - Artist" while the speaker plays, with version suffixes (" - 2005", " - Remastered")
  # dropped, curly quotes and dashes straightened, and accents removed (é to e).
  song_text: >-
    {%- if is_state(p, 'playing') and state_attr(p, 'media_title') -%}
    {%- set title = state_attr(p, 'media_title')
      | replace('’', "'") | replace('‘', "'") | replace('“', '"') | replace('”', '"')
      | replace('–', '-') | replace('—', '-') | replace('…', '...')
      | regex_replace('\s+-\s+(\d{4}|[^-]*(remaster|version|edit|mix|live|mono|stereo)[^-]*)$', '', ignorecase=true) -%}
    {%- set artist = state_attr(p, 'media_artist') -%}
    {%- set text = title ~ (' - ' ~ artist if artist else '') -%}
    {%- for ch in text %}{{ ch if ch is match('[ -~]') else ch | slugify }}{% endfor -%}
    {%- endif -%}
  message: >-
    {%- set days = (now().replace(month=12, day=25).date() - now().date()).days -%}
    {speed1}{amber}{% if has_value(w) %}{icon:{{ states(w) }}} {% endif %}{value1}
    {%- if wind_text %} {{ wind_arrow }}{value2}{% endif -%}
    {%- if song_text %}{mode:scroll}{speed3}{orange}{value3}{% endif -%}
    {%- if now().month == 12 and days > 1 %}{mode:snow}{speed1}{green}{{ days }} DAYS TO XMAS
    {%- elif days == 1 %}{mode:snow}{speed1}{green}1 DAY TO XMAS
    {%- elif days == 0 %}{mode:starburst}{speed1}{rainbow1}MERRY CHRISTMAS!{% endif -%}
actions:
  # Only send what changed: the values update in place, but a new Message blanks the sign briefly.
  - if: "{{ states('text.alpha_sign_value_1') != weather_text }}"
    then:
      - action: text.set_value
        target: { entity_id: text.alpha_sign_value_1 }
        data: { value: "{{ weather_text }}" }
  - if: "{{ states('text.alpha_sign_value_2') != wind_text }}"
    then:
      - action: text.set_value
        target: { entity_id: text.alpha_sign_value_2 }
        data: { value: "{{ wind_text }}" }
  - if: "{{ song_text and states('text.alpha_sign_value_3') != song_text }}"
    then:
      - action: text.set_value
        target: { entity_id: text.alpha_sign_value_3 }
        data: { value: "{{ song_text[:125] }}" }
  - if: "{{ states('text.alpha_sign_message') != message }}"
    then:
      - action: text.set_value
        target: { entity_id: text.alpha_sign_message }
        data: { value: "{{ message }}" }
```

The sign shows anything outside plain ASCII as `?`, so it's `28F`, not `28°F`. A page fits about 20 characters in hold mode. `{speed1}` keeps each page up longer, the countdown snows in with `{mode:snow}`, and the icons only rewrite the Message when the condition or the wind's direction (to the nearest 45°) changes. While the kitchen speaker plays, the song scrolls by between the weather and the countdown; a new song updates Value 3 in place, and only starting or stopping the music rewrites the Message.

An alert driven by a toggle helper. Create one under Settings → Devices & services → Helpers → Toggle, named **Laundry done** (`input_boolean.laundry_done`), and have your washer automations set it:

```yaml
# When a load starts (clears a leftover alert from the last load)
- action: input_boolean.turn_off
  target: { entity_id: input_boolean.laundry_done }
# When a load finishes
- action: input_boolean.turn_on
  target: { entity_id: input_boolean.laundry_done }
# When it's emptied, e.g. from a "Mark as emptied" notification action
- action: input_boolean.turn_off
  target: { entity_id: input_boolean.laundry_done }
```

Then this automation shows the alert while the helper is on. The 4-hour `seconds` is a failsafe in case the helper never turns off. The display and Sign online triggers show the alert again if the sign was blanked or restarted while it was up, and pressing the button on the XIAO turns the helper off:

```yaml
alias: Sign laundry alert
mode: queued
triggers:
  - trigger: state
    entity_id: input_boolean.laundry_done
    to: "on"
  - trigger: state
    entity_id: input_boolean.laundry_done
    to: "off"
    id: clear
  - trigger: state
    entity_id: switch.alpha_sign_display
    to: "on"
  - trigger: state
    entity_id: binary_sensor.alpha_sign_sign_online
    to: "on"
  - trigger: state
    entity_id: event.alpha_sign_button
    not_from: [unavailable, unknown]
    not_to: [unavailable, unknown]
    id: button
actions:
  - choose:
      - conditions:
          - condition: trigger
            id: clear
        sequence:
          - action: esphome.alpha_sign_clear_message
      - conditions:
          - condition: trigger
            id: button
        sequence:
          - action: input_boolean.turn_off
            target: { entity_id: input_boolean.laundry_done }
      - conditions:
          - condition: state
            entity_id: input_boolean.laundry_done
            state: "on"
        sequence:
          - action: esphome.alpha_sign_show_message
            data:
              message: LAUNDRY DONE!
              mode: hold
              color: green
              seconds: 14400
```

## Power from the sign

The sign's RJ12 pin 6 supplies +5 V (fused, 200 mA), which can power the ESP32, so each sign needs just one cable. It works on both builds:

- **RS-232 build**, with a 1000 µF capacitor: has run a 220C this way long-term.
- **RS-485 build** on Seeed's board, with no added capacitor: ran a 220C through several minutes of solid amber (117 of 120 columns), including a firmware update over Wi-Fi, with no unexpected resets.

**On Seeed's RS485 board (V1.2):**

- Set the board's 5V switch to **IN**.
- Wire RJ12 pin 6 to the **5V** screw terminal, not the 12V one next to it.

**On the RS-232 build:** wire RJ12 pin 6 to the XIAO's **5V** pin, and a **1000 µF capacitor** across 5V and GND with its **stripe (−) to ground**. It covers the Wi-Fi transmit bursts, which briefly draw more than the sign's 200 mA.

**On either build:**

- **Don't plug USB into the XIAO while it's connected to the sign.** On the RS-232 build, the XIAO's 5V pin is tied to USB power, so the PC and the sign would feed each other. Seeed's schematic shows a diode at the 5V terminal that should prevent this with the switch on IN, but that hasn't been tested. Flash over USB first with the sign cable unplugged; after that, update over Wi-Fi.
- **Power up in this order:** connect the cord while the sign is unplugged from the wall, then plug the sign in. Hot-plugging a discharged 1000 µF capacitor onto pin 6 draws a current spike that could trip the sign's fuse.
- **If it browns out** (Uptime keeps resetting; Reset reason may say Brownout or just power-on): on Seeed's board, add a 1000 µF capacitor across the 5V and GND terminals. On either build, you can also add `wifi: output_power: 10dB` and `power_save_mode: light` to your device YAML, or power the ESP32 from USB instead.

If the fuse does trip, data still works and nothing is damaged, but that sign then needs USB power if the fuse isn't self-resetting.

## How it's built

- The YAML package does almost everything with ESPHome's standard building blocks: template entities, scripts, an interval and Home Assistant time.
- The [alpha_sign component](../esphome/components/alpha_sign) is a small C++ header with the protocol helpers the lambdas call: packet framing, checksums and text cleanup.
- At boot, and after the sign loses power, the ESP32 sets up the sign's files: TEXT file A for the Message box and three STRING files for the Values. That erases whatever the sign had stored, so it then sends the Message box, the Values, the Display state, the clock and the Speaker setting again.
- The mode and color tables aren't written in C++. At compile time, the component's `__init__.py` reads them from the Python library's [codes.py](../src/alpha_sign/codes.py) and generates them, so there's one copy for both.
