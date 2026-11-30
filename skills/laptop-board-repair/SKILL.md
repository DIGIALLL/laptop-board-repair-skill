---
name: laptop-board-repair
description: Rules and order of work for board-level laptop motherboard repair (no power, no POST, boot loop, shorts, BIOS/EC, multimeter and oscilloscope measurements, boardview, SPI programmer). Load once at the start of a board repair, not before every reply.
---

# Laptop motherboard repair — working rules

Read once at the start of a repair. Keep everything about one board in `boards/<board>/NOTES.md` (see "Notes per board").

## Start
1. Read `boards/<board>/NOTES.md` if it exists. Do not retell previous sessions.
2. Look up cases first: `grep -i "<board number>\|<model>" references/cases/INDEX.md`. Open only the file that line points to.
3. Find nets and parts with a script, not by eye (paths are relative to this skill folder): `python -I tools/boardview/gencad.py <file.cad> net|part|find|parts <name>` (GenCAD), `bdvq.py` (Honhan .bdv after `bdv2txt.py`), `tools/schnet/schnet.py` (schematic PDF only, no boardview). Escape `+` in net names: `'\+3VS'`.
4. Board side: write TOP/BOTTOM exactly as the boardview names it, and always give the side next to a test point.
5. **Never invent reference designators.** Every part (PR53, Y8, PQ12…) or net you name must first be found in the boardview/schematic. Not found → say so and give the closest matches. Never use a designator "from memory" of another board — designators differ between boards and even revisions.
6. Ask for measurements **as files**: PSU current log (CSV), scope screenshots with scales/trigger/measurements visible and named by channel, logic analyzer captures. What to set up and how: `references/bench.md`.
7. Keep an **"Open questions"** section in `NOTES.md`: things not yet checked or contradicting measurements. Close each with a date and a number.

## Solved cases on forums — before measuring (5–10 min)
While the board is being disassembled: search by **board number** (LA-B111P, NM-A321, DA0…, 6050A…, MS-16P71) + symptom, in English and the local language.
- Where: badcaps.net, vinafix.com, ifixit Answers, Rossmann forum, elektroda.pl, vlab.su, notebook1 (ascnb1.ru), remont-aud.net. Query like `"LA-B111P" no power fixed`.
- badcaps/vinafix often refuse automated fetching (HTTP 403) — open them in a real browser.
- Count **only threads with a confirmed result** from the thread author ("replaced X — works"). A "[SOLVED]" tag in the title is not enough: check the text. Roughly 1 thread in 3 has a confirmed fix.
- Write a "From forums" section in `NOTES.md`: symptom → what was replaced → link. It is a hint where to look first, not a diagnosis. Verify by measurement; check designators against the boardview.

## Inspection BEFORE measuring (5 min, mandatory)
The board may have been in someone else's repair — then the fault is often what was broken or lost during it.
1. Photos of both sides + **close-ups of every place with rework traces**: kapton, flux, burn marks, scorched underfill near BGA, hand soldering, re-soldered flash/EC.
2. **Empty pads with solder bumps = a part was there and got blown off**, especially near places heated with hot air.
3. **Check all crystals against the boardview:** `gencad.py <cad> parts "^Y[0-9]"` (also listed in CARD.md) → every Y* (32.768 kHz RTC, 24/25/27 MHz, GPU/LAN crystal) must be on the board. A missing RTC crystal looks exactly like a dead PCH.
4. Record rework traces as a hint, but **do not conclude "the heated part is guilty"** without a measurement.
5. **The symptom changed after OUR work** (soldered wires, clip, replaced part) → first look for what we damaged: inspect and ohm out every part within ~3 mm of where we soldered, and only then build a new fault theory. Acer S7-392 (12302-1): wires soldered to the SPI flash knocked off two 0201 series resistors; a month was spent suspecting the SoC.

## Board card — before the first measurement
`python -I tools/boardview/board_card.py <file.cad> boards/<board>/CARD.md` — tables of test points by group (input/charger, always-on rails, S0 rails, power sequence, SPI flash, UART/P80) with convenient points and sides. Add by hand: flash marking and voltage, BIOS family, EC UART points. The technician fills the "Measured" column **with units**; take readings from CARD.md, not from chat.

## Order of work: cheap checks first (10–15 min)
Do not start deep diagnostics until this list is done:
1. **Original power adapter** (not a bench supply), no battery. LED, fan, sound.
2. **Current on power button** (bench supply with current log — only for this step; `tools/psu/`, see `references/bench.md`): 0 mA — button/EC/standby; ~10 mA and nothing more — CPU/APU does not start; short peak then drop — fails in S0; steady 0.3–0.8 A — running, look at video/memory.
3. **Shorts on main rails** with no power (input, B+, ALW, S0, VCORE/VSOC, VDDQ) — exact Ohms.
4. **Memory:** none / another module / another slot.
5. **CMOS/RTC reset.**
6. **External monitor** (HDMI) — even if the panel is present.
7. Keyboard connected — watch Caps Lock blink codes (HP).
Only after that — power sequence, BIOS, EC.

