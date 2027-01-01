// Everything the quest display shows, and the messages that choose it.
// Canvas is the LovyanGFX sprite (quest_display.ino).
#pragma once

#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// The canvas has 16 palette colors; draw calls take one of these, and each
// screen sets what INK_MAIN, INK_SHADE and INK_DARK are (usePalette).
enum {
  INK_BLACK, INK_MAIN, INK_SHADE, INK_DARK, INK_WHITE,
  INK_GREEN, INK_RED, INK_AMBER, INK_GREY,
  INK_FADE,             // the first of FADES more, for a scene's own shades
  FADES = 7
};

struct QuestInfo {
  const char* key;    // as in QUESTS, modes/quests/code/quests.py
  const char* line1;  // the title, on the intro
  const char* line2;
  uint32_t color;     // the quest's color in QUESTS
};

const QuestInfo QUESTS[] = {
    {"hack", "TERMINAL", "HACK", 0x00FF40},
    {"lockpick", "LOCK", "PICK", 0xFFE000},
    {"sneak", "SNEAK", "ATTACK", 0x3040FF},
    {"fat_man", "FAT", "MAN", 0xFF4400},
    {"caravan", "CARAVAN", "RUN", 0xFF9900},
    {"water_chip", "WATER", "CHIP", 0x00FFEE},
    {"ghouls", "GHOUL", "HORDE", 0xB0FF40},
    {"settlement", "DEFEND", "THE TOWN", 0xFF00AA},
};
const int QUEST_COUNT = sizeof(QUESTS) / sizeof(QUESTS[0]);

const int C = 120;                // the middle of the display
const uint32_t RESULT_MS = 3000;  // how a quest ended stays up this long

// ---- drawing helpers ----------------------------------------------------

inline uint32_t dim(uint32_t rgb, float level) {
  uint32_t r = ((rgb >> 16) & 255) * level;
  uint32_t g = ((rgb >> 8) & 255) * level;
  uint32_t b = (rgb & 255) * level;
  return (r << 16) | (g << 8) | b;
}

inline void setColor(Canvas& c, int index, uint32_t rgb) {
  c.setPaletteColor(index, (uint8_t)(rgb >> 16), (uint8_t)(rgb >> 8), (uint8_t)rgb);
}

inline void usePalette(Canvas& c, uint32_t main, float level = 1) {
  setColor(c, INK_BLACK, 0);
  setColor(c, INK_MAIN, dim(main, level));
  setColor(c, INK_SHADE, dim(main, level * .45f));
  setColor(c, INK_DARK, dim(main, level * .16f));
  setColor(c, INK_WHITE, dim(0xFFFFFF, level));
  setColor(c, INK_GREEN, dim(0x00FF40, level));
  setColor(c, INK_RED, dim(0xFF2000, level));
  setColor(c, INK_AMBER, dim(0xFFB000, level));
  setColor(c, INK_GREY, dim(0x505050, level));
}

// Part of the ring round the edge, in fractions of a turn from the top.
inline void ring(Canvas& c, float from, float to, int color) {
  if (to - from < .002f) return;
  if (to - from > .998f) {
    c.fillArc(C, C, 106, 119, 0.0f, 360.0f, color);
    return;
  }
  c.fillArc(C, C, 106, 119, from * 360 - 90, to * 360 - 90, color);
}

inline void thickLine(Canvas& c, float x0, float y0, float x1, float y1,
                      float width, int color) {
  float length = sqrtf((x1 - x0) * (x1 - x0) + (y1 - y0) * (y1 - y0));
  if (length > 0) {
    float dx = (y1 - y0) / length * width / 2, dy = (x0 - x1) / length * width / 2;
    c.fillTriangle(x0 + dx, y0 + dy, x0 - dx, y0 - dy, x1 + dx, y1 + dy, color);
    c.fillTriangle(x0 - dx, y0 - dy, x1 + dx, y1 + dy, x1 - dx, y1 - dy, color);
  }
  c.fillCircle(x0, y0, width / 2, color);
  c.fillCircle(x1, y1, width / 2, color);
}

inline void text(Canvas& c, const char* s, int y, const lgfx::IFont* font, int color,
                 float size = 1, int x = C) {
  c.setFont(font);
  c.setTextSize(size);
  c.setTextDatum(textdatum_t::middle_center);
  c.setTextColor(color);
  c.drawString(s, x, y);
}

inline void title(Canvas& c, const QuestInfo& q) {
  const lgfx::IFont* big = &fonts::FreeSansBold24pt7b;
  const lgfx::IFont* small = &fonts::FreeSansBold18pt7b;
  text(c, q.line1, 94, strlen(q.line1) > 5 ? small : big, INK_MAIN);
  text(c, q.line2, 146, strlen(q.line2) > 5 ? small : big, INK_WHITE);
}

// ---- the quest icons: each fills about 80 pixels either side of the middle

