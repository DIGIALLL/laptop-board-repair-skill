"""Board card from a GenCAD boardview: tables of test points by group.
python -I board_card.py <file.cad> [out.md]
Groups: input/charger, always-on rails, S0 rails, power sequence,
SPI BIOS flash, debug (UART/P80). For each net up to 3 convenient points
(PJ jumpers, test points, resistors/caps), board side, expected voltage.
The "Measured" column is for the technician to fill in (with units).
"""
import re, sys, os
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gencad import load

GROUPS = [
    ("Input and charger", r"(19V|ADPIN|\bVIN\b|_VIN$|19VB$|B\+$|ACDRV|^ACIN$|ADP_ID|ADP_SIGNAL|^B/I#|BATT$|ACDET)"),
    ("Always-on rails (ALW)", r"^\+(\d+(\.\d+)?)V(ALW|L|LP)$|RTCVCC$|^\+3VALW_EC$"),
    ("S0 rails", r"^\+(\d+(\.\d+)?)V(S|_VDDQ|S_VTT)$|VDDCORE$|VDDSOC$|VCC_?CORE$|VCCIN$|^\+2\.5V$|^\+0\.6VS_VTT$"),
    ("Power sequence", r"^(ON/OFF#|EC_ON|MAINPWON|5V_3V_EN|SPOK|EC_RSMRST#|RSMRST#|PBTN_OUT#|SLP_S[345]#|PM_SLP_S3#|SYSON|SUSP#|VR_ON|VGATE|APU_PWRGD|APU_FCH_POK|APU_FCH_PWRGD|PLTRST#|LPC_RESET#|SYS_RST#|THERMTRIP#|H_PROCHOT#|PWROK_DDR|PGOOD.*|PG_.*|.*PWREN.*|.*PWR_EN#?)$"),
    ("SPI BIOS flash", r"SPI_(CS|CLK|D[0-3]|SO|SI|VCC)"),
    ("Debug (UART / P80)", r"(TXD|RXD|P80|UART\d?_(TX|RX))"),
]

def volts(net):
    m = re.match(r"^\+(\d+(?:\.\d+)?)V", net)
    if m:
        v = float(m.group(1)); v = 3.3 if v == 3 else v
        return f"{v:g} V"
    if re.search(r"19V|ADPIN|VIN", net): return "≈19 V"
    if net.endswith("#"): return "logic 1 (3.3/1.8 V)"
    return ""

def main():
    path = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else None
    nets, comps = load(path)
    pins = defaultdict(int)
    for nodes in nets.values():
        for ref, _ in nodes: pins[ref] += 1
    def score(ref):
        p = re.match(r"[A-Z]+", ref).group(0) if re.match(r"[A-Z]+", ref) else ""
        if pins[ref] > 8: return 99
        order = {"PJ": 0, "T": 1, "PT": 1, "TP": 1, "R": 2, "PR": 2, "RC": 2, "C": 3, "PC": 3, "CC": 3, "L": 4, "PL": 4, "D": 5, "DS": 5}
        return order.get(p, 6) + (0 if pins[ref] <= 2 else 3)
    lines = [f"# Board card: {os.path.basename(path)}", "",
             "Point = part.pin (side). Expected = guessed from the net name, verify with the schematic. Measured = with units (V / Ohm).", ""]
    used = set()
    for title, rx in GROUPS:
        rows = []
        for n in sorted(nets):
            if n in used or not re.search(rx, n, re.I): continue
            pts = sorted({(ref, pin) for ref, pin in nets[n]}, key=lambda r: (score(r[0]), r[0]))
            pts = [r for r in pts if score(r[0]) < 99][:3]
            big = [ref for ref, _ in nets[n] if pins[ref] > 8][:2]
            if not pts and not big: continue
            used.add(n)
            def side(ref): return "B" if "BOT" in comps.get(ref, {}).get("layer", "").upper() else "T"
            ptxt = ", ".join(f"{r}.{p} ({side(r)})" for r, p in pts) or "—"
            ics = ", ".join(f"{r}.{p}" for r, p in nets[n] if pins[r] > 8)[:60]
            rows.append(f"| {n} | {ptxt} | {ics} | {volts(n)} | |")
        if rows:
            lines += [f"## {title}", "", "| Net | Points | IC pins | Expected | Measured |", "|---|---|---|---|---|"] + rows + [""]
    # chips worth knowing
    def chip_on(rx):
        res = set()
        for n, nodes in nets.items():
            if re.search(rx, n, re.I):
                for ref, _ in nodes:
                    if pins[ref] == 8: res.add(ref)
        return sorted(res)
    lines += ["## Chips", "",
              f"- SPI flash (8-pin part on SPI nets): {', '.join(chip_on(r'SPI_')) or '—'} — supply: see *SPI_VCC* net above; copy the marking from the package.",
              f"- EC: part on nets EC_ON / ON/OFF#: {', '.join(sorted({ref for n in nets if re.fullmatch(r'(EC_ON|ON/OFF#)', n) for ref, _ in nets[n] if pins[ref] > 8})) or '—'}",
              ""]
    # crystals: every Y* must be physically present (a blown-off RTC crystal = PCH never starts)
    ys = sorted(r for r in pins if re.fullmatch(r"Y\d+", r))
    if ys:
        lines += ["## Crystals — check that EVERY one is physically on the board", "",
                  "| Part | Side | Nets | Present? | Oscillating |", "|---|---|---|---|---|"]
        for y in ys:
            yn = sorted({n for n, nodes in nets.items() for ref, _ in nodes if ref == y and not re.fullmatch(r"GND|VSS", n, re.I)})
            sd = "B" if "BOT" in comps.get(y, {}).get("layer", "").upper() else "T"
            lines.append(f"| {y} | {sd} | {', '.join(yn)} | | |")
        lines += ["", "RTC 32.768 kHz (nets RTCX*/X32K*) always oscillates in standby; main crystal (XTAL24/48) only after RSMRST#.", ""]
    txt = "\n".join(lines)
    if out: open(out, "w", encoding="utf-8").write(txt); print("written", out, len(txt), "chars")
    else: sys.stdout.reconfigure(encoding="utf-8"); print(txt)

if __name__ == "__main__":
    main()
