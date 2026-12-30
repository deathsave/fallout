// How each quest ends: a little joke for a win and one for a failure.
// Included by screens.h, which has the inks and the drawing helpers.
// Every one gets t, ms since the quest ended, and has RESULT_MS to play. The
// ring is always green for a win and red for a failure, so it reads at a glance.
#pragma once

inline void ending(Canvas& c, bool won, const char* word, int y = 192) {
  ring(c, 0, 1, won ? INK_GREEN : INK_RED);
  // the long ones shrink to stay inside the ring
  text(c, word, y, &fonts::FreeSansBold12pt7b, INK_WHITE, strlen(word) > 8 ? .8f : 1);
}

inline float part(uint32_t t, uint32_t from, uint32_t length) {  // 0 to 1
  return t < from ? 0 : fminf((t - from) / (float)length, 1);
}

inline void cross(Canvas& c, int x, int y, int r, int ink) {  // a knocked-out eye
  thickLine(c, x - r, y - r, x + r, y + r, 6, ink);
  thickLine(c, x + r, y - r, x - r, y + r, 6, ink);
}

inline void smile(Canvas& c, int x, int y, int r, int ink) {
  c.fillArc(x, y, r - 6, r, 20.0f, 160.0f, ink);
}

inline void cap(Canvas& c, int x, int y, int r) {  // a bottle cap
  for (int i = 0; i < 10; i++) {
    c.fillCircle(x + r * cosf(i * .6283f), y + r * sinf(i * .6283f), r / 4 + 1, INK_AMBER);
  }
  c.fillCircle(x, y, r, INK_AMBER);
  c.fillCircle(x, y, r * 6 / 10, INK_WHITE);
}

// ---- terminal hack: it's pleased to see you, or it blows a fuse

inline void terminal(Canvas& c, int dx, int screen) {
  c.fillRoundRect(52 + dx, 40, 136, 106, 14, INK_SHADE);
  c.fillRoundRect(62 + dx, 50, 116, 84, 8, screen);
  c.fillRect(100 + dx, 146, 40, 10, INK_SHADE);
  c.fillRoundRect(78 + dx, 156, 84, 10, 4, INK_SHADE);
}

inline void winHack(Canvas& c, uint32_t t) {
  terminal(c, 0, INK_DARK);
  if (t < 900) {  // a password types itself
    for (int i = 0; i < (int)(t / 130); i++) {
      if (i < 6) c.fillCircle(78 + i * 17, 92, 6, INK_MAIN);
    }
  } else {
    bool wink = t > 1800 && t < 2200;
    c.fillRoundRect(90, 66, 14, 26, 6, INK_MAIN);
    if (wink) c.fillRect(134, 78, 20, 6, INK_MAIN);
    else c.fillRoundRect(136, 66, 14, 26, 6, INK_MAIN);
    smile(c, C, 92, 32, INK_MAIN);
  }
  ending(c, true, t < 900 ? "..." : "I'M IN");
}

inline void failHack(Canvas& c, uint32_t t) {
  int shake = t < 900 ? (t / 40 % 2 ? 5 : -5) : 0;
  terminal(c, shake, t < 900 && t / 90 % 2 ? INK_RED : INK_DARK);
  cross(c, 97 + shake, 80, 9, INK_RED);
  cross(c, 143 + shake, 80, 9, INK_RED);
  c.fillRect(100 + shake, 110, 40, 7, INK_RED);
  for (int i = 0; i < 8 && t < 1100; i++) {  // sparks
    float a = i * .785f + t / 300.0f, r = 50 + t / 16 % 40;
    c.fillCircle(C + r * cosf(a), 92 + r * sinf(a), 4, INK_AMBER);
  }
  for (int i = 0; i < 3 && t > 900; i++) {  // then smoke
    float up = ((t - 900) / 1300.0f + i / 3.0f);
    up -= (int)up;
    c.fillCircle(150 + 9 * sinf(up * 7 + i), 44 - 34 * up, 5 + 9 * up, INK_GREY);
  }
  ending(c, false, "LOCKED OUT");
}

