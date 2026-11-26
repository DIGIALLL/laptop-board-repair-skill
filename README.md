# Laptop Board Repair — a Claude skill

**English** · [Русский](README.ru.md)

A [Claude Code](https://claude.com/claude-code) skill that turns Claude into a careful partner for **board-level laptop motherboard repair**: no power, no POST, boot loops, shorted rails, dead BIOS/EC. It does not replace your hands, meter or scope — it keeps the diagnosis in order, reads the boardview for you and stops you from repeating the mistakes we already made.

> ⚠️ **Early version (v0.1). We need your feedback** — see [Why we need you](#why-we-need-you).

## Why we made it

We repair and resell used laptops in a small workshop and work with Claude every day: it reads the boardview, finds nets and test points, keeps notes, decodes BIOS dumps and EC logs. Generic AI advice on board repair turned out to be almost useless: "check the MOSFETs, check the capacitors". What actually saved time were **rules learned the hard way**, for example:

- **Test power-on with the original adapter.** On a bench supply an HP board cuts B+ in a fraction of a second and a Lenovo Y50 never opens its input FETs. We once spent half a day hunting a fault that didn't exist.
- **Check every crystal against the boardview before measuring.** An MSI GL63 looked exactly like a dead PCH. The real cause was a 32.768 kHz RTC crystal blown off during someone's previous repair.
- **Don't say "no signal" if you might have measured outside the power-on window.** The AMD S0 window can be 0.6 s long, and a multimeter will never see it.
- **Never name a part "from memory".** Designators differ between boards and revisions, so every PQ/PU/PL must come from a boardview lookup.

This skill collects such rules, a step-by-step **power-on ladder**, small **boardview tools**, and a growing **case index** (board → models → what it really was). The case index is what we hope will grow with the community.

## What's inside

```
skills/laptop-board-repair/
├── SKILL.md                    rules and order of work (~1000 words, loaded once per repair)
├── references/
│   ├── brands.md               HP / Lenovo / Dell / Acer / MSI / ASUS / AMD quirks
│   ├── bench.md                bench setup: PSU current log, scope screenshots, PC-connected instruments
│   ├── sharing.md              how Claude sends your case/feedback to this repo (PR/issue via gh)
│   └── cases/
│       ├── INDEX.md            one line per board: board → models → cause → link
│       ├── TEMPLATE.md         how to write a case
│       └── compal_la-b111p.md  Lenovo Y50-70: our 3 boards + 21 forum threads, reference voltages
└── tools/
    ├── boardview/              GenCAD (.cad) and Honhan (.bdv) parsers, board card generator
    ├── schnet/                 net → parts from a schematic PDF when there is no boardview
    ├── psu/                    bench supply current logger (CSV)
    ├── share/                  scrub_check.py — finds serials, MACs, keys, paths before publishing
    └── p80sniff/               ESP32-C3 edge recorder + UART/SMBus decoders for EC debugging
```

The skill stays small on purpose. Claude reads `SKILL.md` once and looks up **only the one line** for your board in `INDEX.md`, so a growing case base does not eat your context.

## Bench tips: get measurements to Claude as files

Claude can only reason about what reaches it. "About 1 volt" or a blurry phone photo of a scope loses most of the information. What helped us most, cheapest first (details in [`references/bench.md`](skills/laptop-board-repair/references/bench.md)):

1. **Bench supply with a current log.** Log at 5–10 samples/s to CSV and press the power button. The current curve shows at which stage the board fails, and a 200 ms event that no display shows becomes visible. Riden, Korad and XY-series supplies all work. The power-on verdict still comes from the original adapter.
2. **Scope screenshots instead of phone photos.** Save to USB and keep the scales, trigger and built-in measurements (frequency, Vmax/Vmin) on screen. Name files by channel (`CH1-SLP_S3_CH2-VCORE_2ms.png`) and use single-shot for power-on events.
3. **Ideally, a scope connected to the PC** (SCPI over USB/LAN: Rigol, Siglent, Owon…). Then Claude sets the trigger, arms single shot and reads the waveform itself. MCP servers for SCPI instruments exist.
4. **A cheap logic analyzer** (24 MHz 8-ch + sigrok). It captures the whole power-on sequence on 8 lines at once and decodes SPI (is the BIOS being read?), the EC UART log and SMBus.
5. **Microscope photos and a thermal camera**: for rework traces, missing parts and short hunting.

## Install

**Claude Code** (personal, all projects):
```bash
git clone https://github.com/DIGIALLL/laptop-board-repair-skill
cp -r laptop-board-repair-skill/skills/laptop-board-repair ~/.claude/skills/
```
Or per project: copy it to `<project>/.claude/skills/`. Then start a repair with something like *"Y50-70, LA-B111P, no power, I have the boardview"*. Claude will load the skill.

Tools need Python 3.10+; `schnet` also needs `pip install pymupdf pillow`. Run them with `python -I` (isolated mode).

**claude.ai:** zip the `laptop-board-repair` folder and upload it under Settings → Capabilities → Skills. The tools only run where Claude has a shell (Claude Code).

## Why we need you

The skill is built from **~13 boards**, mostly Lenovo, plus a few HP, MSI, Acer and ASUS. That is enough to show the approach works and not enough to be good. We especially lack Dell, ASUS, Apple, USB-C PD charging, liquid damage and recent Intel/AMD platforms.

### Sharing takes one sentence

You don't need to write anything by hand. When the board is fixed (or you gave up on it), tell Claude:

> **"Send the repair results to the repo"**, or just "share this case". Russian or Polish works too.

Claude builds the case from the notes it kept during the repair and removes serials, MACs, Windows keys, paths, IPs and customer data. A check script runs over the text, then Claude shows you **the full text**. Only after your "yes" does it open a pull request from your GitHub account. The same works for feedback: *"send feedback about the skill: …"* or *"this rule was wrong, report it"*. You only need the [GitHub CLI](https://cli.github.com/), logged in once with `gh auth login`.

Prefer to do it yourself? Any of these work too:

- 🐞 **A rule was wrong or misled you** → [open an issue](../../issues/new?template=wrong-rule.md). This is the most valuable report.
- 🔧 **You fixed a board** (with or without the skill) → [share a case](../../issues/new?template=new-case.md) or send a PR with a line in `INDEX.md`. Ten boards from ten people already make real statistics: "on this board, with this symptom, it was that FET in 7 of 10 cases".
- 💬 **You tried it and have an opinion** → [general feedback](../../issues/new?template=feedback.md). Was it useful, too verbose, too cautious, what was missing?
- 🌍 **Forum knowledge:** summarise *confirmed* fixes for a board (see `compal_la-b111p.md`).

The only hard requirement for cases: **numbers with units** (point, side, value, power state) and a **confirmed result**. A guess without measurements is what forums already have plenty of.

Just want to ask, discuss a board or share an idea? Use [Discussions](../../discussions).

See [CONTRIBUTING.md](CONTRIBUTING.md).

## What we do NOT accept

- Boardview files, schematics, BIOS/EC dumps: they are copyrighted, and dumps contain Windows keys and serial numbers. Link to where you found them instead.
- Serial numbers, customer data, photos with labels you haven't blurred.

## Safety and disclaimer

Board repair involves 19–20 V at several amps, lithium batteries, hot air and lead. The skill gives procedures, not guarantees. You are responsible for your board, your equipment and yourself. Provided "as is" under the [MIT license](LICENSE).

## Our other repair projects

- [**xy-sk120-esp-control**](https://github.com/DIGIALLL/xy-sk120-esp-control) turns a cheap XY-SK120 module into a PC-controlled bench supply (ESP32-C3 + ESPHome). It has 19/20 V presets, auto-off on short, a live current chart, a CSV log per session and a battery charger. This is the supply we use for the current logs described above. `tools/psu/xy_esphome_log.py` reads its web server directly.
- [**be2works-rp2040**](https://github.com/DIGIALLL/be2works-rp2040) is a ~$3 RP2040-Zero acting as a CP2112-compatible USB-SMBus bridge for laptop battery tools (Be2Works). It reads the gauge: capacity, cycles, cell voltages, status. Useful because a battery gauge can lie about wear, and you want the raw data before you trust the "battery health" number.
- [**ptm7950-fact-check**](https://github.com/DIGIALLL/ptm7950-fact-check) shows where the datasheets, distributor documents and independent tests of the Honeywell PTM7950 phase-change pad disagree. Every number is linked to its source. Read it before you choose a thermal interface for reassembly.

## Related projects

- [Wrench Board](https://github.com/Junkz3/wrench-board): a full diagnostic workbench with a Claude agent over schematic + boardview (source-available).
- [OpenBoardView](https://github.com/OpenBoardView/OpenBoardView), [BoardRipper](https://github.com/AlexeyInwerp/BoardRipper): boardview viewers.
- [PSPTool](https://github.com/PSPReverse/PSPTool), [BIOSUtilities](https://github.com/platomav/BIOSUtilities), [UEFITool](https://github.com/LongSoft/UEFITool): firmware analysis.
