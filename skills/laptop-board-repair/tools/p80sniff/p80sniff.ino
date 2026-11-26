// 2-channel edge recorder for ESP32-C3 SuperMini (3.3 V logic only!).
// CH_A = GPIO3, CH_B = GPIO4, GND common with target.
// Serial (USB CDC, any baud): 'a' = arm. Waits for first edge, then polls the
// GPIO input register with interrupts off and records every change with the CPU
// cycle counter (160 MHz). Stops at MAXE edges, IDLE_MS silence or MAX_MS total.
// Dump: "S <cpu_mhz> <initA> <initB>" then "<dt_cycles> <A><B>" per edge, then "END n".
#include <Arduino.h>
#include "soc/gpio_reg.h"
#include "esp_cpu.h"
#include "esp_task_wdt.h"
#include "soc/usb_serial_jtag_reg.h"

#define PIN_A 3
#define PIN_B 4
static int MAXE = 0;
static uint32_t *tc;
static uint8_t *st;

static inline uint8_t rd() {
  uint32_t v = REG_READ(GPIO_IN_REG);
  return ((v >> PIN_A) & 1) << 1 | ((v >> PIN_B) & 1);
}

void capture(uint32_t idle_ms, uint32_t max_ms) {
  const uint32_t mhz = getCpuFrequencyMhz();
  const uint32_t idle_c = idle_ms * mhz * 1000UL, max_c = max_ms * mhz * 1000UL;
  uint8_t init = rd();
  Serial.printf("# armed, idle A=%d B=%d, waiting for edge...\n", init >> 1, init & 1);
  Serial.flush();
  // wait (with interrupts on) for first change, up to 120 s
  uint32_t t0 = millis();
  while (rd() == init) { if (millis() - t0 > 120000) { Serial.println("# timeout"); return; } }
  portDISABLE_INTERRUPTS();
  uint32_t start = esp_cpu_get_cycle_count(), last = start;
  uint8_t prev = init; int n = 0;
  // Interrupts are re-enabled for a moment every ~20 ms so the interrupt
  // watchdog (300 ms) and USB stay alive; a pending ISR may hide edges for a few us.
  const uint32_t chunk_c = 20 * mhz * 1000UL;
  uint32_t chunk = start;
  for (;;) {
    uint8_t s = rd();
    uint32_t now = esp_cpu_get_cycle_count();
    if (s != prev) { tc[n] = now - start; st[n] = s; prev = s; last = now; if (++n >= MAXE) break; }
    else if (now - last > idle_c || now - start > max_c) break;
    if (now - chunk > chunk_c) { portENABLE_INTERRUPTS(); __asm__ __volatile__("nop"); portDISABLE_INTERRUPTS(); chunk = now; }
  }
  portENABLE_INTERRUPTS();
  Serial.printf("S %u %d %d\n", (unsigned)mhz, init >> 1, init & 1);
  for (int i = 0; i < n; i++) Serial.printf("%d %u %d%d\n", i, (unsigned)tc[i], st[i] >> 1, st[i] & 1);
  Serial.printf("END %d\n", n);
}

void captureNow(uint32_t idle_ms, uint32_t max_ms) {
  const uint32_t mhz = getCpuFrequencyMhz();
  const uint32_t idle_c = idle_ms * mhz * 1000UL, max_c = max_ms * mhz * 1000UL, chunk_c = 20 * mhz * 1000UL;
  uint8_t init = rd(), prev = init; int n = 0;
  portDISABLE_INTERRUPTS();
  uint32_t start = esp_cpu_get_cycle_count(), last = start, chunk = start;
  for (;;) {
    uint8_t s = rd(); uint32_t now = esp_cpu_get_cycle_count();
    if (s != prev) { tc[n] = now - start; st[n] = s; prev = s; last = now; if (++n >= MAXE) break; }
    else if (now - start > max_c || (n > 0 && now - last > idle_c && now - start > 1000UL * mhz * 1000UL)) break;
    if (now - chunk > chunk_c) { portENABLE_INTERRUPTS(); __asm__ __volatile__("nop"); portDISABLE_INTERRUPTS(); chunk = now; }
  }
  portENABLE_INTERRUPTS();
  Serial.printf("S %u %d %d\n", (unsigned)mhz, init >> 1, init & 1);
  for (int i = 0; i < n; i++) Serial.printf("%d %u %d%d\n", i, (unsigned)tc[i], st[i] >> 1, st[i] & 1);
  Serial.printf("END %d\n", n);
}