inline void iconHack(Canvas& c, uint32_t t) {  // a RobCo terminal
  c.fillRoundRect(44, 50, 152, 118, 14, INK_SHADE);
  c.fillRoundRect(56, 62, 128, 94, 8, INK_BLACK);
  c.fillRoundRect(60, 66, 120, 86, 6, INK_DARK);
  c.fillRect(98, 168, 44, 12, INK_SHADE);
  c.fillRoundRect(72, 180, 96, 12, 5, INK_SHADE);
  thickLine(c, 74, 84, 92, 98, 8, INK_MAIN);  // the > prompt
  thickLine(c, 92, 98, 74, 112, 8, INK_MAIN);
  if (t / 400 % 2) c.fillRect(104, 106, 30, 9, INK_MAIN);
  c.fillRect(72, 130, 64, 7, INK_MAIN);
  c.fillRect(142, 130, 26, 7, INK_SHADE);
}

inline void iconLockpick(Canvas& c, uint32_t t) {  // a padlock
  // someone's working on it: the keyhole turns a little, then springs back
  uint32_t into = t % 2400;
  float turn = into < 900 ? .6f * into / 900 : into < 1000 ? .6f * (1000 - into) / 100 : 0;
  c.fillArc(C, 88, 30, 46, 180.0f, 360.0f, INK_SHADE);
  c.fillRect(74, 87, 17, 26, INK_SHADE);
  c.fillRect(150, 87, 17, 26, INK_SHADE);
  c.fillRoundRect(58, 106, 124, 88, 14, INK_MAIN);
  c.fillCircle(C, 140, 15, INK_BLACK);
  float cs = cosf(turn), sn = sinf(turn);
  c.fillTriangle(C, 140, C - 13 * cs - 36 * sn, 140 - 13 * sn + 36 * cs,
                 C + 13 * cs - 36 * sn, 140 + 13 * sn + 36 * cs, INK_BLACK);
}

inline void iconSneak(Canvas& c, uint32_t t) {  // the [HIDDEN] eye
  // blinks shut for a moment every three seconds
  float open = t % 3000 < 160 ? .12f : 1;
  for (int x = -66; x <= 66; x++) {
    int h = 40 * (1 - x * x / (66.0f * 66.0f)) * open;
    c.drawFastVLine(C + x, C - h, 2 * h + 1, INK_WHITE);
  }
  if (open == 1) {
    int look = 12 * sinf(t / 700.0f);
    c.fillCircle(C + look, C, 29, INK_MAIN);
    c.fillCircle(C + look, C, 13, INK_BLACK);
  }
  for (int side = -1; side <= 1; side += 2) {  // the brackets
    int x = C + side * 80;
    c.fillRect(x - 5, 70, 10, 100, INK_MAIN);
    c.fillRect(side < 0 ? x - 5 : x - 17, 70, 22, 10, INK_MAIN);
    c.fillRect(side < 0 ? x - 5 : x - 17, 160, 22, 10, INK_MAIN);
  }
}

inline void iconFatMan(Canvas& c, uint32_t t) {  // a mini nuke, nose down
  float spin = t / 25.0f;  // its trefoil goes round
  c.fillTriangle(C, 108, 72, 44, 84, 94, INK_SHADE);
  c.fillTriangle(C, 108, 168, 44, 156, 94, INK_SHADE);
  c.fillRect(78, 40, 84, 14, INK_SHADE);
  c.fillRect(110, 50, 20, 50, INK_SHADE);
  c.fillEllipse(C, 138, 44, 58, INK_MAIN);
  c.fillCircle(C, 136, 27, INK_BLACK);  // the trefoil
  for (int i = 0; i < 3; i++) {
    float a = fmodf(60 + i * 120 + spin, 360);
    c.fillArc(C, 136, 9, 24, a, a + 60, INK_AMBER);
  }
  c.fillCircle(C, 136, 5, INK_AMBER);
}

inline void iconCaravan(Canvas& c, uint32_t t) {  // a covered wagon
  c.fillArc(C, 116, 0, 64, 180.0f, 360.0f, INK_WHITE);
  for (int x = 88; x <= 152; x += 32) c.fillRect(x - 2, 62, 5, 56, INK_GREY);
  c.fillRect(46, 114, 148, 30, INK_MAIN);
  c.fillRect(46, 126, 148, 5, INK_SHADE);
  for (int side = -1; side <= 1; side += 2) {
    int x = C + side * 44;
    c.fillCircle(x, 158, 30, INK_BLACK);
    c.fillCircle(x, 158, 27, INK_MAIN);
    c.fillCircle(x, 158, 19, INK_BLACK);
    for (int i = 0; i < 3; i++) {
      float a = t / 500.0f + i * 1.0472f;
      float dx = 21 * cosf(a), dy = 21 * sinf(a);
      thickLine(c, x - dx, 158 - dy, x + dx, 158 + dy, 5, INK_MAIN);
    }
    c.fillCircle(x, 158, 6, INK_WHITE);
  }
}

