"""Continuous EC UART log via p80sniff bridge.
python -I uartlog.py COMx out.log [u|p]
  u = plain bridge; p = bridge + automatic 4 s edge capture of both pins after EC prints "Nb"
Captures are saved next to the log as <log>_capN.txt (same format as capture.py)."""
import sys, time, serial, datetime, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
port, out = sys.argv[1], sys.argv[2]
mode = sys.argv[3] if len(sys.argv) > 3 else "u"
s = serial.Serial(port, 115200, timeout=0.2); time.sleep(0.5); s.reset_input_buffer()
s.write(mode.encode())
f = open(out, "a", encoding="utf-8")
base = os.path.splitext(out)[0]
buf = b""; last = time.time(); cap = None; ncap = 0
def emit(b):
    global cap, ncap
    txt = b.decode("latin-1").rstrip("\r")
    if cap is not None:
        cap.append(txt)
        if txt.startswith("END"):
            ncap += 1
            while os.path.exists(f"{base}_cap{ncap}.txt"): ncap += 1
            fn = f"{base}_cap{ncap}.txt"
            open(fn, "w").write("\n".join(cap) + "\n")
            cap = None; emit(f"# saved capture {fn} ({txt})".encode())
        return
    if txt.startswith("S ") and len(txt.split()) == 4:
        cap = [txt]; return
    ts = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
    line = f"{ts} {txt!r}"
    print(line, flush=True); f.write(line + "\n"); f.flush()
while True:
    d = s.read(4096)
    if d:
        buf += d; last = time.time()
        while b"\n" in buf:
            i = buf.index(b"\n"); emit(buf[:i]); buf = buf[i+1:]
    elif buf and cap is None and time.time() - last > 0.02:
        emit(buf); buf = b""