// ---- lock pick: it pops open and pays up, or eats your bobby pin

inline void padlock(Canvas& c, int dx, float open) {
  int up = 20 * open;
  c.fillArc(C + dx, 78 - up, 24, 38, 180.0f, 360.0f, INK_SHADE);
  c.fillRect(C - 38 + dx, 77 - up, 14, 34 + up, INK_SHADE);
  c.fillRect(C + 24 + dx, 77 - up, 14, open > 0 ? 14 : 34, INK_SHADE);
  c.fillRoundRect(66 + dx, 92, 108, 78, 14, INK_MAIN);
}

inline void winLockpick(Canvas& c, uint32_t t) {
  float open = part(t, 250, 160);
  for (int i = 0; i < 9 && t > 350; i++) {  // caps burst out
    float s = (t - 350) / 1000.0f - i * .09f;
    if (s < 0) continue;
    float way = (i * 5 % 9 - 4) * 34;
    cap(c, C + way * s, 82 - 190 * s + 230 * s * s, 10);
  }
  padlock(c, 0, open);
  c.fillCircle(98, 118, 8, INK_BLACK);
  c.fillCircle(142, 118, 8, INK_BLACK);
  if (open > 0) smile(c, C, 124, 28, INK_BLACK);
  else c.fillRect(106, 142, 28, 6, INK_BLACK);
  ending(c, true, open > 0 ? "CLICK!" : "...");
}

inline void failLockpick(Canvas& c, uint32_t t) {
  int shake = t < 500 ? (t / 50 % 2 ? 4 : -4) : 0;
  padlock(c, shake, 0);
  thickLine(c, 90 + shake, 112, 106 + shake, 119, 6, INK_BLACK);  // smug brows
  thickLine(c, 150 + shake, 112, 134 + shake, 119, 6, INK_BLACK);
  c.fillCircle(99 + shake, 126, 6, INK_BLACK);
  c.fillCircle(141 + shake, 126, 6, INK_BLACK);
  c.fillRect(100 + shake, 142, 40, 6, INK_BLACK);
  if (t < 500) {  // the pin, bending
    thickLine(c, 120, 146, 196, 124 + (int)(t / 25), 5, INK_WHITE);
  } else {
    int wag = t / 160 % 2 ? 3 : 0;  // and its tongue comes out
    c.fillRoundRect(110 + wag, 146, 22, 24, 10, INK_RED);
    float s = (t - 500) / 1000.0f;
    int fall = 260 * s * s - 90 * s;
    thickLine(c, 160 + 50 * s, 130 + fall, 184 + 60 * s, 138 + fall, 5, INK_WHITE);
    thickLine(c, 80 - 50 * s, 130 + fall, 58 - 60 * s, 142 + fall, 5, INK_WHITE);
  }
  ending(c, false, t < 500 ? "..." : "SNAP!");
}

// ---- sneak attack: the lookout nods off, or sees you

inline void eye(Canvas& c, int y, int half, float open, int white) {
  for (int x = -half; x <= half; x++) {
    int h = half * .62f * (1 - x * x / (float)(half * half)) * open;
    c.drawFastVLine(C + x, y - h, 2 * h + 1, white);
  }
}

inline void winSneak(Canvas& c, uint32_t t) {
  float open = t < 1100 ? .55f + .45f * cosf(t / 1100.0f * 9.42f) : 0;  // droops
  if (open > .08f) {
    eye(c, 110, 66, open, INK_WHITE);
    if (open > .35f) {
      c.fillCircle(C, 110, 26 * open, INK_MAIN);
      c.fillCircle(C, 110, 12 * open, INK_BLACK);
    }
  } else {
    c.fillArc(C, 84, 52, 60, 30.0f, 150.0f, INK_WHITE);  // shut, with lashes
    for (int i = -2; i <= 2; i++) {
      float a = 1.5708f + i * .38f;
      thickLine(c, C + 58 * cosf(a), 84 + 58 * sinf(a), C + 72 * cosf(a), 84 + 72 * sinf(a), 5, INK_WHITE);
    }
  }
  for (int i = 0; i < 3 && t > 1100; i++) {
    float up = (t - 1100) / 1500.0f - i / 3.0f;
    if (up <= 0) continue;
    up -= (int)up;
    text(c, "Z", 100 - 62 * up, &fonts::FreeSansBold18pt7b, INK_MAIN, .5f + .7f * up,
         146 + 34 * up + 6 * sinf(up * 9));
  }
  ending(c, true, t < 1100 ? "SHHH..." : "UNSEEN");
}

