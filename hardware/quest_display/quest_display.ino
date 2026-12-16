// The quest insert: a round 240x240 GC9A01 display at the left ramp, driven by
// an ESP32 (WROOM-32). MPF sends it one-line messages over USB (115200 baud).
// Until the first message arrives it runs a demo of every screen.
//
// Wiring, loading and the messages: docs/build/quest-display.md
// Needs the LovyanGFX library (Arduino IDE: Library Manager).

#define LGFX_USE_V1
#include <LovyanGFX.hpp>

typedef LGFX_Sprite Canvas;
#include "screens.h"

// Display wiring: ESP32 GPIO numbers
const int PIN_SCLK = 18;  // SCL / CLK
const int PIN_MOSI = 23;  // SDA / MOSI / DIN
const int PIN_CS = 5;
const int PIN_DC = 16;
const int PIN_RST = 17;

// 0-3, in quarter turns: whichever way up the display ends up mounted
const int ROTATION = 0;

// SPI speed. If the picture is scrambled or speckled on long wires, try 10 MHz.
const uint32_t SPI_HZ = 27000000;

class QuestDisplay : public lgfx::LGFX_Device {
  lgfx::Panel_GC9A01 panel;
  lgfx::Bus_SPI bus;

 public:
  QuestDisplay() {
    auto b = bus.config();
    b.spi_host = VSPI_HOST;
    b.spi_mode = 0;
    b.freq_write = SPI_HZ;
    b.pin_sclk = PIN_SCLK;
    b.pin_mosi = PIN_MOSI;
    b.pin_miso = -1;
    b.pin_dc = PIN_DC;
    bus.config(b);
    panel.setBus(&bus);

    auto p = panel.config();
    p.pin_cs = PIN_CS;
    p.pin_rst = PIN_RST;
    p.pin_busy = -1;
    p.panel_width = 240;
    p.panel_height = 240;
    p.readable = false;
    p.invert = true;  // GC9A01 panels show negative colors without this
    p.rgb_order = false;  // true if red and blue are swapped
    p.bus_shared = false;
    panel.config(p);
    setPanel(&panel);
  }
};

QuestDisplay display;
// Drawn off-screen, then sent in one go, so nothing flickers. 16 palette
// colors take 29KB; a full-color frame (115KB) doesn't reliably fit in RAM.
LGFX_Sprite canvas(&display);
Screens screens;

char line[48];
size_t lineLength = 0;
bool lineTooLong = false;

void readMessages() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\r') continue;
    if (c != '\n') {
      if (lineLength < sizeof(line) - 1) line[lineLength++] = c;
      else lineTooLong = true;
      continue;
    }
    line[lineLength] = 0;
    if (lineLength > 0) {
      bool ok = !lineTooLong && screens.message(line, millis());
      Serial.println(ok ? "OK" : "ERR");
    }
    lineLength = 0;
    lineTooLong = false;
  }
}

void setup() {
  Serial.begin(115200);
  display.init();
  display.setRotation(ROTATION);
  display.fillScreen(0);
  canvas.setColorDepth(4);
  if (!canvas.createSprite(240, 240) || !canvas.createPalette()) {
    Serial.println("ERR no memory for the canvas");
    while (true) delay(1000);
  }
  // The board restarts whenever the PC opens the port: wait for this line
  // before sending anything.
  Serial.println("READY quest_display 1");
}

void loop() {
  readMessages();
  screens.draw(canvas, millis());
  canvas.pushSprite(0, 0);
}