inline void iconWaterChip(Canvas& c, uint32_t t) {  // a chip with a drop on it
  int pulse = t / 180 % 8;  // a signal goes round its legs
  for (int i = 0; i < 4; i++) {
    int p = 78 + i * 24;
    c.fillRect(p, 42, 12, 156, INK_SHADE);
    c.fillRect(42, p, 156, 12, INK_SHADE);
    if (pulse == i) c.fillRect(p, 42, 12, 78, INK_WHITE);
    if (pulse == 4 + i) c.fillRect(C, p, 78, 12, INK_WHITE);
  }
  c.fillRoundRect(60, 60, 120, 120, 10, INK_MAIN);
  c.fillRoundRect(68, 68, 104, 104, 6, INK_DARK);
  c.fillCircle(C, 134, 27, INK_WHITE);
  c.fillTriangle(C, 78, 96, 122, 144, 122, INK_WHITE);
}

inline void iconGhouls(Canvas& c, uint32_t t) {  // a glowing feral ghoul
  c.fillCircle(C, 104, 62, INK_MAIN);
  c.fillRoundRect(84, 130, 72, 62, 14, INK_MAIN);
  c.fillCircle(94, 112, 20, INK_BLACK);
  c.fillCircle(146, 112, 20, INK_BLACK);
  int glow = 6 + 3 * sinf(t / 250.0f);
  c.fillCircle(94, 112, glow, INK_RED);
  c.fillCircle(146, 112, glow, INK_RED);
  c.fillTriangle(C, 126, 110, 146, 130, 146, INK_BLACK);
  c.fillRoundRect(92, 156, 56, 24, 6, INK_BLACK);
  for (int i = 0; i < 4; i++) {  // a few teeth left
    if (i != 2) c.fillRect(97 + i * 13, i % 2 ? 166 : 156, 8, 14, INK_WHITE);
  }
  thickLine(c, 100, 58, 112, 76, 5, INK_SHADE);  // scars
  thickLine(c, 112, 76, 106, 86, 5, INK_SHADE);
  thickLine(c, 146, 62, 138, 78, 5, INK_SHADE);
}

inline void iconSettlement(Canvas& c, uint32_t t) {  // a house on a shield
  c.fillRect(54, 46, 132, 72, INK_MAIN);
  c.fillTriangle(54, 117, 186, 117, C, 202, INK_MAIN);
  c.fillRect(64, 56, 112, 61, INK_DARK);
  c.fillTriangle(64, 116, 176, 116, C, 188, INK_DARK);
  c.fillTriangle(C, 66, 76, 106, 164, 106, INK_WHITE);
  c.fillRect(88, 105, 64, 42, INK_WHITE);
  c.fillRect(110, 120, 20, 27, t % 4000 < 700 ? INK_AMBER : INK_DARK);  // someone looks out
  if (t % 4000 < 700) c.fillCircle(C, 132, 6, INK_DARK);
}

inline void icon(Canvas& c, int quest, uint32_t t) {
  switch (quest) {
    case 0: iconHack(c, t); break;
    case 1: iconLockpick(c, t); break;
    case 2: iconSneak(c, t); break;
    case 3: iconFatMan(c, t); break;
    case 4: iconCaravan(c, t); break;
    case 5: iconWaterChip(c, t); break;
    case 6: iconGhouls(c, t); break;
    case 7: iconSettlement(c, t); break;
  }
}

// ---- the screens --------------------------------------------------------

enum class Screen { Off, Attract, Next, Lit, Intro, Run, Win, Fail };

struct State {
  Screen screen = Screen::Off;
  int quest = 0;
  int hits = 0, needed = 3;       // NEXT
  bool scoop = false;             // LIT: the scoop starts it too
  int seconds = 0, longest = 0;   // RUN; longest 0 is a quest with no clock
  uint32_t since = 0;             // when the screen came up
  uint32_t hitAt = 0;             // NEXT: the last crosshair hit, 0 for none
  int added = 0;                  // RUN: seconds just won
  uint32_t addedAt = 0, tickAt = 0;
};

// ---- the attract show: scenes one after another, round and round --------
// Each gets t, the time since it came up, and its length, both in ms.

inline float ease(float x) {  // 0 to 1, slow at both ends
  x = fmaxf(0, fminf(x, 1));
  return x * x * (3 - 2 * x);
}

// The vault door turns, then rolls aside and lets the light in.
inline void sceneVault(Canvas& c, uint32_t t, uint32_t length) {
  const uint32_t ROLL_MS = 1800;
  usePalette(c, 0xFFD000);
  setColor(c, INK_SHADE, 0x1050C0);
  setColor(c, INK_DARK, 0x082860);
  float roll = t + ROLL_MS > length ? ease((t + ROLL_MS - length) / (float)ROLL_MS) : 0;
  if (roll > 0) {  // the way out, brighter toward the middle
    for (int i = 0; i < FADES; i++) {
      setColor(c, INK_FADE + i, dim(0xFFE8A0, (i + 1) / (float)FADES));
      c.fillCircle(C, C, 104 - i * 14, INK_FADE + i);
    }
  }
  int x = C + 236 * roll;
  float turn = t / 4000.0f + 236 * roll / 106;  // rolls without slipping
  for (int i = 0; i < 12; i++) {
    float a = turn + i * 6.28319f / 12;
    thickLine(c, x + 88 * cosf(a), C + 88 * sinf(a), x + 106 * cosf(a),
              C + 106 * sinf(a), 22, INK_MAIN);
  }
  c.fillCircle(x, C, 94, INK_MAIN);
  c.fillCircle(x, C, 82, INK_SHADE);
  c.fillCircle(x, C, 74, INK_DARK);
  text(c, "QUEST", C, &fonts::FreeSansBold18pt7b, INK_MAIN, 1, x);
}