inline void failSneak(Canvas& c, uint32_t t) {
  float wide = part(t, 0, 220);
  int jump = t < 700 ? (t / 45 % 2 ? 3 : -3) : 0;
  eye(c, 104 + jump, 60 + 30 * wide, 1.05f, INK_WHITE);
  c.fillCircle(C, 104 + jump, 34, INK_RED);
  c.fillCircle(C, 104 + jump, 20 - 12 * wide, INK_BLACK);
  for (int side = -1; side <= 1; side += 2) {  // furious
    thickLine(c, C + side * 76, 46 + jump, C + side * 22, 64 + jump, 11, INK_RED);
  }
  ending(c, false, t / 200 % 2 ? "" : "HEY! YOU!");
}

// ---- Fat Man: boom, or not

inline void winFatMan(Canvas& c, uint32_t t) {
  if (t < 140) {
    c.fillCircle(C, C, 120, INK_WHITE);
    return;
  }
  cloud(c, t, part(t, 140, RESULT_MS));
  ring(c, 0, 1, INK_GREEN);
  if (t > 500) text(c, "BOOM", 192, &fonts::FreeSansBold18pt7b, INK_WHITE, .9f);
}

inline void failFatMan(Canvas& c, uint32_t t) {
  c.fillRect(0, 164, 240, 76, INK_DARK);
  float drop = part(t, 0, 320);
  int bounce = t > 320 && t < 620 ? 16 * sinf((t - 320) / 300.0f * 3.1416f) : 0;
  int y = -40 + 166 * drop * drop - bounce;
  c.fillTriangle(C, y - 24, 84, y - 74, 94, y - 34, INK_SHADE);  // fins up
  c.fillTriangle(C, y - 24, 156, y - 74, 146, y - 34, INK_SHADE);
  c.fillRect(88, y - 78, 64, 11, INK_SHADE);
  c.fillEllipse(C, y, 35, 44, INK_MAIN);
  c.fillCircle(107, y - 6, 8, INK_WHITE);  // well, this is awkward
  c.fillCircle(133, y - 6, 8, INK_WHITE);
  int look = t < 700 ? 0 : (t / 600 % 2 ? 4 : -4);
  c.fillCircle(107 + look, y - 6, 4, INK_BLACK);
  c.fillCircle(133 + look, y - 6, 4, INK_BLACK);
  c.fillRect(110, y + 14, 20, 5, INK_BLACK);
  if (t > 1000) {  // a very small puff
    float puff = part(t, 1000, 1200);
    c.fillCircle(166 + 16 * puff, y - 24 * puff, 5 + 10 * puff, INK_GREY);
    text(c, "pff", y - 40 - 10 * puff, &fonts::FreeSansBold9pt7b, INK_WHITE, 1, 182);
  }
  ending(c, false, t < 700 ? "..." : "DUD");
}

// ---- caravan run: sold out, or a wheel comes off

inline void wheel(Canvas& c, int x, int y, float turn) {
  c.fillCircle(x, y, 23, INK_BLACK);
  c.fillCircle(x, y, 21, INK_MAIN);
  c.fillCircle(x, y, 15, INK_BLACK);
  for (int i = 0; i < 3; i++) {
    float dx = 17 * cosf(turn + i * 1.0472f), dy = 17 * sinf(turn + i * 1.0472f);
    thickLine(c, x - dx, y - dy, x + dx, y + dy, 4, INK_MAIN);
  }
}

