"""Decode SMBus/I2C from a p80sniff capture. A (GPIO3) = SCL, B (GPIO4) = SDA.
python -I smbus_decode.py ring.txt
Annotates BQ24735 (7-bit addr 0x09) registers."""
import sys; sys.stdout.reconfigure(encoding='utf-8')
L = open(sys.argv[1]).read().split('\n')
h = L[0].split(); mhz = int(h[1]); scl, sda = int(h[2]), int(h[3])
ev = []
for l in L[1:]:
    f = l.split()
    if len(f) == 3 and f[0].isdigit(): ev.append((int(f[1]) / mhz, int(f[2][0]), int(f[2][1])))
REG = {0x12: "ChargeOption", 0x14: "ChargeCurrent", 0x15: "ChargeVoltage", 0x3F: "InputCurrent",
       0xFE: "ManufacturerID", 0xFF: "DeviceID"}
def regval(r, v):
    if r == 0x3F: return f"= {((v >> 7) & 0x3F) * 128} mA (10 mOhm shunt)"
    if r == 0x14: return f"= {((v >> 6) & 0x7F) * 64} mA"
    if r == 0x15: return f"= {((v >> 4) & 0x7FF) * 16} mV"
    if r == 0x12:
        bits = []
        if v & 1: bits.append("CHRG_INHIBIT")
        if v & (1 << 6): bits.append("LEARN")
        if v & (1 << 7): bits.append("ACOC_EN")
        if v & (1 << 8): bits.append("ACOC_333%")
        if v & (1 << 15): bits.append("LOWPWR")
        return " ".join(bits)
    return ""
txn = []; byte = 0; nb = 0; bytes_ = []; t0 = None
def flush(t):
    global bytes_
    if not bytes_: return
    s = " ".join(f"{b:02X}{'' if a else '*'}" for b, a in bytes_)
    note = ""
    if len(bytes_) >= 2 and (bytes_[0][0] >> 1) == 0x09:
        rw = bytes_[0][0] & 1; reg = bytes_[1][0]
        name = REG.get(reg, f"reg{reg:02X}")
        data = [b for b, _ in bytes_[2:]]
        if rw == 0 and len(data) >= 2:
            v = data[0] | data[1] << 8; note = f"BQ24735 WRITE {name} = 0x{v:04X} {regval(reg, v)}"
        elif rw == 0 and len(data) == 0: note = f"BQ24735 select {name}"
        if len(bytes_) >= 5 and (bytes_[2][0] >> 1) == 0x09 and bytes_[2][0] & 1:
            v = bytes_[3][0] | bytes_[4][0] << 8; note = f"BQ24735 READ {name} = 0x{v:04X} {regval(reg, v)}"
    print(f"{t0/1000:10.2f} ms  {s:40s} {note}")
    bytes_ = []
prev_scl, prev_sda = scl, sda
for t, c, d in ev:
    if c == prev_scl and d != prev_sda and c == 1:
        if d == 0:   # START / repeated START
            if t0 is None: t0 = t
            if nb: pass
            byte = 0; nb = 0
            if bytes_ and txn is not None: pass
            txn = True
        else:        # STOP
            flush(t); t0 = None; nb = 0
    elif c != prev_scl and c == 1 and txn:
        if nb < 8: byte = (byte << 1) | d; nb += 1
        else:
            bytes_.append((byte, d == 0)); byte = 0; nb = 0
    prev_scl, prev_sda = c, d
print(f"# {len(ev)} edges, {ev[-1][0]/1e6 if ev else 0:.1f} s")
