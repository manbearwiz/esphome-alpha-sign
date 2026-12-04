// Alpha sign protocol helpers for ESPHome lambdas (see tools/alpha.py for the Python twin).
// Packets: NUL x5, SOH, "Z00" (all sign types, address 00), STX, command, EOT.
#pragma once

#include <cstdio>
#include <cstdlib>
#include <string>

#include "esphome/components/uart/uart.h"

namespace alpha_sign {

static const char NUL = 0x00, SOH = 0x01, STX = 0x02, ETX = 0x03, EOT = 0x04, ESC = 0x1B;

struct Code {
  const char *name;
  const char *code;
};

// Display modes. Special modes are "n" + code. Names match tools/alpha.py.
static const Code MODES[] = {
    {"rotate", "a"},       {"hold", "b"},          {"flash", "c"},          {"roll-up", "e"},
    {"roll-down", "f"},    {"roll-left", "g"},     {"roll-right", "h"},     {"wipe-up", "i"},
    {"wipe-down", "j"},    {"wipe-left", "k"},     {"wipe-right", "l"},     {"scroll", "m"},
    {"auto", "o"},         {"roll-in", "p"},       {"roll-out", "q"},       {"wipe-in", "r"},
    {"wipe-out", "s"},     {"compressed-rotate", "t"},
    {"twinkle", "n0"},     {"sparkle", "n1"},      {"snow", "n2"},          {"interlock", "n3"},
    {"switch", "n4"},      {"starburst", "n7"},    {"welcome", "n8"},       {"slot-machine", "n9"},
    {"cycle-colors", "nC"}, {"thank-you", "nS"},   {"no-smoking", "nU"},    {"dont-drink-drive", "nV"},
    {"running-animal", "nW"}, {"fireworks", "nX"}, {"turbo-car", "nY"},     {"cherry-bomb", "nZ"},
};

static const Code COLORS[] = {
    {"auto", "C"},      {"red", "1"},       {"green", "2"},     {"amber", "3"},
    {"dim-red", "4"},   {"dim-green", "5"}, {"brown", "6"},     {"orange", "7"},
    {"yellow", "8"},    {"rainbow1", "9"},  {"rainbow2", "A"},  {"mix", "B"},
};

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

// Make message text safe for the sign: '|' and newlines become page breaks, '\r' is dropped,
// and anything else outside printable ASCII (control codes, UTF-8) becomes '?'.
inline std::string printable(const std::string &text) {
  std::string out;
  out.reserve(text.size());
  for (unsigned char ch : text) {
    if (ch == '|' || ch == '\n')
      out += NEW_PAGE;
    else if (ch == '\r')
      continue;
    else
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
inline void send(esphome::uart::UARTComponent *uart, const std::string &cmd) {
  std::string p(5, NUL);  // the sign detects the baud rate from leading NULs
  p += SOH;
  p += "Z00";
  p += STX;
  p += cmd;
  p += EOT;
  uart->write_array(reinterpret_cast<const uint8_t *>(p.data()), p.size());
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