inline void winCaravan(Canvas& c, uint32_t t) {
  int x = -70 + 190 * ease(t / 900.0f);  // pulls up
  int hop = t < 900 ? (t / 90 % 2 ? 2 : 0) : 0;
  c.fillRect(0, 162, 240, 4, INK_SHADE);
  for (int i = 0; i < 6 && t > 900; i++) {  // caps rain into the wagon
    float s = (t - 900) / 420.0f - i * .5f;
    if (s > 0 && s < 1) cap(c, C - 40 + i * 16, 10 + 84 * s * s, 10);
  }
  int pile = 24 * part(t, 1100, 1300);
  for (int i = -50; i <= 50; i++) {  // only what shows above the sides
    int h = pile * (1 - i * i / 2500.0f);
    c.drawFastVLine(x + i, 106 - h, h + 1, INK_AMBER);
  }
  c.fillRect(x - 60, 104 - hop, 120, 28, INK_MAIN);
  c.fillRect(x - 60, 116 - hop, 120, 5, INK_SHADE);
  wheel(c, x - 36, 141, x / 21.0f);
  wheel(c, x + 36, 141, x / 21.0f);
  ending(c, true, t < 900 ? "..." : "SOLD OUT!");
}

inline void failCaravan(Canvas& c, uint32_t t) {
  float tip = part(t, 350, 180);
  int away = t > 350 ? (t - 350) / 9 : 0;
  c.fillRect(0, 162, 240, 4, INK_SHADE);
  int left = 126, right = 126 + 26 * tip;  // the bed sags to the right
  for (int i = 0; i <= 104; i++) {  // the canvas top, leaning with it
    int by = left + (right - left) * i / 104;
    int h = 52 * sqrtf(1 - (i - 52) * (i - 52) / 2809.0f);
    c.drawFastVLine(66 + i, by - 10 - h, h, i % 26 < 3 ? INK_GREY : INK_WHITE);
  }
  thickLine(c, 62, left, 174, right, 24, INK_MAIN);
  wheel(c, 84, 141, 0);
  wheel(c, 156 + away, 141 - (away < 30 ? away / 3 : 10 * fabsf(cosf(away / 14.0f))), away / 21.0f);
  ending(c, false, tip > 0 ? "OH, WHEELY?" : "CREAK...");
}

// ---- water chip: bath time, or not a drop

inline void winWaterChip(Canvas& c, uint32_t t) {
  int level = 236 - 126 * ease(t / 1100.0f);
  for (int x = 0; x < 240; x += 4) {
    int y = level + 6 * sinf(x / 22.0f + t / 180.0f);
    c.fillRect(x, y, 4, 240 - y, INK_SHADE);
    c.fillRect(x, y, 4, 6, INK_MAIN);
  }
  int x = C + 10 * sinf(t / 420.0f), y = level - 12 + 6 * sinf(5.4f + t / 180.0f);
  c.fillEllipse(x, y, 40, 21, INK_AMBER);  // a rubber duck
  c.fillTriangle(x + 22, y - 6, x + 50, y - 24, x + 38, y + 8, INK_AMBER);
  c.fillCircle(x - 20, y - 30, 21, INK_AMBER);
  c.fillTriangle(x - 36, y - 36, x - 58, y - 27, x - 36, y - 20, INK_RED);
  c.fillCircle(x - 25, y - 35, t % 1300 < 120 ? 1 : 4, INK_BLACK);
  for (int i = 0; i < 4; i++) {
    int up = (t / 14 + i * 37) % 100;
    if (230 - up > level + 14) c.drawCircle(60 + i * 38, 230 - up, 4 + i % 2 * 2, INK_WHITE);
  }
  ending(c, true, t < 600 ? "" : "SPLASH!");
}