// Ring recorder: keeps the last MAXE edges (time delta to previous edge, state)
// until any byte arrives over USB, then dumps them oldest first in the usual
// "S/idx t state/END" format with cumulative times. B left floating, A pulled down.
void ringRecord(bool pullA = true) {
  const uint32_t mhz = getCpuFrequencyMhz(), chunk_c = 20 * mhz * 1000UL;
  pinMode(PIN_A, pullA ? INPUT_PULLDOWN : INPUT); pinMode(PIN_B, INPUT);
  Serial.println("# ring recording; send any byte to dump"); Serial.flush();
  delay(50); while (Serial.available()) Serial.read();
  uint8_t prev = rd(), first_prev = prev; int head = 0; uint32_t count = 0;
  esp_task_wdt_deinit();  // busy loop below would starve the idle task
  // interrupts stay ON here (USB must work); ISRs may delay a timestamp by a few us
  uint32_t last = esp_cpu_get_cycle_count(), chunk = last;
  for (;;) {
    uint8_t s = rd(); uint32_t now = esp_cpu_get_cycle_count();
    if (s != prev) { tc[head] = now - last; st[head] = s | (prev << 4); prev = s; last = now; if (++head >= MAXE) head = 0; count++; }
    if (now - chunk > chunk_c) { chunk = now; if (Serial.available() > 0) break; }
  }
  while (Serial.available()) Serial.read();
  int n = count < (uint32_t)MAXE ? (int)count : MAXE;
  int idx0 = count < (uint32_t)MAXE ? 0 : head;
  uint8_t init = count < (uint32_t)MAXE ? first_prev : (st[idx0] >> 4);
  Serial.printf("S %u %d %d\n", (unsigned)mhz, (init >> 1) & 1, init & 1);
  uint64_t t = 0;
  for (int i = 0; i < n; i++) {
    int k = (idx0 + i) % MAXE;
    if (i) t += tc[k];
    Serial.printf("%d %llu %d%d\n", i, (unsigned long long)t, (st[k] >> 1) & 1, st[k] & 1);
  }
  Serial.printf("END %d (total edges %lu)\n", n, (unsigned long)count);
}

void setup() {
  Serial.setTxBufferSize(8192);
  Serial.begin(115200);
  Serial.setTxTimeoutMs(2000);
  pinMode(PIN_A, INPUT_PULLDOWN); pinMode(PIN_B, INPUT_PULLDOWN);  // floating lines read 0, not 50 Hz hum
  for (int n = 40000; n >= 5000; n -= 5000) {
    tc = (uint32_t*)malloc(n * 4); st = (uint8_t*)malloc(n);
    if (tc && st) { MAXE = n; break; }
    free(tc); free(st);
  }
}

void loop() {
  if (Serial.available()) {
    char c = Serial.read();
    if (c == 'a') capture(300, 3000);
    else if (c == 'l') capture(2000, 15000);
    else if (c == 'i') Serial.printf("# p80sniff MAXE=%d A=GPIO%d B=GPIO%d\n", MAXE, PIN_A, PIN_B);
    else if (c == 'n') { pinMode(PIN_A, INPUT); pinMode(PIN_B, INPUT); Serial.println("# pull: none"); }
    else if (c == 'u') {  // UART bridge: EC TX (GPIO4) at 115200 8N1 -> USB, forever (reset to exit)
      Serial.println("# uart bridge 115200 on GPIO4"); Serial.flush();
      Serial1.setRxBufferSize(4096); Serial1.begin(115200, SERIAL_8N1, PIN_B, -1);
      for (;;) { int k = Serial1.available(); if (k > 0) { uint8_t buf[256]; int r = Serial1.readBytes(buf, k > 256 ? 256 : k); Serial.write(buf, r); } else delay(1); }
    }
    else if (c == 'p') {  // bridge UART until "Nb" appears, then edge-capture both pins for 3 s, dump, repeat
      Serial.println("# bridge + auto-capture after 'Nb'"); Serial.flush();
      pinMode(PIN_A, INPUT); pinMode(PIN_B, INPUT);
      Serial1.setRxBufferSize(4096); Serial1.begin(115200, SERIAL_8N1, PIN_B, -1);
      char last = 0;
      for (;;) {
        int ch = Serial1.read();
        if (ch < 0) { delay(1); continue; }
        Serial.write((uint8_t)ch);
        if (last == 'N' && ch == 'b') { Serial.println("\n# >>> capture"); Serial.flush(); captureNow(400, 4000); Serial.println("# <<< back to bridge"); }
        last = (char)ch;
      }
    }
    else if (c == 'r') ringRecord();
    else if (c == 'R') ringRecord(false);  // no pulls at all (e.g. SMBus sniffing)
    else if (c == 'g') {  // wait (forever) for channel B low longer than 100 us, then record 15 s
      pinMode(PIN_A, INPUT_PULLDOWN); pinMode(PIN_B, INPUT);
      const uint32_t mhz = getCpuFrequencyMhz(), need = 100 * mhz;
      Serial.println("# waiting for B low > 100 us (power-on attempt)..."); Serial.flush();
      for (;;) {
        uint32_t k = 0;
        while (rd() & 1) { if (++k == 200000) { k = 0; vTaskDelay(1); } }
        uint32_t t0 = esp_cpu_get_cycle_count();
        while (!(rd() & 1)) { if (esp_cpu_get_cycle_count() - t0 > need) break; }
        if (esp_cpu_get_cycle_count() - t0 > need) break;
      }
      Serial.println("# triggered"); captureNow(2000, 15000);
    }
    else if (c == 'm') { pinMode(PIN_A, INPUT_PULLDOWN); pinMode(PIN_B, INPUT); Serial.println("# pull: A down, B none"); }
    else if (c == 'd') { pinMode(PIN_A, INPUT_PULLDOWN); pinMode(PIN_B, INPUT_PULLDOWN); Serial.println("# pull: down"); }
    else if (c == 'w') { uint32_t t0 = millis(); uint8_t p = 0xff; uint32_t cnt = 0; while (millis() - t0 < 15000) { uint8_t s = rd(); if (s != p) { cnt++; if (cnt < 400) Serial.printf("# %lu ms A=%d B=%d\n", millis() - t0, s >> 1, s & 1); p = s; } } Serial.printf("# watch done, %lu changes\n", cnt); }
    else if (c == 's') { uint8_t s = rd(); Serial.printf("# A=%d B=%d\n", s >> 1, s & 1); }
  }
}
