"""Ring recorder control. python -I ring.py COMx start|startR | python -I ring.py COMx dump out.txt"""
import sys, time, serial
s = serial.Serial(); s.port = sys.argv[1]; s.baudrate = 115200; s.timeout = 2
s.dtr = False; s.rts = False  # opening with default DTR/RTS can reset the ESP32-C3 and wipe the ring
s.open(); time.sleep(0.3)
if sys.argv[2] in ("start", "startR"):
    s.reset_input_buffer(); s.write(b"r" if sys.argv[2] == "start" else b"R"); time.sleep(0.5); print(s.read_all().decode(errors="replace").strip())
else:
    s.reset_input_buffer(); s.write(b"x"); lines = []; t0 = time.time()
    while time.time() - t0 < 120:
        l = s.readline().decode(errors="replace").strip()
        if not l: continue
        if l.startswith("#"): print(l); continue
        lines.append(l)
        if l.startswith("END"): break
    open(sys.argv[3], "w").write("\n".join(lines) + "\n"); print(lines[-1] if lines else "no data", "->", sys.argv[3])
