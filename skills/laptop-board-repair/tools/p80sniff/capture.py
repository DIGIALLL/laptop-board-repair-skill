"""Arm p80sniff on ESP32-C3 and save the edge dump.
Usage: python -I capture.py COMx out.txt [a|l] [n|d|m]  (pull: none / down / A-down B-none)
  a = short capture (stop after 300 ms silence, max 3 s), l = long (2 s / 15 s).
Prints a quick summary: edges per channel, min/median pulse widths.
"""
import sys, time, statistics, serial
port, out = sys.argv[1], sys.argv[2]
mode = sys.argv[3] if len(sys.argv) > 3 else "a"
s = serial.Serial(port, 115200, timeout=1)
time.sleep(0.5); s.reset_input_buffer()
s.write(b"i"); time.sleep(0.3); print(s.read_all().decode(errors="replace").strip())
pull = sys.argv[4] if len(sys.argv) > 4 else ""
if pull: s.write(pull.encode()); time.sleep(0.2); print(s.read_all().decode(errors="replace").strip())
s.write(mode.encode())
print("# armed: press the power button now" + ("" if mode == "g" else " (waiting up to 120 s)"), flush=True)
lines = []
t0 = time.time()
while mode == "g" or time.time() - t0 < 200:
    l = s.readline().decode(errors="replace").strip()
    if not l:
        continue
    if l.startswith("#"):
        print(l); continue
    lines.append(l)
    if l.startswith("END"):
        break
open(out, "w").write("\n".join(lines) + "\n")
hdr = lines[0].split(); mhz = int(hdr[1]); a, b = int(hdr[2]), int(hdr[3])
ev = []
for x in lines[1:-1]:
    f = x.split()
    if len(f) == 3 and f[0].isdigit() and int(f[0]) == len(ev): ev.append((int(f[1]), f[2]))
    else: print("# bad/lost line:", x[:40])
print(f"saved {len(ev)} edges to {out}; capture length {ev[-1][0]/mhz/1000 if ev else 0:.1f} ms")
for ch, idx in (("A(GPIO3)", 0), ("B(GPIO4)", 1)):
    prev = (a, b)[idx]; tlast = 0; w = []
    for t, st in ev:
        v = int(st[idx])
        if v != prev:
            if tlast: w.append((t - tlast) / mhz)
            tlast, prev = t, v
    if w:
        print(f"{ch}: {len(w)+1} edges, min {min(w):.2f} us, median {statistics.median(w):.2f} us, max {max(w):.0f} us")
    else:
        print(f"{ch}: no edges")