inline void sceneStart(Canvas& c, uint32_t t, uint32_t) {
  usePalette(c, 0xFFB000);
  ring(c, 0, 1, INK_DARK);
  for (int i = 0; i < 3; i++) {  // three lights chasing round the edge
    float a = t * .15f + i * 120;
    c.fillArc(C, C, 106, 119, a, a + 50, INK_MAIN);
  }
  if (t % 900 < 650) {
    text(c, "PRESS", 96, &fonts::FreeSansBold24pt7b, INK_WHITE);
    text(c, "START", 146, &fonts::FreeSansBold24pt7b, INK_MAIN);
  }
}

// A radar sweep; whatever it passes over lights up, then fades.
inline void sceneRadar(Canvas& c, uint32_t t, uint32_t) {
  const float SWEEP = 6.28319f / 2200;  // once round in 2.2 seconds
  usePalette(c, 0x00FF40);
  float now = t * SWEEP;
  for (int i = 0; i < FADES; i++) {  // the trail, faintest first
    setColor(c, INK_FADE + i, dim(0x00FF40, .06f + .05f * i));
    float a = now * 57.29578f - (FADES - i) * 9;
    c.fillArc(C, C, 0, 112, a, a + 9.5f, INK_FADE + i);
  }
  for (int r = 37; r <= 111; r += 37) c.drawCircle(C, C, r, INK_SHADE);
  c.drawFastHLine(8, C, 224, INK_SHADE);
  c.drawFastVLine(C, 8, 224, INK_SHADE);
  thickLine(c, C, C, C + 110 * cosf(now), C + 110 * sinf(now), 4, INK_MAIN);
  ring(c, 0, 1, INK_DARK);
  const struct { float angle; int radius; bool hostile; } BLIPS[] = {
      {.7f, 70, false}, {2.3f, 48, true}, {3.6f, 84, false}, {5.2f, 62, true}};
  for (const auto& blip : BLIPS) {
    if (now < blip.angle) continue;  // not found yet
    float since = fmodf(now - blip.angle, 6.28319f) / 6.28319f;
    int size = 10 - 7 * since;
    c.fillCircle(C + blip.radius * cosf(blip.angle), C + blip.radius * sinf(blip.angle),
                 size, blip.hostile ? INK_RED : INK_WHITE);
  }
}

// How many quests there are, then each one: its icon, then its title.
inline void sceneQuests(Canvas& c, uint32_t t, uint32_t length) {
  const uint32_t COUNT_MS = 1600;
  if (t < COUNT_MS) {
    char number[4];
    snprintf(number, sizeof(number), "%d", QUEST_COUNT);
    usePalette(c, 0xFFD000);
    for (int i = 0; i < QUEST_COUNT; i++) {  // a part in each quest's color
      float part = 1.0f / QUEST_COUNT;
      if (t < i * 120u) break;
      // the last quest's color takes a spare ink: there are FADES of them
      int ink = i < FADES ? INK_FADE + i : (int)INK_SHADE;
      setColor(c, ink, QUESTS[i].color);
      ring(c, i * part + .008f, (i + 1) * part - .008f, ink);
    }
    text(c, number, 98, &fonts::FreeSansBold24pt7b, INK_WHITE, 2);
    text(c, "QUESTS", 164, &fonts::FreeSansBold18pt7b, INK_MAIN);
    return;
  }
  uint32_t each = (length - COUNT_MS) / QUEST_COUNT;
  uint32_t into = (t - COUNT_MS) % each;
  int quest = (t - COUNT_MS) / each;
  if (quest >= QUEST_COUNT) quest = QUEST_COUNT - 1;
  const QuestInfo& q = QUESTS[quest];
  usePalette(c, q.color);
  ring(c, 0, 1, INK_DARK);
  ring(c, 0, fminf(into / 500.0f, 1), INK_MAIN);
  if (into < each * 3 / 5) icon(c, quest, into + 400);
  else title(c, q);
}

// What starts a lit quest.
inline void shootEither(Canvas& c) {
  text(c, "SHOOT", 56, &fonts::FreeSansBold18pt7b, INK_WHITE);
  text(c, "LEFT RAMP", 100, &fonts::FreeSansBold18pt7b, INK_MAIN, .95f);
  text(c, "OR", 138, &fonts::FreeSansBold12pt7b, INK_WHITE);
  text(c, "SCOOP", 178, &fonts::FreeSansBold18pt7b, INK_MAIN, 1.1f);
}