## Board power — the main rule
- **Test power-on with the ORIGINAL adapter.** HP, Dell, Lenovo and other "smart" jacks read an ID pin; without it the EC sets minimum input current or the input FETs never open (Lenovo Y50: B+ stays at 2–4 V). On a bench supply you can spend half a day hunting a non-existent fault.
- Bench supply — only for short hunting, standby and current logging. If the board dies in <1 s on a bench supply, check on the original adapter first.
- Brand quirks: `references/brands.md`.

## Measurements
- Always give the point, the side, the expected value and what a deviation means. One main step at a time.
- **Confirm units:** the technician may measure voltage with power on instead of resistance. Do not conclude "short" until it is clear these are Ohms with no power.
- **Re-ask doubtful numbers:** "tens" may mean 0.0x Ω. Do not build a theory until it is clear whether it is 0.05 Ω or 50 Ω.
- A multimeter does not see pulses shorter than ~0.5 s. Power sequence signals (SLP_S3#, SUSP#, VR_ON, PG) — oscilloscope, CH1 = SLP_S3# as reference.
- **Do not conclude "no signal" if the measurement could be outside the power-on window** (AMD S0 window can be ~0.6 s).
- Shorts are found by the exact number in Ohms (zero the probes); the continuity beeper also beeps at 10–30 Ω.
- **Locating a short (injection):** no adapter, no battery. Feed the shorted rail from a bench supply at **no more than its nominal voltage** (VCORE/VDDQ/1.05 V — 0.5–1 V; B+ — start at 1 V), current limit 1–3 A. After 10–30 s find what heats up: finger, a drop of IPA (evaporates first on the culprit), thermal camera. If the whole CPU/PCH heats rather than a ceramic cap nearby — first lift the inductor/FET and confirm the short is really behind it.
- **Intermittent fault:** heat (60–80 °C hot air) or cool (freeze spray) one zone at a time and watch which one changes the behaviour. Short bursts of freeze spray near BGA — thermal shock.
- Filter/inductor on a rail: across it ≈0.0x Ω; measure the rail **after** the filter, not only before.
- RTC voltage OK (RTCVCC, RTCRST#) ≠ RTC running: check 32.768 kHz oscillation separately.

## Oscilloscope (cheap handheld, e.g. ZOYI ZT-703S)
- Bandwidth of such scopes is ~30–40 MHz — 24 MHz is visible. Probe and channel menu both ×10.
- **Trigger on the channel with the reference rail** (CH1 = first rail after the button, rising edge; move the trigger point left). After a settings reset the trigger source and ×10 may jump back.
- **50 Hz, 1–6 Vpp, the same on both channels = probe ground fell off / board unpowered**, not a signal. Before a capture: unpowered, both channels must be a flat 0.
- Narrow pulses (SPI CS#): DC input, peak detect, trigger on CS# falling edge, Normal, 20 µs/div.
- **Crystal: look at DC too.** A Pierce oscillator shows ~0.4–0.6 V DC on the crystal pins even if the crystal is dead. 0 V DC inside the window = the chip did not enable the oscillator (the fault is upstream, not the crystal).

## Power-on ladder — step by step, no skipping
Find **the first step that is not met** and dig only there. Confirm each step with a measurement, not "by logic".
1. Input (DC_IN after the jack) → after input FETs (B+) → charger sees the adapter (ACOK).
2. Always-on rails (+3VALW/+5VALW). On some boards present immediately, on others (HP AMD) only after the button.
3. EC alive: EC reset high, EC releases RSMRST# (in standby or after the button), reacts to the button (PWR_SW# falls → EC enables something).
4. Chipset standby rails (S5/SUS/PRIM; names vary: SUS_ON/S5_ON/EC_ON → +3VSUS/+3V_PRIM, +1.05V, +1.8V). **The window can be ~100–200 ms** — the EC turns everything off if the chipset does not answer; a multimeter will not see it → scope, CH1 = SUS rail.
5. RSMRST# after SUS rails (Intel ≥10 ms).
6. **Chipset starts:** RTC 32.768 kHz oscillates ALWAYS (in standby, from RTCVCC); after RSMRST# — 24 MHz (Intel) / 48 MHz (AMD) crystal and **flash reads (CS# pulses)**.
7. SLP_S5#/S4#/S3# go high → S0 rails → PG → PLTRST# → POST/picture.

### "SUS present, RSMRST# present, no SLP_S4#/S3#" — check order (Intel/AMD)
1. **RTC crystal 32.768 kHz:** is the part there? sine ~30.5 µs on the output pin (RTCX2/X32KO) in standby, ×10 probe on the output, not the input.
2. Does the chipset read the flash: CS#, trigger on falling edge. No reads → firmware is NOT the first suspect. **CS# active ≠ the chipset gets data** — see "Firmware — when to suspect it".
3. 24/48 MHz crystal inside the window + its DC bias, oscillator supply (VCCA_XTAL).
4. All chipset supplies **after filters** (VCCPRIM_*, VCCA_*PLL*) and internal LDO caps (VCCDSW_1P05_CAP — on boards without Deep Sx it appears only with the SUS rail; 0 in standby is normal).
5. Only then: PWRBTN# from EC to chipset, firmware (dump), BGA cracks, the chipset itself.

### Firmware — when to suspect it
- Suspect BIOS/ME only if **the chipset reads the flash** (CS# active) but goes no further. No flash access at all → not firmware.
- **Confirm "reads" by data, not by CS#:** the flash SO (MISO) line must toggle **on the chipset side** (after the series resistor) during CS# low. How much: an ME/BIOS load is long dense bursts; 1–2 short transactions of 3–6 µs per cycle = the chipset read a few bytes (descriptor signature) and gave up → broken data line / blank flash, not "ME is loading".
- Intel: H_CPUPWRGD arrives, then a global reset ~10 ms later, PLTRST# stays 0, ~4 s loop → first check that flash data reaches the PCH (ME did not load), the SoC only after that.
- Dump parsed and intact (descriptor, FPT, ME code matches a reference of the same version, UEFI volumes decompress) → leave firmware alone, look for hardware.
- AMD dump: `python -I -m psptool -E dump.bin` — check that every PSP entry is `verified`, not only directories.

### EC UART is not always available
- Check in the boardview where EC UART TX/RX really go: a connector/test point or an **unpopulated jumper (NC)**.
- TX idle at 0 V instead of 3.3 V = UART disabled in firmware. No log — not a fault; continue with the ladder.

## AMD power sequence (HP/Compal example) — where to look
ALW rails enabled by EC on the button (absent in deep sleep — normal) → RSMRST# → PBTN_OUT# → SLP_S5#/SLP_S3# from APU → SYSON → SUSP#, VR_ON → VDDCORE/VDDSOC → VGATE (VR PG → EC) → APU_PWRGD. Whoever falls first on the way down (1–10 ms/div) is the suspect; then check its supply/input.

## BIOS / SPI flash
- Flash voltage from the boardview (SPI_VCC). 1.8 V parts (XM25QU, W25Q..FW, GD25LQ, MX25U) — only through a 1.8 V adapter; a CH341A outputs 3.3 V/5 V logic.
- Read **in a socket with the chip removed**; an in-circuit clip gave shifted bits. Need two identical dumps (sha256). **A dump contains the Windows key and serial numbers — never publish it.**
- HP: the official image is a softpaq; run it and choose **Copy** → decrypted image. Move the HP data block (serial, "HP EEPROM DATA AREA") into the clean image; keep NVRAM clean. Verify by reading back.
- After soldering the flash: check adjacent pins for bridges, pins ↔ pull-ups, and neighbouring parts. A D3↔VCC bridge under the flash breaks Quad reads.
- **After soldering wires or using a clip on the flash — ohm out the SPI series resistors** (CS#, CLK, SI, SO, IO2, IO3; usually 15–33 Ω, 0201, 1–2 mm from the pins) from the flash pin to the chipset/EC side. An asymmetric pair (the IO3 resistor is there, the IO2 one is missing) → almost certainly knocked off. A programmer on the flash pins reads around these resistors — the dump is perfect while the chipset gets no data.
- A solder bridge instead of a lost 0201 works, but then keep SPI at 20 MHz without Dual (FLCOMP in the descriptor) to avoid rare failures from ringing.
- Tools: BIOSUtilities (Insyde iFdPacker/7z SFX), UEFITool, PSPTool (AMD), me_cleaner/MEAnalyzer (Intel ME).

## EC debugging
- Many ENE/ITE ECs print a boot trace on UART (often 115200 8N1). Find TX in the boardview.
- `tools/p80sniff` — ESP32-C3 two-channel edge recorder + UART/SMBus decoders, 3.3 V logic only, common ground. Open the ESP32-C3 COM port with dtr=False, rts=False or it resets and the capture is lost.

## Other tools
- Wrench Board (github Junkz3/wrench-board) — Claude agent over schematic PDF + boardview, 16 formats; source-available, needs an API key. Online viewer: wrenchboard.cloud/boardview-viewer (upload only with the owner's consent).
- OpenBoardView, BoardRipper (format descriptions BRD/BDV/FZ/CAD).
- OpenBoardData — reference measurements, but Apple 820-xxxx only.

## Before reassembly and handover
- Remove temporary wires, inspect soldering, clean flux.
- 10 cold power-ons in a row on the original adapter + 30–60 min run; if it fails even once — do not assemble.
- If fTPM/NVRAM was reset — warn about BitLocker.
- Update `NOTES.md` and add/update the board's line in `references/cases/INDEX.md`.

## Sharing results
When the user says "send the repair results to the repo" / "share this case" / "send feedback" / "this rule was wrong" (any language) — follow `references/sharing.md`: build the case from NOTES.md, clean personal data, run `tools/share/scrub_check.py`, **show the full text and wait for an explicit yes**, then open a PR (case) or issue (feedback) with `gh`. The user writes nothing by hand. At the end of a successful repair, offer this once.

## Notes per board
`boards/<board>/NOTES.md`: board number and revision, models, symptom, measurements (point, side, value, units, date), what was replaced, result, open questions, from forums. This is the source for the INDEX line.
