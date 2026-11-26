# <Maker> <board number> (<codename>) — <models>

<!-- Copy to <maker>_<board>.md, e.g. compal_la-b111p.md, lcfc_nm-a321.md, quanta_z8.md.
     Add one line to INDEX.md. Delete these comments. -->

- **Board:** number + revision as printed on the PCB (e.g. LA-B111P rev 1.0)
- **Models:** laptop models that use it
- **Platform:** CPU/PCH or APU, dGPU if any
- **Docs used:** boardview format (.cad/.bdv/.brd/.tvw), schematic yes/no — do NOT attach the files

## Case 1 — <short symptom>
- **Symptom:** what the owner saw (LEDs, fan, current on button, picture, beeps)
- **History:** liquid, drop, previous repair, BIOS update… (unknown is fine)
- **Measurements:** point (designator/net), side, value **with units**, power state (off / standby / after button)
  - e.g. `PL301 (B+) to GND, no power: 1.4 Ω`
  - e.g. `PL402 (+3VALW) standby: 3.3 V`
- **Cause:** what was actually faulty
- **Fix:** what was replaced/reflashed/bridged (part numbers, substitutes)
- **Result:** ✔ works (how verified: N cold boots, hours of load) / ○ no final result
- **Wrong turns:** what looked like the cause but was not — this is often the most useful part

## From forums (optional)
| Symptom | Found | What was done | Source |
|---|---|---|---|
| | | | link — only threads with a confirmed result |

## Reference numbers (optional)
Normal rail voltages / resistances to ground on a working board.
