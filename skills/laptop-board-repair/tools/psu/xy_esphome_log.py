"""Log output V/I/P of an XY-series bench supply (e.g. XY-SK120) running ESPHome
with the web_server component, from its SSE /events stream.
Usage: python -I xy_esphome_log.py <host> [seconds] [out.csv|-]
Prints a line on every change; writes CSV if a path is given.
Sensor ids (KEYS) must match your ESPHome config.
"""
import sys, json, time, urllib.request

if len(sys.argv) < 2:
    sys.exit(__doc__)
host = sys.argv[1]
secs = float(sys.argv[2]) if len(sys.argv) > 2 else 30
out = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "-" else None

KEYS = {"sensor-output_voltage": "V", "sensor-output_current": "A",
        "sensor-output_power": "W", "switch-output": "out",
        "binary_sensor-cc_mode": "CC", "sensor-protection_code": "prot"}
state = {v: None for v in KEYS.values()}
f = open(out, "w", encoding="utf-8") if out else None
if f:
    f.write("t_s,V,A,W,out,CC,prot\n")
t0 = time.time()
peak_a = 0.0
def stream():
    while True:
        try:
            r = urllib.request.urlopen(f"http://{host}/events", timeout=30)
            for raw in r:
                yield raw
        except Exception as e:
            print(f"# reconnect after {type(e).__name__}", flush=True)
            time.sleep(1)
        if time.time() - t0 > secs:
            return

for raw in stream():
    if time.time() - t0 > secs:
        break
    line = raw.decode("utf-8", "replace").strip()
    if not line.startswith("data:"):
        continue
    try:
        j = json.loads(line[5:])
    except ValueError:
        continue
    k = KEYS.get(j.get("id"))
    if not k:
        continue
    v = j.get("value")
    if v == state[k]:
        continue
    state[k] = v
    if k == "A" and isinstance(v, (int, float)):
        peak_a = max(peak_a, v)
    t = time.time() - t0
    row = f"{t:7.2f},{state['V']},{state['A']},{state['W']},{state['out']},{state['CC']},{state['prot']}"
    print(row, flush=True)
    if f:
        f.write(row + "\n"); f.flush()
print(f"peak current: {peak_a:.3f} A")