// How to start one: put three crosshairs out, then the left ramp or scoop.
inline void sceneHow(Canvas& c, uint32_t t, uint32_t) {
  const uint32_t HITS_MS = 3400;
  usePalette(c, 0x00FF40);
  if (t < HITS_MS) {
    int hits = t < 900 ? 0 : (t - 900) / 700 + 1;
    if (hits > 3) hits = 3;
    for (int i = 0; i < 3; i++) {
      ring(c, i / 3.0f + .012f, (i + 1) / 3.0f - .012f, i < hits ? INK_MAIN : INK_GREY);
    }
    bool hit = t >= 900 && (t - 900) % 700 < 160 && t < 900 + 3 * 700;
    int ink = hit ? INK_MAIN : INK_WHITE;
    c.fillArc(C, 86, 28, 35, 0.0f, 360.0f, ink);
    c.fillRect(C - 3, 40, 7, 30, ink);
    c.fillRect(C - 3, 103, 7, 30, ink);
    c.fillRect(74, 83, 30, 7, ink);
    c.fillRect(137, 83, 30, 7, ink);
    text(c, "HIT 3", 158, &fonts::FreeSansBold18pt7b, INK_MAIN);
    text(c, "CROSSHAIRS", 188, &fonts::FreeSansBold9pt7b, INK_WHITE);
    return;
  }
  ring(c, 0, 1, t / 200 % 2 ? INK_MAIN : INK_DARK);
  shootEither(c);
}

// The mushroom cloud, grow from 0 to 1.
inline void cloud(Canvas& c, uint32_t t, float grow) {
  float up = 1 - (1 - grow) * (1 - grow);  // fast, then slowing
  setColor(c, INK_FADE, dim(0xFF3000, .30f * (1 - grow) + .08f));  // the sky
  setColor(c, INK_FADE + 1, 0x902000);
  setColor(c, INK_FADE + 2, 0xE05000);
  setColor(c, INK_FADE + 3, 0xFFB030);
  c.fillCircle(C, C, 120, INK_FADE);
  int top = 176 - 96 * up;             // the middle of the cap
  float size = .35f + .65f * up;
  int wide = 13 + 9 * up;              // the stem, wider at the ground
  c.fillRect(C - wide, top, 2 * wide + 1, 204 - top, INK_FADE + 1);
  c.fillRect(C - wide / 2, top, wide + 1, 204 - top, INK_FADE + 2);
  c.fillEllipse(C, 200, 30 + 44 * up, 9 + 8 * up, INK_FADE + 1);
  for (int layer = 0; layer < 3; layer++) {  // three shades of billows
    float s = size * (1 - layer * .24f);
    int ink = INK_FADE + 1 + layer, y = top - layer * 5;
    float churn = 3 * sinf(t / 260.0f + layer);
    c.fillEllipse(C, y, 66 * s, 34 * s, ink);
    c.fillCircle(C - 44 * s, y + 6 * s + churn, 27 * s, ink);
    c.fillCircle(C + 44 * s, y + 6 * s - churn, 27 * s, ink);
    c.fillCircle(C, y - 16 * s + churn, 34 * s, ink);
  }
  c.fillRect(0, 206, 240, 34, INK_BLACK);
}

// A mini nuke falls, and the cloud goes up.
inline void sceneNuke(Canvas& c, uint32_t t, uint32_t length) {
  const uint32_t FALL_MS = 1100, FLASH_MS = 180;
  usePalette(c, 0xFF6000);
  if (t < FALL_MS) {
    float fall = t / (float)FALL_MS;
    int y = -40 + 220 * fall * fall;
    c.fillRect(0, 196, 240, 44, INK_DARK);
    c.fillTriangle(C, y - 12, C - 22, y - 44, C - 12, y - 14, INK_SHADE);
    c.fillTriangle(C, y - 12, C + 22, y - 44, C + 12, y - 14, INK_SHADE);
    c.fillRect(C - 20, y - 46, 40, 7, INK_SHADE);
    c.fillEllipse(C, y, 19, 26, INK_MAIN);
    c.fillCircle(C, y, 8, INK_AMBER);
    return;
  }
  t -= FALL_MS;
  if (t < FLASH_MS) {
    c.fillCircle(C, C, 120, INK_WHITE);
    return;
  }
  cloud(c, t, (t - FLASH_MS) / (float)(length - FALL_MS - FLASH_MS));
}

