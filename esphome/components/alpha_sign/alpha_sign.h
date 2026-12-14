// Alpha sign protocol helpers for ESPHome lambdas (the Python library in src/alpha_sign is the twin).
// Packets: NUL x5, SOH, "Z00" (all sign types, address 00), STX, command, EOT.
#pragma once

#include <cctype>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>

#include "esphome/components/uart/uart.h"
#include "esphome/core/defines.h"  // ALPHA_SIGN_MODES, _COLORS, _MARKUP and _ICONS (generated)
#include "esphome/core/hal.h"      // delay()

namespace alpha_sign {

static const char NUL = 0x00, SOH = 0x01, STX = 0x02, ETX = 0x03, EOT = 0x04, ESC = 0x1B;

struct Code {
  const char *name;
  const char *code;
};

// Display modes (special modes are "n" + code), colors, and the {tags} usable in message text.
// Generated from src/alpha_sign/codes.py by this component's __init__.py, which writes them
// into defines.h as ALPHA_SIGN_MODES, ALPHA_SIGN_COLORS and ALPHA_SIGN_MARKUP.
static const Code MODES[] = ALPHA_SIGN_MODES;
static const Code COLORS[] = ALPHA_SIGN_COLORS;
static const Code MARKUP[] = ALPHA_SIGN_MARKUP;
// Icons for {icon:NAME}: {file label, pixel rows each ending in '\r'}, from codes.icon_files().
static const Code ICONS[] = ALPHA_SIGN_ICONS;
static const size_t ICON_COUNT = sizeof(ICONS) / sizeof(ICONS[0]);

template<size_t N> const char *lookup(const Code (&table)[N], const std::string &name, const char *fallback) {
  for (const auto &c : table)
    if (name == c.name)
      return c.code;
  return fallback;
}

template<size_t N> bool known(const Code (&table)[N], const std::string &name) {
  for (const auto &c : table)
    if (name == c.name)
      return true;
  return false;
}

inline bool is_mode(const std::string &name) { return known(MODES, name); }
inline bool is_color(const std::string &name) { return known(COLORS, name); }

static const char NEW_PAGE = 0x0C;  // start the next screenful (its own centered page)

// Turn message text into bytes for the sign (same rules as alpha_sign.protocol.printable):
// {tags} from MARKUP become control codes ("{red}HOT {green}DOGS", "{flash}SALE{/flash}") and
// unknown {tags} stay as text; '|' and newlines become page breaks; '\r' is dropped; anything
// else outside printable ASCII (control codes, UTF-8) becomes '?'.
inline std::string printable(const std::string &text) {
  std::string out;
  out.reserve(text.size());
  for (size_t i = 0; i < text.size(); i++) {
    unsigned char ch = text[i];
    if (ch == '{') {
      size_t end = text.find('}', i + 1);
      const char *code = end == std::string::npos ? nullptr : lookup(MARKUP, text.substr(i + 1, end - i - 1), nullptr);
      if (code != nullptr) {
        out += code;
        i = end;
        continue;
      }
    }
    if (ch == '|' || ch == '\n')
      out += NEW_PAGE;
    else if (ch != '\r')
      out += (ch >= 0x20 && ch <= 0x7E) ? static_cast<char>(ch) : '?';
  }
  return out;
}

// --- commands (the bytes between STX and EOT) ---------------------------------
inline std::string write_text(const std::string &text, const std::string &mode, const std::string &color,
                              char label = 'A') {
  std::string cmd = "A";
  cmd += label;
  cmd += ESC;
  cmd += ' ';  // position: middle line
  cmd += lookup(MODES, mode, "a");
  cmd += '\x1C';  // color code follows
  cmd += lookup(COLORS, color, "C");
  cmd += printable(text);
  return cmd;
}

// The priority TEXT file (label '0') always exists and needs no memory setup. While it holds a
// message the sign shows only that; clearing it brings back the normal message (file A).
static const char PRIORITY = '0';
static const size_t PRIORITY_SIZE = 125;

inline std::string write_priority(const std::string &text, const std::string &mode, const std::string &color) {
  std::string cmd = write_text(text, mode, color, PRIORITY);
  if (cmd.size() > 2 + PRIORITY_SIZE)  // "A0" + up to 125 bytes
    cmd.resize(2 + PRIORITY_SIZE);
  return cmd;
}

inline std::string clear_priority() { return std::string("A") + PRIORITY; }

// STRING files "1" to "3" hold the Value 1 to 3 entities. Message text shows one with {value1}
// to {value3} (from MARKUP), and rewriting a STRING changes it in place, without the blank and
// restart that rewriting the TEXT file causes.
static const char VALUE_LABELS[] = "123";
static const size_t VALUE_SIZE = 125;  // the most a STRING file can hold

// An icon's size: rows = its CRs, columns = the length of its first row.
inline size_t icon_rows(const char *pixels) {
  size_t n = 0;
  for (const char *c = pixels; *c; c++)
    n += *c == '\r';
  return n;
}
inline size_t icon_cols(const char *pixels) { return strchr(pixels, '\r') - pixels; }

// The sign's file table: TEXT file A (256 bytes, always shown), the value STRING files (locked,
// VALUE_SIZE bytes) and a 3-color SMALL DOTS PICTURE file per icon. This erases every file, so
// everything has to be written again.
inline std::string memory_config() {
  char entry[11];  // "BL" + size in 4 hex digits + "0000"
  snprintf(entry, sizeof(entry), "BL%04X0000", static_cast<unsigned>(VALUE_SIZE));
  std::string cmd = "E$AAU0100FF00";
  for (const char *label = VALUE_LABELS; *label; label++) {
    cmd += *label;
    cmd += entry;
  }
  for (const auto &icon : ICONS) {
    char dots[24];  // "DU" + rows and columns in 2 hex digits each + "2000" (3 colors)
    snprintf(dots, sizeof(dots), "DU%02X%02X2000", static_cast<unsigned>(icon_rows(icon.code)),
             static_cast<unsigned>(icon_cols(icon.code)));
    cmd += icon.name;
    cmd += dots;
  }
  return cmd;
}

// Not sent: send() waits 100 ms here. The manual asks for that gap between a picture's size
// and its pixel rows. 0xFF never appears in a real command, which is 7-bit ASCII.
static const char PAUSE = '\xFF';

// Write icon number i (0 to ICON_COUNT - 1) to its SMALL DOTS PICTURE file. The sign goes blank
// until it's written, so this is for setup.
inline std::string write_icon(size_t i) {
  const Code &icon = ICONS[i];
  char size[16];  // rows and columns, 2 hex digits each
  snprintf(size, sizeof(size), "%02X%02X", static_cast<unsigned>(icon_rows(icon.code)),
           static_cast<unsigned>(icon_cols(icon.code)));
  return std::string("I") + icon.name + size + PAUSE + icon.code;
}

// Read icon number i back, to check it stuck: right after a new file table the sign drops some
// picture writes (on a 220C, everything after the 8th when they came 0.3 s apart).
inline std::string read_icon(size_t i) { return std::string("J") + ICONS[i].name; }

// Whether `data` (a parsed reply to read_icon(i)) holds the picture, not an empty file.
inline bool icon_stuck(size_t i, const std::string &data) {
  return data.size() > 6 && data[0] == 'I' && data.compare(1, 1, ICONS[i].name) == 0;
}

// A STRING holds plain characters only: no tags or page breaks. Anything outside printable
// ASCII becomes '?'.
inline std::string write_string(char label, const std::string &text) {
  std::string cmd = "G";
  cmd += label;
  for (size_t i = 0; i < text.size() && i < VALUE_SIZE; i++) {
    unsigned char ch = text[i];
    cmd += (ch >= 0x20 && ch <= 0x7E) ? static_cast<char>(ch) : '?';
  }
  return cmd;
}

inline std::string set_time(int hour, int minute) {
  char buf[8];
  snprintf(buf, sizeof(buf), "E %02d%02d", hour, minute);
  return buf;
}

inline std::string set_date(int month, int day, int year) {
  char buf[12];
  snprintf(buf, sizeof(buf), "E;%02d%02d%02d", month, day, year % 100);
  return buf;
}

// day_of_week: 1 = Sunday ... 7 = Saturday (same as ESPHome's ESPTime).
inline std::string set_day_of_week(int day_of_week) { return std::string("E&") + static_cast<char>('0' + day_of_week); }

inline std::string speaker(bool on) { return on ? "E!00" : "E!FF"; }

inline std::string beep() { return "E(1"; }  // three short beeps (loud)

inline std::string read_date() { return "F;"; }

// The date a 220C wakes up with after losing power (its clock has no battery).
static const char *const POWER_ON_DATE = "010198";

// --- transport -------------------------------------------------------------------
// A PAUSE in cmd isn't sent: the packet stops there for 100 ms (it blocks, so only icons use it).
inline void send(esphome::uart::UARTComponent *uart, const std::string &cmd) {
  std::string p(5, NUL);  // the sign detects the baud rate from leading NULs
  p += SOH;
  p += "Z00";
  p += STX;
  p += cmd;
  p += EOT;
  size_t start = 0;
  for (size_t pause = p.find(PAUSE); pause != std::string::npos; pause = p.find(PAUSE, start)) {
    uart->write_array(reinterpret_cast<const uint8_t *>(p.data()) + start, pause - start);
    uart->flush();
    esphome::delay(100);
    start = pause + 1;
  }
  uart->write_array(reinterpret_cast<const uint8_t *>(p.data()) + start, p.size() - start);
  uart->flush();
}

// Read and return everything waiting in the receive buffer.
inline std::string drain(esphome::uart::UARTComponent *uart) {
  std::string out;
  uint8_t b;
  while (uart->available() && uart->read_byte(&b))
    out += static_cast<char>(b);
  return out;
}

// For the send_command debugging action: "\xHH" in text becomes that byte ("\x1B" is ESC,
// "\xFF" a PAUSE); escape() does the reverse, for showing a reply.
inline std::string unescape(const std::string &text) {
  std::string out;
  for (size_t i = 0; i < text.size(); i++) {
    if (text[i] == '\\' && i + 3 < text.size() && text[i + 1] == 'x' && isxdigit(text[i + 2]) &&
        isxdigit(text[i + 3])) {
      out += static_cast<char>(strtoul(text.substr(i + 2, 2).c_str(), nullptr, 16));
      i += 3;
    } else {
      out += text[i];
    }
  }
  return out;
}

inline std::string escape(const std::string &data) {
  std::string out;
  for (unsigned char ch : data) {
    if (ch >= 0x20 && ch <= 0x7E && ch != '\\') {
      out += static_cast<char>(ch);
    } else {
      char hex[5];
      snprintf(hex, sizeof(hex), "\\x%02X", ch);
      out += hex;
    }
  }
  return out;
}

// Parse the last reply in `raw`: NULs, SOH "000" STX data ETX cccc EOT, where cccc is the
// hex sum of the bytes from STX through ETX. Returns true and sets `data` if the checksum matches.
inline bool parse_reply(const std::string &raw, std::string &data) {
  auto soh = raw.rfind(SOH);
  if (soh == std::string::npos)
    return false;
  auto stx = raw.find(STX, soh);
  if (stx == std::string::npos)
    return false;
  auto etx = raw.find(ETX, stx);
  if (etx == std::string::npos || etx + 5 > raw.size())
    return false;
  unsigned sum = 0;
  for (size_t i = stx; i <= etx; i++)
    sum += static_cast<uint8_t>(raw[i]);
  unsigned got = strtoul(raw.substr(etx + 1, 4).c_str(), nullptr, 16);
  if ((sum & 0xFFFF) != got)
    return false;
  data = raw.substr(stx + 1, etx - stx - 1);
  return true;
}

}  // namespace alpha_sign
