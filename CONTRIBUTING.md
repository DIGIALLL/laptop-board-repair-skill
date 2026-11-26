# Contributing

Thank you! This skill only gets better with real repairs. Russian, English and Polish are all fine in issues.

**Easiest way:** with the skill installed in Claude Code, say *"send the repair results to the repo"* (or *"send feedback about the skill"*). Claude prepares the case from its repair notes, cleans personal data, shows you the full text and opens the PR/issue after your "yes" (`references/sharing.md`). Everything below is for doing it by hand.

## 1. Report a wrong or misleading rule (most valuable)
Open a **Wrong rule** issue: which rule (quote it), what happened on your board, what the right rule would be. One concrete board story is enough.

## 2. Add a case
**Short way:** open a **New case** issue and fill in the form; we'll turn it into an INDEX line.

**PR way:**
1. Add or update one line in `skills/laptop-board-repair/references/cases/INDEX.md`:
   `| <Maker> <board number> | <models> | ✔/○ <cause in 1–2 sentences> | <link or —> |`
2. Optional: a detailed file `references/cases/<maker>_<board>.md` from `TEMPLATE.md`.

**Required for a ✔ case:**
- board number and revision as printed on the PCB;
- measurements with **units** and **power state** (off / standby / after button), point + board side;
- what was replaced/reflashed and the **result** (how verified: cold boots, hours of load).
- designators checked against a boardview or schematic.

No final result? Still welcome, but mark it ○.

**"Wrong turns" are gold.** If something looked like the cause but wasn't, write it down. That is how most rules in `SKILL.md` were born.

## 3. Forum summaries
Collect fixes for one board from forums into `<maker>_<board>.md`:
- only threads where the **author confirms** the board worked after the fix ("[SOLVED]" in the title is not enough);
- summarise in your own words + link; do not copy posts;
- check designators against the boardview.

## 4. Changes to SKILL.md
Keep it short. `SKILL.md` is loaded into every repair session, so every line costs tokens for everyone.
- A new rule needs a real case behind it (link the issue/case).
- Board-specific facts go to `cases/`, brand-specific to `brands.md`, not into `SKILL.md`.

## 5. Tools
Python 3.10+, standard library where possible, run with `python -I`. A new boardview format parser is very welcome (`.brd`, `.fz`, `.tvw`, `.bvr`…).

## Never commit
- boardview files, schematics, BIOS/EC dumps (copyright; dumps hold Windows keys and serials);
- serial numbers, MAC addresses, customer data, unblurred label photos.
