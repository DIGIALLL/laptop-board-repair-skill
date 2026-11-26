# Sharing results — done by Claude, not by hand

Triggers: "send the repair results to the repo", "share this case", "отправь итоги ремонта в репозиторий", "wyślij wyniki naprawy", "send feedback about the skill", "this rule was wrong — report it".

The technician should not have to write anything by hand. Claude builds the contribution from the board's `NOTES.md`/`CARD.md`, cleans it, shows it, and after an explicit "yes" opens a pull request (case) or an issue (feedback / wrong rule) on the upstream repository named in `UPSTREAM` (this skill's folder).

## 0. Preconditions
- `gh` (GitHub CLI) installed and logged in: `gh auth status`. If not logged in, ask the user to run `! gh auth login` themselves (never handle their credentials).
- No `gh` or no GitHub account → do steps 1–3, save the result to `boards/<board>/share/` and give the user the link `https://github.com/<UPSTREAM>/issues/new?template=new-case.md` to paste it. Do not put the case text into the URL.
- `UPSTREAM` still says `OWNER/...` → the skill was not configured; tell the user and stop.

## 1. Build the case (from what is already recorded)
- Source: `boards/<board>/NOTES.md`, `CARD.md`, this conversation. **Do not invent anything** that is not recorded; missing fields stay empty or are asked for once.
- Write `references/cases/<maker>_<board>.md` from `TEMPLATE.md` (new board) or add a "Case N" section to the existing file. **English**, short. Required: board number + revision, models, symptom, measurements with units and power state, cause, fix, result (✔ verified how / ○ no result), wrong turns.
- One line in `INDEX.md`: new row, or update the existing row of that board (append, do not overwrite other people's findings).
- Designators only those found in the boardview/schematic during the repair.
- A new general rule for `SKILL.md` only if the case proves it — propose it in the PR description, do not edit `SKILL.md` silently.

## 2. Clean it
Remove before anything leaves the machine:
- serial numbers, MTM+serial combos, MAC addresses, Windows keys, UUIDs, MO/order numbers;
- customer names, phone numbers, e-mails, addresses; prices paid by/to a customer;
- local paths, IP addresses, host names, usernames;
- files: no boardviews, schematics, BIOS/EC dumps, archives; photos only if the user asks and labels are blurred.

Then run `python -I tools/share/scrub_check.py <changed files>`. Every hit must be fixed (or be obviously harmless, e.g. a part number that looks like a serial — say so to the user).

## 3. Show and ask
Show the user **the full text** of the INDEX line and the case file (or the issue body) and say where it will go: "public pull request to <UPSTREAM> from your GitHub account <login>". Publish only after an explicit yes in chat. A yes for one case is not a yes for the next.

## 4. Send
Duplicate check first: `gh pr list --repo $UP --state all --search "<board number>"` and `gh issue list --repo $UP --state all --search "<board number>"`. If an open PR/issue for the same board exists, offer to comment there instead.

**Case → pull request** (work in a scratch/temp directory, never inside the user's project):
```bash
UP=$(tr -d '\r\n ' < <skill-dir>/UPSTREAM)
cd <scratch> && gh repo fork "$UP" --clone --default-branch-only   # adds remote "upstream"
cd laptop-board-repair-skill && git fetch upstream
git switch -c case/<maker>-<board>-<yyyymmdd> upstream/main
# write the files from step 1, then:
python -I skills/laptop-board-repair/tools/share/scrub_check.py <changed files>
git add <changed files> && git commit -m "case: <maker> <board> — <symptom> (<✔|○>)"
git push -u origin HEAD
gh pr create --repo "$UP" --base main --title "[case] <maker> <board> — <symptom>" --body-file <body.md>
```
If the user owns or can push to `$UP` (`gh repo view "$UP" --json viewerPermission -q .viewerPermission` is WRITE/MAINTAIN/ADMIN), skip the fork: `gh repo clone "$UP"`, branch from `origin/main`, push the branch and open the PR the same way.

PR body: summary (3–5 lines), checklist from `.github/pull_request_template.md` filled in, proposed rule changes if any, "Prepared with Claude Code from the technician's repair notes".

**Feedback / wrong rule → issue** (no fork needed):
```bash
gh issue create --repo "$UP" --title "[feedback] …" --body-file <body.md>     # or "[rule] …"
```
Body follows `.github/ISSUE_TEMPLATE/feedback.md` or `wrong-rule.md`. For a wrong rule quote the rule and give the board story with numbers.

## 5. Report back
Give the user the PR/issue URL, record it in the board's `NOTES.md` ("Shared: <url>, <date>"), and delete the scratch clone.