inline void failWaterChip(Canvas& c, uint32_t t) {
  c.fillRoundRect(48, 44, 82, 18, 5, INK_SHADE);  // a tap
  c.fillRoundRect(112, 44, 24, 42, 7, INK_SHADE);
  c.fillRect(88, 34, 10, 14, INK_SHADE);
  c.fillRoundRect(72, 27, 42, 10, 5, INK_MAIN);
  c.fillRoundRect(96, 140, 56, 32, 6, INK_GREY);  // a cup, waiting
  c.fillCircle(113, 152, 4, INK_WHITE);
  c.fillCircle(135, 152, 4, INK_WHITE);
  c.fillArc(124, 170, 7, 10, 210.0f, 330.0f, INK_WHITE);
  if (t < 900) {  // one drop, which goes back up
    int hang = 6 * part(t, 0, 600);
    c.fillCircle(124, 90 + hang - (t > 650 ? (t - 650) / 10 : 0), 6, INK_MAIN);
    c.fillRoundRect(112, 44, 24, 42, 7, INK_SHADE);
  } else {  // and dust
    for (int i = 0; i < 5; i++) {
      int fall = (t / 12 + i * 23) % 52;
      c.fillCircle(118 + i * 5 % 13, 88 + fall, 2, INK_AMBER);
    }
  }
  ending(c, false, t < 900 ? "..." : "BONE DRY");
}

// ---- ghoul horde: seeing stars, or lunch

inline void winGhouls(Canvas& c, uint32_t t) {
  int sag = 10 * part(t, 0, 200), sway = 6 * sinf(t / 240.0f);
  c.fillCircle(C + sway, 92 + sag, 46, INK_MAIN);
  c.fillRoundRect(94 + sway, 114 + sag, 52, 46, 11, INK_MAIN);
  cross(c, 101 + sway, 96 + sag, 8, INK_BLACK);
  cross(c, 139 + sway, 96 + sag, 8, INK_BLACK);
  c.fillRoundRect(102 + sway, 130 + sag, 36, 16, 5, INK_BLACK);
  c.fillRect(108 + sway, 130 + sag, 8, 10, INK_WHITE);
  c.fillRoundRect(120 + sway, 138 + sag, 14, 22, 7, INK_RED);  // tongue
  for (int i = 0; i < 5; i++) {
    float a = t / 330.0f + i * 1.2566f;
    int x = C + 62 * cosf(a), y = 52 + 13 * sinf(a);
    c.fillTriangle(x, y - 10, x - 8, y + 5, x + 8, y + 5, INK_AMBER);
    c.fillTriangle(x, y + 10, x - 8, y - 5, x + 8, y - 5, INK_AMBER);
  }
  ending(c, true, "BONK!");
}

inline void failGhouls(Canvas& c, uint32_t t) {
  // a mouth: it closes on you, opens, and closes for good
  float shut = t < 350 ? ease(t / 350.0f) : t < 800 ? 1 - .7f * ease((t - 350) / 450.0f)
             : ease((t - 800) / 200.0f) * .7f + .3f;
  int gap = 104 * (1 - shut);
  c.fillRect(0, 0, 240, 104 - gap, INK_MAIN);
  c.fillRect(0, 136 + gap, 240, 104, INK_MAIN);
  for (int i = 0; i < 7; i++) {
    int x = 6 + i * 34;
    if (i != 2) c.fillTriangle(x, 100 - gap, x + 30, 100 - gap, x + 15, 134 - gap, INK_WHITE);
    if (i != 4) c.fillTriangle(x - 16, 140 + gap, x + 14, 140 + gap, x - 1, 106 + gap, INK_WHITE);
  }
  if (t > 1000) {
    c.fillCircle(84, 66, 17, INK_BLACK);
    c.fillCircle(156, 66, 17, INK_BLACK);
    c.fillCircle(84, 66, 7, INK_RED);
    c.fillCircle(156, 66, 7, INK_RED);
    c.fillRoundRect(62, 176, 116, 32, 8, INK_BLACK);
    ending(c, false, t < 1700 ? "CHOMP" : "*BURP*");
  } else {
    ring(c, 0, 1, INK_RED);
  }
}

