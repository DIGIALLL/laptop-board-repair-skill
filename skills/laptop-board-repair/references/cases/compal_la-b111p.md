# Compal LA-B111P (ZIVY2/ZIVY3) — Lenovo Y50-70 / Y70-70

Collected 2026-11-26: 21 forum threads (badcaps via a real browser, vlab.su, ascnb1.ru, bios-mods; elektroda timed out). Every designator below was checked against the LA-B111P boardview. ✔ = confirmed by the thread author or by us, ○ = hint without confirmation.

## Our boards (3 units, 2026-11)
- ✔ Without the original Lenovo adapter (ID pin) input FETs PQ301/PQ302 stay closed, B+ 2–4 V — **not a fault**.
- ✔ ~4 s boot loop, black screen → torn inductor L1 (+PCH_VCC), bridged → boots.
- ✔ Boot loop gone after moving RAM to the other slot; then no picture → corrupted DXE volume in BIOS (LZMA breaks), reflashed 9ECN43WW + machine data block.

## From forums — confirmed
| Symptom | Found | What was done | Source |
|---|---|---|---|
| Dead, no LEDs; B+ (PL301) 1.3–1.4 Ω | Injection 1 V on PL301 → 1.34 A, PU1102 and a cap next to it heat up | Removed PC1118/PC1119 (CPU_B+, 10 µF 25 V 0805) → short gone; later PU1103 blew, replaced PU1102/PU1103 + cap → powers on (then no picture, no final result) | [badcaps 57868](https://www.badcaps.net/forum/showthread.php?t=62826) |
| Dead | Shorted PC305 (CHG_B+) | Replaced PC305 → works, but input FETs heat; PQ302 P3–P2 1.8 Ω, PQ303 BATT+–B+ 3.5 Ω | [badcaps 89694](https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-laptops-tablets-and-mobile-devices/89694-lenovo-y50-70-vin-mosfets-gets-hot-possible-short) |
| PQ301 hot on adapter, DC jack melting; fine on battery | PU301 with a hole; PQ312 shorted D–S | Replaced PQ312 → "works perfect" | [badcaps 75561](https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-laptops-tablets-and-mobile-devices/75561-lenovo-y50-70-pq301-overheating) |
| After clearing a short no power-on, PU301 (BQ24737) at 80 °C | — | Replaced PU301 → power button LED on, no hot spot (no final result) | same thread, p. 1–2 |
| Black screen after BIOS mod/undervolt | — | SPI flashed with a programmer → "immediately started" | [bios-mods](https://www.bios-mods.com/forum/Thread-Lenovo-Y50-70-soft-bricked?page=2) |
| No start (after reverse polarity; SR17E and SY8208BQNC already replaced) | — | EC KB9022Q **rev C → D** "all works"; 3rd VCORE phase burnt | [ascnb1 135016](https://www.ascnb1.ru/forma1/viewtopic.php?f=232&t=135016) |
| No picture, dGPU dying | — | Removed PL901/PL905/PL906 (B+ → GPU_B+) → "works in UMA" | [ascnb1 136542](https://ascnb1.ru/forma1/viewtopic.php?f=232&t=136542) |

## Reference numbers (from forums)
**Inductor voltages, adapter, no battery** ([badcaps 58300](https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/troubleshooting-laptops-tablets-and-mobile-devices/58300-lenovo-y50-70-no-touch-power-on-but-no-display); board with no picture but rails up — use as a guide):

| Inductor | Standby, V | After button, V |
|---|---|---|
| PL101/PL102 (input) | 20.5 | 20.5 |
| PL401 / PL501 / PL503 / PL701 (B+) | 19.9 | 19.6 |
| PL402 (+3VALW) / PL404 (+5VALW) | 3.3 / 5.0 | 3.3 / 5.1 |
| PL502 (DDR3L) | 0 | 1.5 |
| PL702 | 0 | 1.0 |
| PL902–PL904 (GPU) | 0 | 0.9 |
| PL1102–PL1104 (VCORE, 3 phases) | 0 | 1.7 |
| PL1201 / PL1202 | 0 | 5 / 12.2 |

- Resistance to ground on healthy rails (same thread): PL1102–1104 ~17 Ω, PL902–904 ~13–14 Ω, PL502 ~188 Ω, PL702 ~64 Ω, PL402 ~10 kΩ, PL404 ~22 kΩ. PL301 (B+) 1.4 Ω is a short.
- **Substitutes:** PQ312 = AON7752 → AON7408 / AON7506 / E070BN (N-channel). PQ301/PQ302 AO4455 must **not** be replaced with AO4433 (pulsed drain current too low, burns).
- Input path: PR302 is the ACP/ACN current shunt (BOTTOM). Lift PR302 → PQ301 cold → look further along B+.

## Hints without confirmation (○)
- +3VALW short, 2 V on PJ401 heats PCH U2 → PCH suspected ([vlab 77920](https://vlab.su/viewtopic.php?f=58&t=77920)).
- Button: LED for a fraction of a second, EC_RSMRST# 0 V, PQ301/302 gates 7–8 V → EC/BIOS suggested ([vlab 108959](https://vlab.su/viewtopic.php?f=58&t=108959)).
- No power-on without battery, input sags to 15 V on button → PQ301/302/303/310/312 and PU301 replaced — did not help ([ascnb1 135445](https://www.ascnb1.ru/forma1/viewtopic.php?f=232&t=135445)).
- Probe KB9022 (EC) pins only with needles — standard probes short adjacent pins.

## What the pilot showed
- Forum faults on this board are mostly **input/charger and B+ shorts**, then BIOS/EC. After the original-adapter check, start there.
- Our 3 cases: forums would have pointed to the BIOS one; the torn L1 is not on any forum; the adapter ID requirement is not mentioned.
- 7 of 21 threads had a confirmed result (~1/3).
