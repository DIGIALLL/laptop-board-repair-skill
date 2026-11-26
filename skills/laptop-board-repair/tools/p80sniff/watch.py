"""15 s level watch: python -I watch.py COMx [n|d]  (n = no pull, d = pull-down)"""
import sys, time, serial
s = serial.Serial(sys.argv[1], 115200, timeout=1); time.sleep(0.5); s.reset_input_buffer()
s.write((sys.argv[2] if len(sys.argv) > 2 else "n").encode()); time.sleep(0.2)
s.write(b"w"); print("# watching 15 s: press the power button now", flush=True)
t0 = time.time()
while time.time() - t0 < 18:
    l = s.readline().decode(errors="replace").strip()
    if l: print(l, flush=True)
    if "watch done" in l: break
