# Bench setup — what makes AI-assisted repair actually work

Claude can only reason about what reaches it. A number typed from memory ("about 1 volt"), a blurry phone photo of a scope, or "the current jumped a bit" lose most of the information. The rule of this file: **get measurements to Claude as files, not as words**. Ordered from cheapest/most useful.

## 1. Bench power supply with a current log
The single most useful upgrade. The current curve after pressing the power button tells the stage of failure (see SKILL.md, "Current on power button"), and a multimeter or the PSU display cannot show a 200 ms event.
- **What:** any programmable supply you can read from a PC at ≥5–10 samples/s: Riden RD6006/RD6012 (Modbus over USB/Wi-Fi), Korad/Tenma KA3005P (serial), XY-SK120/XY6020 (Modbus; or the ESPHome firmware + PC app from [xy-sk120-esp-control](https://github.com/DIGIALLL/xy-sk120-esp-control) → logs CSV itself, or read it with `tools/psu/xy_esphome_log.py`). 4–6 A is enough for laptops (dGPU stress needs ~4 A at 19–20 V).
- **How:** start the log, then press the button; one CSV per attempt, file name = what you did (`2026-11-17_noRAM_press1.csv`). Claude reads the CSV and finds peaks, plateaus and drop times.
- **Remember:** the bench supply is for short hunting, standby and logging. The power-on verdict comes from the **original adapter** (ID pin).
- Injection for shorts: the same supply, voltage limited to the rail's nominal, current limit 1–3 A.

## 2. Oscilloscope screenshots, not phone photos
- **Save screenshots to USB** (most scopes, even handheld ones like ZOYI/FNIRSI/Hantek, save BMP/PNG). Convert BMP → PNG before sending.
- **What must be visible on the screen** so the picture can be decoded without guessing:
  - both channel scales (V/div) and the timebase (s/div), probe ×1/×10 matching the channel menu;
  - trigger source, edge and level;
  - built-in measurements: frequency, Vmax, Vmin, Vpp (turn them on);
  - cursors if you measure a delay between two signals.
- **File name = context:** `<date>_<board>_CH1-<signal>_CH2-<signal>_<timebase>.png`, e.g. `2026-10-31_storm2_CH1-VR_ON_CH2-VCCCORE_2ms.png`. Tell which probe is on which point — a floating channel shows 50 Hz garbage.
- **Power-on events: single-shot mode**, trigger on the reference rail (CH1 = first rail after the button), trigger point moved left so you see what happened before.
- Before a series: with the board unpowered both channels must be a flat 0 V (otherwise probe ground is off).
- Only a phone available? Shoot straight on, no glare, the screen fills the frame, and also type the V/div and s/div in the message.
- If the scope can export **CSV of the waveform**, send that too: exact timing can be read from it, not estimated from pixels.

## 3. Ideally: a scope (and other instruments) connected to the PC
Then Claude can set the trigger, arm single shot, read the waveform and repeat — without you copying anything.
- **SCPI over USB/LAN:** Rigol DS1054Z/DHO800, Siglent SDS1104X-E/SDS800X HD, Owon, Keysight, etc. Python: `pyvisa` + `pyvisa-py`. There are MCP servers for SCPI instruments (search "SCPI MCP"), so Claude Code can drive them directly.
- **USB scopes with sigrok support** (e.g. Hantek 6022BE/BL): `sigrok-cli` from scripts.
- Cheap handheld scopes without PC protocol (ZOYI ZT-703S and similar) — screenshots only (section 2).

## 4. Logic analyzer — cheapest big win for digital signals
- A 24 MHz 8-channel FX2 clone (sigrok `fx2lafw`) costs a few dollars. With `sigrok-cli`/PulseView it decodes **SPI** (is the PCH reading the BIOS flash?), **UART** (EC boot log), **I²C/SMBus** (charger, battery), and records the **power-on sequence** on 8 lines at once (SLP_S5#/S4#/S3#, RSMRST#, PWRBTN#, VR_ON, PG, PLTRST#) — the whole ladder in one capture.
- 3.3 V logic: use dividers or a level shifter on 5 V/19 V nets; never connect to B+.
- Alternative: `tools/p80sniff` (ESP32-C3, 2 channels, UART/SMBus decoders).

## 5. Multimeter with PC link (optional)
UNI-T UT61E+/UT171 (USB), OWON B35/B41 (Bluetooth) etc. Useful for slow logs: battery discharge, a rail drifting while heating. For single readings typing is fine — **always with units and power state**.

## 5a. Battery: read the gauge, don't trust the percentage
- A laptop battery gauge can report false wear (frozen mWh/voltage values). Read it over SMBus with a CP2112-compatible bridge: [be2works-rp2040](https://github.com/DIGIALLL/be2works-rp2040) (RP2040-Zero, ~$3, works with Be2Works). It shows capacity, cycles, cell voltages and status, all as data Claude can read.
- To confirm the real capacity, run a discharge to shutdown at a known load and log it. The bench supply app above can also charge packs with a proper CC/CV profile.

## 6. Pictures of the board
- USB microscope or a phone with a macro lens: Claude can check for bridges, missing parts, burnt spots, chip markings.
- Photos of both sides in full + close-ups of every place with rework traces (see SKILL.md, Inspection).
- Thermal camera (InfiRay P2 Pro, HIKMICRO, etc.) makes short hunting by injection much faster than the IPA/finger method; screenshot with the hot spot temperature visible.

## 7. Files Claude needs from the start
- Boardview (`.cad`, `.bdv`, `.brd`, `.tvw`, `.fz`) and/or schematic PDF of the **exact board revision**.
- BIOS dump read twice (identical sha256) — for analysis only, never publish.
- One folder per board: `boards/<board>/` with `NOTES.md`, `CARD.md`, `scope/`, `psu/`, `photo/`, `dump/`.