// ---- defend the town: fireworks, or it's gone. All of it.

inline void house(Canvas& c, int x, int y, int lit) {
  c.fillTriangle(x, y - 40, x - 44, y, x + 44, y, INK_MAIN);
  c.fillRect(x - 32, y - 2, 64, 40, INK_WHITE);
  c.fillRect(x - 8, y + 12, 16, 26, INK_SHADE);
  c.fillRect(x - 26, y + 8, 12, 12, lit);
  c.fillRect(x + 14, y + 8, 12, 12, lit);
}

inline void winSettlement(Canvas& c, uint32_t t) {
  const int INKS[] = {INK_GREEN, INK_AMBER, INK_MAIN, INK_WHITE};
  const int WHERE[][2] = {{62, 74}, {172, 62}, {118, 44}, {52, 104}, {188, 100}};
  for (int i = 0; i < 7; i++) {
    int since = (int)t - i * 340;
    if (since < 0 || since > 900) continue;
    float grow = since / 900.0f, r = 34 * (1 - (1 - grow) * (1 - grow));
    for (int k = 0; k < 10; k++) {
      float a = k * .6283f;
      c.fillCircle(WHERE[i % 5][0] + r * cosf(a), WHERE[i % 5][1] + r * sinf(a) + 12 * grow * grow,
                   5 - 3 * grow, INKS[i % 4]);
    }
  }
  c.fillRect(0, 168, 240, 4, INK_SHADE);
  house(c, C, 130 - 5 * fabsf(sinf(t / 170.0f)), INK_AMBER);
  ending(c, true, "HOME SAFE");
}

inline void failSettlement(Canvas& c, uint32_t t) {
  float lift = ease(part(t, 500, 1200)), leave = part(t, 1800, 700);
  int x = C + 190 * leave * leave, y = 58 - 30 * leave;
  c.fillRect(0, 168, 240, 4, INK_SHADE);
  if (t > 300 && t < 1800) {  // the beam
    c.fillTriangle(C, 40, 58, 168, 182, 168, INK_DARK);
    for (int i = 0; i < 3; i++) {
      int up = 168 - (t / 9 + i * 34) % 100;
      c.drawFastHLine(C - (up - 40) / 2, up, up - 40, INK_SHADE);
    }
  }
  if (lift < 1) {
    house(c, C + (lift > 0 ? 3 * sinf(t / 50.0f) : 0), 130 - 62 * lift, t / 150 % 2 ? INK_AMBER : INK_BLACK);
  } else {  // the path to nowhere, and a mailbox
    c.fillRect(148, 142, 5, 26, INK_GREY);
    c.fillRoundRect(138, 132, 26, 14, 5, INK_MAIN);
    c.fillRect(160, 122, 3, 14, INK_RED);
  }
  c.fillArc(x, y - 6, 0, 28, 180.0f, 360.0f, INK_WHITE);  // a saucer
  c.fillCircle(x, y - 16, 8, INK_GREEN);
  c.fillEllipse(x, y, 60, 16, INK_GREY);
  for (int i = -2; i <= 2; i++) {
    c.fillCircle(x + i * 22, y + 2, 5, ((int)(t / 110) + i + 2) % 3 ? INK_SHADE : INK_AMBER);
  }
  ending(c, false, lift < 1 ? "UM..." : "EVICTED");
}

// ---- which one

struct Ending {
  void (*win)(Canvas&, uint32_t);
  void (*fail)(Canvas&, uint32_t);
};

const Ending ENDINGS[] = {  // in the order of QUESTS
    {winHack, failHack},           {winLockpick, failLockpick},
    {winSneak, failSneak},         {winFatMan, failFatMan},
    {winCaravan, failCaravan},     {winWaterChip, failWaterChip},
    {winGhouls, failGhouls},       {winSettlement, failSettlement},
};
static_assert(sizeof(ENDINGS) / sizeof(ENDINGS[0]) == QUEST_COUNT, "an ending for every quest");