// Eyes in the dark. Then somebody finds the light switch.
inline void scenePeek(Canvas& c, uint32_t t, uint32_t) {
  const uint32_t LIGHT_MS = 2900;
  usePalette(c, QUESTS[6].color);
  if (t < LIGHT_MS) {
    if (t < 400 || (t > 1500 && t < 1620) || (t > 2350 && t < 2450)) return;  // blinks
    int look = t < 1000 ? -14 : t < 1900 ? 14 : 0;
    for (int side = -1; side <= 1; side += 2) {
      c.fillEllipse(C + side * 28 + look / 2, 112, 16, 20, INK_RED);
      c.fillCircle(C + side * 28 + look, 112, 7, INK_BLACK);
    }
    return;
  }
  t -= LIGHT_MS;
  if (t < 90) {
    c.fillCircle(C, C, 120, INK_WHITE);
    return;
  }
  setColor(c, INK_FADE, 0x402060);
  c.fillCircle(C, C, 120, INK_FADE);
  for (int i = 0; i < 16; i++) {  // confetti
    int y = (t / 9 + i * 47) % 240;
    const int INKS[] = {INK_AMBER, INK_GREEN, INK_WHITE, INK_RED};
    c.fillRect(10 + i * 14 + 6 * sinf(t / 200.0f + i), y, 7, 7, INKS[i % 4]);
  }
  iconGhouls(c, t);
  c.fillTriangle(C, 4, 88, 56, 152, 56, INK_AMBER);  // a party hat
  thickLine(c, 104, 36, 134, 28, 5, INK_RED);
  thickLine(c, 94, 52, 144, 42, 5, INK_RED);
  c.fillCircle(C, 8, 8, INK_WHITE);
  text(c, "SURPRISE!", 210, &fonts::FreeSansBold9pt7b, INK_WHITE, 1.1f);
}

struct Scene {
  void (*draw)(Canvas&, uint32_t t, uint32_t length);
  uint32_t length;  // ms
};

const Scene SCENES[] = {
    {sceneVault, 6500}, {sceneStart, 3600}, {sceneRadar, 5500}, {sceneQuests, 17600},
    {sceneHow, 6200},   {sceneNuke, 5000},  {scenePeek, 5600},  {sceneStart, 3600},
};

inline uint32_t attractLength() {
  uint32_t total = 0;
  for (const Scene& scene : SCENES) total += scene.length;
  return total;
}

inline void drawAttract(Canvas& c, uint32_t t) {
  t %= attractLength();
  for (const Scene& scene : SCENES) {
    if (t >= scene.length) {
      t -= scene.length;
      continue;
    }
    scene.draw(c, t, scene.length);
    // closes to a dot at the end of each scene and opens on the next
    const uint32_t IRIS_MS = 220;
    uint32_t edge = t < scene.length - t ? t : scene.length - t;
    if (edge < IRIS_MS) {
      c.fillArc(C, C, 120 * edge / IRIS_MS, 172, 0.0f, 360.0f, INK_BLACK);
    }
    return;
  }
}

#include "endings.h"

// Not lit yet: the next quest, dim, and a ring with a part per crosshair.
inline void drawNext(Canvas& c, const State& s, uint32_t t, uint32_t now) {
  usePalette(c, QUESTS[s.quest].color, .5f);
  setColor(c, INK_GREY, 0x404040);
  setColor(c, INK_AMBER, QUESTS[s.quest].color);  // the ring stays bright
  icon(c, s.quest, t);
  for (int i = 0; i < s.needed; i++) {
    float part = 1.0f / s.needed;
    ring(c, i * part + .012f, (i + 1) * part - .012f, i < s.hits ? INK_AMBER : INK_GREY);
  }
  uint32_t since = now - s.hitAt;
  if (s.hitAt && since < 650) {  // a comic-book hit
    const char* const WORDS[] = {"POW!", "BAM!", "ZAP!", "BOOM!", "WHAM!", "KRAK!"};
    float size = since < 120 ? .5f + .6f * since / 120 : 1;
    setColor(c, INK_WHITE, 0xFFFFFF);
    for (int layer = 0; layer < 2; layer++) {
      float r = (layer ? 78 : 92) * size;
      int ink = layer ? INK_WHITE : INK_AMBER;
      c.fillCircle(C, C, r * .68f, ink);
      for (int i = 0; i < 12; i++) {
        float a = i * .5236f + .2f;
        c.fillTriangle(C + r * cosf(a), C + r * sinf(a), C + r * .66f * cosf(a - .27f),
                       C + r * .66f * sinf(a - .27f), C + r * .66f * cosf(a + .27f),
                       C + r * .66f * sinf(a + .27f), ink);
      }
    }
    const char* word = WORDS[(s.hits + s.quest + 5) % 6];
    text(c, word, C, &fonts::FreeSansBold18pt7b, INK_BLACK, strlen(word) > 4 ? size * .8f : size);
  }
}

// Lit: the icon at full color in a flashing ring, and what to shoot: the
// scoop too, unless something else is waiting there.
inline void drawLit(Canvas& c, const State& s, uint32_t t) {
  usePalette(c, QUESTS[s.quest].color);
  ring(c, 0, 1, t / 200 % 2 ? INK_MAIN : INK_DARK);
  if (s.scoop ? t % 3400 < 1700 : t % 2600 < 1700) {
    icon(c, s.quest, t);
    return;
  }
  if (s.scoop) {
    shootEither(c);
    return;
  }
  text(c, "SHOOT", 84, &fonts::FreeSansBold24pt7b, INK_WHITE);
  for (int i = 0; i < 2; i++) {  // arrows up the ramp
    int y = 132 + i * 30 - t / 60 % 10;
    thickLine(c, 84, y + 26, C, y, 13, INK_MAIN);
    thickLine(c, C, y, 156, y + 26, 13, INK_MAIN);
  }
}

