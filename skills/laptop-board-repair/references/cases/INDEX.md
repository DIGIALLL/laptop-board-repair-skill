# Case index: board → models → what it was

One line per board. Search by board number or model: `grep -i "LA-B111P\|Y50" INDEX.md`, then open only the linked file.
✔ cause confirmed by measurement and a working board · ○ no final result / case closed · **F** = forum summary available.

| Board | Models | What it was (short) | Details |
|---|---|---|---|
| Compal LA-B111P (ZIVY2/3) | Lenovo Y50-70, Y70-70 | ✔ needs original adapter with ID (B+ 2–4 V otherwise — normal); ✔ ~4 s boot loop — torn inductor L1 (+PCH_VCC), bridged; ✔ boot loop gone after moving RAM to the other slot, then no picture — corrupted DXE volume in BIOS, reflashed. **F:** input FETs/charger (PQ301/302/303/310/312, PU301), shorted PC305 and CPU_B+ caps PC1118/1119, EC KB9022Q rev C→D, UMA by removing PL901/905/906 | [compal_la-b111p.md](compal_la-b111p.md) |
| Compal LA-H32AP | HP 255 G8 (AMD) | ✔ BIOS F.37 + solder bridge D3↔VCC under the SPI flash (broke Quad reads); powers on only with original HP adapter | — |
| Compal LA-F841P (DPK54) | HP Pavilion Gaming 15-cx | ○ boots; CPU holds 1.0–1.1 GHz / 9 W without overheating — looks like EC limit (PROCHOT/PL) | — |
| MSI MS-16P71 | MSI GL63 9SD | ✔ SUS and RSMRST# present, no SLP_S4# → RTC crystal Y8 32.768 kHz blown off (previous repair) | — |
| LCFC NM-A321 (AIUU2) | Lenovo Yoga 3 Pro 1370 | ✔ 20 V got into VUSB: burnt ceramics C282/PC84, current shunt PR53, U40 TPS2553 — removed/replaced, boots | — |
| LCFC NM-B241 (DG421) | Lenovo IdeaPad 320-15ISK/IKB | ✔ BIOS dump analysed: code intact, only ME/NVRAM/EC log changed — firmware not the fault | — |
| LCFC (FRU 5B20R19904) | Lenovo IdeaPad 330-15IKB | ✔ "no Radeon 530" → BIOS Graphic Device was UMA Only | — |
| LCFC NM-A102 (VIVL0) | ThinkPad T440 | ○ no picture, no beep, fan spins: 1 flipped bit in RapidStartPei fixed — did not help; ○ second unit: no 5 V on USB (J33/J34, U53) | — |
| LCFC NM-A251 (AIVL0) | ThinkPad T450 | ○ closed, sold for parts; schematic PDF only → `tools/schnet` | — |
| Wistron Storm2 12302-1 | Acer Aspire S7-392 | ✔ global reset ~10 ms after H_CPUPWRGD, ~4 s loop, PLTRST# = 0 (SoC suspected for a month) → **SPI series resistors R2515 (flash SO → PCH) and R2513 (IO2) knocked off while soldering wires to the flash**; CS# was still toggling. Solder bridges → boots, picture; SPI left at 20 MHz. Earlier: corrupted DXE + hung EC → reflash | — |
| Wistron Storm 12223-1 (48.4WE05.011) | Acer Aspire S7-391 | ✔ no reaction to power button, 23 mA standby, VREG3/EC alive → **PR4106 open + cracked solder joint on PR4108 (2.2 Ω bootstrap resistors of TPS51275 PU4103, TOP side)** → boots. Same fix confirmed twice on forums (elvikom t73967, vlab t=144158). Pitfall: silkscreen "PR4106" sits next to PC4126 — check the placement PDF before removing a part. **Battery will not charge on the bench:** BI (BTY1 pin 3) → R3902 10k → H19 (sheet 97, copper screw pad at board edge) → GND only through the screw; without it the gauge sets TCA and keeps FETs off. Screw in → BI = 10k, charging ~9 W | — |
| Intel NUC7 | NUC7i3/i5 | ✔ 0.5 A, no USB/video/fan → corrupted ME region, ME transplanted from a donor NUC7 | — |

## How to add
- After a repair (or when a case is closed) — one line: board, models, ✔/○ + cause in 1–2 sentences, link to details.
- Forum summary for a board — a separate file `<maker>_<board>.md` (like `compal_la-b111p.md`); here only "**F:** …".
- Detailed case — `<maker>_<board>.md` from [TEMPLATE.md](TEMPLATE.md).
- Designators only after checking against the boardview/schematic.