// The ball is held on the post: the title, as the ring fills (3 seconds).
inline void drawIntro(Canvas& c, const State& s, uint32_t t) {
  const QuestInfo& q = QUESTS[s.quest];
  usePalette(c, q.color);
  ring(c, 0, 1, INK_DARK);
  ring(c, 0, fminf(t / 3000.0f, 1), INK_MAIN);
  if (t < 1000) {
    icon(c, s.quest, t);
    return;
  }
  title(c, q);
}

// Running: the seconds left, in a ring that empties. Red for the last 5.
inline void drawRun(Canvas& c, const State& s, uint32_t t, uint32_t now) {
  usePalette(c, QUESTS[s.quest].color);
  if (s.longest == 0) {
    float spin = t % 2000 / 2000.0f;
    ring(c, 0, 1, INK_DARK);
    ring(c, spin, spin + .25f, INK_MAIN);
    icon(c, s.quest, t);
    return;
  }
  bool hurry = s.seconds <= 5;
  ring(c, 0, 1, INK_DARK);
  ring(c, 0, (float)s.seconds / s.longest, hurry ? INK_RED : INK_MAIN);
  char number[12];
  snprintf(number, sizeof(number), "%d", s.seconds);
  float size = s.seconds > 99 ? 1.8f : 2.6f;
  if (hurry && s.tickAt) {  // the last seconds land with a thump
    uint32_t tick = now - s.tickAt;
    if (tick < 260) size += 1.3f * (260 - tick) / 260;
  }
  bool bonus = s.addedAt && now - s.addedAt < 1100;
  if (bonus) size *= .8f;
  text(c, number, bonus ? 142 : C, &fonts::FreeSansBold24pt7b, hurry ? INK_RED : INK_WHITE, size);
  if (bonus) {
    snprintf(number, sizeof(number), "+%d", s.added);
    text(c, number, 66 - (int)(now - s.addedAt) / 90, &fonts::FreeSansBold18pt7b, INK_GREEN);
  }
}

// How it ended (endings.h). Without a quest to go by, just a tick or a cross.
inline void drawResult(Canvas& c, bool won, int quest, uint32_t t) {
  if (quest >= 0) {
    usePalette(c, QUESTS[quest].color);
    (won ? ENDINGS[quest].win : ENDINGS[quest].fail)(c, t);
    return;
  }
  usePalette(c, won ? 0x00FF40 : 0xFF2000);
  ring(c, 0, won ? fminf(t / 400.0f, 1) : 1, INK_MAIN);
  if (won) {
    thickLine(c, 72, 100, 106, 134, 20, INK_MAIN);
    thickLine(c, 106, 134, 170, 62, 20, INK_MAIN);
  } else {
    thickLine(c, 82, 58, 158, 134, 20, INK_MAIN);
    thickLine(c, 158, 58, 82, 134, 20, INK_MAIN);
  }
  text(c, won ? "DONE" : "FAILED", 176, &fonts::FreeSansBold18pt7b, INK_WHITE);
}

// ---- which screen is up -------------------------------------------------

class Screens {
 public:
  // Take one message (docs/build/quest-display.md lists them). False if it
  // makes no sense, and then nothing changes.
  bool message(const char* line, uint32_t now) {
    char copy[48];
    if (strlen(line) >= sizeof(copy)) return false;
    strcpy(copy, line);
    char* words[4] = {0, 0, 0, 0};
    int count = 0;
    for (char* w = strtok(copy, " "); w; w = strtok(0, " ")) {
      if (count == 4) return false;
      words[count++] = w;
    }
    if (count == 0) return false;
    const char* name = words[0];

    if (!strcmp(name, "PING") && count == 1) return true;
    if (!strcmp(name, "DEMO") && count == 1) {
      demo = true;
      demoStep = -1;
      waiting = false;
      return true;
    }

    State next;
    next.since = now;
    if (!strcmp(name, "TIME")) {  // only moves the clock of a running quest
      int seconds;
      if (count != 2 || !number(words[1], 0, 999, seconds)) return false;
      if (demo || state.screen != Screen::Run) return false;
      state.tickAt = now;
      if (seconds > state.seconds + 1) {
        state.added = seconds - state.seconds;
        state.addedAt = now;
      }
      state.seconds = seconds;
      // a quest can add time: the ring is full at the most it has had
      if (seconds > state.longest) state.longest = seconds;
      return true;
    } else if (!strcmp(name, "OFF") && count == 1) {
      next.screen = Screen::Off;
    } else if (!strcmp(name, "ATTRACT") && count == 1) {
      next.screen = Screen::Attract;
    } else if (!strcmp(name, "WIN") && count == 1) {
      next.screen = Screen::Win;
      next.quest = ending();
    } else if (!strcmp(name, "FAIL") && count == 1) {
      next.screen = Screen::Fail;
      next.quest = ending();
    } else if (!strcmp(name, "NEXT") && count == 4) {
      next.screen = Screen::Next;
      if (!quest(words[1], next.quest) || !number(words[2], 0, 7, next.hits) ||
          !number(words[3], 1, 7, next.needed)) return false;
    } else if (!strcmp(name, "LIT") && (count == 2 || count == 3)) {
      next.screen = Screen::Lit;
      if (!quest(words[1], next.quest)) return false;
      if (count == 3 && strcmp(words[2], "SCOOP")) return false;
      next.scoop = count == 3;
    } else if (!strcmp(name, "INTRO") && count == 2) {
      next.screen = Screen::Intro;
      if (!quest(words[1], next.quest)) return false;
    } else if (!strcmp(name, "RUN") && count == 3) {
      next.screen = Screen::Run;
      if (!quest(words[1], next.quest) ||
          !number(words[2], 0, 999, next.seconds)) return false;
      next.longest = next.seconds;
    } else {
      return false;
    }

    // The next quest comes up the moment one ends: let the result be seen.
    bool canWait = next.screen == Screen::Next || next.screen == Screen::Lit;
    if (!demo && canWait && showingResult(now)) {
      later = next;
      waiting = true;
      return true;
    }
    demo = false;
    waiting = false;
    // the same screen again (another crosshair hit): don't restart its moves
    if (next.screen == state.screen && next.quest == state.quest &&
        (next.screen == Screen::Next || next.screen == Screen::Lit || next.screen == Screen::Attract)) {
      next.since = state.since;
      next.hitAt = next.hits > state.hits ? now : state.hitAt;
    }
    state = next;
    return true;
  }

  void draw(Canvas& c, uint32_t now) {
    if (demo) runDemo(now);
    if (waiting && !showingResult(now)) {
      state = later;
      state.since = now;
      waiting = false;
    }
    uint32_t t = now - state.since;
    c.fillRect(0, 0, 240, 240, INK_BLACK);
    switch (state.screen) {
      case Screen::Off: usePalette(c, 0); break;
      case Screen::Attract: drawAttract(c, t); break;
      case Screen::Next: drawNext(c, state, t, now); break;
      case Screen::Lit: drawLit(c, state, t); break;
      case Screen::Intro: drawIntro(c, state, t); break;
      case Screen::Run: drawRun(c, state, t, now); break;
      case Screen::Win: drawResult(c, true, state.quest, t); break;
      case Screen::Fail: drawResult(c, false, state.quest, t); break;
    }
  }

  const State& current() const { return state; }

 private:
  State state, later;
  bool waiting = false;  // `later` comes up once the result has been seen
  bool demo = true;
  int demoStep = -1;
  uint32_t demoStart = 0;

  // the quest a WIN or FAIL is about: the one running, or -1 if there isn't
  // one (the display restarted since)
  int ending() const {
    return !demo && (state.screen == Screen::Run || state.screen == Screen::Intro) ? state.quest : -1;
  }

  bool showingResult(uint32_t now) const {
    return (state.screen == Screen::Win || state.screen == Screen::Fail) &&
           now - state.since < RESULT_MS;
  }

  static bool number(const char* word, int low, int high, int& value) {
    char* end;
    long n = strtol(word, &end, 10);
    if (end == word || *end || n < low || n > high) return false;
    value = n;
    return true;
  }

  static bool quest(const char* word, int& index) {
    for (int i = 0; i < QUEST_COUNT; i++) {
      if (!strcmp(word, QUESTS[i].key)) {
        index = i;
        return true;
      }
    }
    return false;
  }

  // The attract show, then each quest from its first crosshair to its result.
  void runDemo(uint32_t now) {
    const uint32_t ATTRACT_MS = attractLength(), QUEST_MS = 22000;
    if (demoStep < 0) {
      demoStart = now;
      demoStep = 0;
    }
    uint32_t t = (now - demoStart) % (ATTRACT_MS + QUEST_COUNT * QUEST_MS);
    State s;
    if (t < ATTRACT_MS) {
      s.screen = Screen::Attract;
      s.since = now - t;
      state = s;
      return;
    }
    t -= ATTRACT_MS;
    s.quest = t / QUEST_MS;
    t %= QUEST_MS;
    if (t < 4000) {
      s.screen = Screen::Next;
      s.hits = t / 1000;
      if (s.hits) s.hitAt = now - t % 1000;
      s.since = now - t;
    } else if (t < 9000) {
      s.screen = Screen::Lit;
      s.scoop = true;
      s.since = now - (t - 4000);
    } else if (t < 12000) {
      s.screen = Screen::Intro;
      s.since = now - (t - 9000);
    } else if (t < 16000) {
      s.screen = Screen::Run;
      s.since = now - (t - 12000);
      s.longest = 20;
      s.seconds = 8 - (t - 12000) / 1000;
      s.tickAt = now - t % 1000;
    } else {
      s.screen = t < 19000 ? Screen::Win : Screen::Fail;
      s.since = now - (t - 16000) % 3000;
    }
    state = s;
  }
};
