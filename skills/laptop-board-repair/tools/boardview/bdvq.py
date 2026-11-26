"""Query a decoded Honhan .bdv (output of bdv2txt.py).
python -I bdvq.py board.txt nets [REGEX] | net <NAME> | part <REF>"""
import sys, re
from collections import defaultdict
lines = open(sys.argv[1], encoding='latin-1').read().split('\n')
i = next(k for k,l in enumerate(lines) if l.startswith('<<pins.asc>>'))
parts = {}; nets = defaultdict(list); cur = None
for l in lines[i:]:
    m = re.match(r'Part\s+(\S+)\s+\((\w)\)', l)
    if m: cur = m.group(1); parts[cur] = {'side': 'TOP' if m.group(2)=='T' else 'BOTTOM', 'pins': []}; continue
    m = re.match(r'\s+(\d+)\s+(\S+)\s+(-?[\d.]+)\s+(-?[\d.]+)\s+\d+\s+(\S+)', l)
    if m and cur:
        parts[cur]['pins'].append((m.group(2), m.group(5))); nets[m.group(5)].append((cur, m.group(2)))
cmd = sys.argv[2]
if cmd == 'nets':
    pat = re.compile(sys.argv[3] if len(sys.argv)>3 else '.')
    for n,v in sorted(nets.items()):
        if pat.search(n): print(f'{len(v):5} {n}')
elif cmd == 'net':
    for ref,pin in nets[sys.argv[3]]:
        p = parts[ref]; other = [n for _,n in p['pins'] if n != sys.argv[3]]
        print(f"{ref:8} pin {pin:5} {p['side']:6} npins={len(p['pins'])} other={','.join(sorted(set(other)))[:60]}")
elif cmd == 'part':
    p = parts[sys.argv[3]]; print(p['side'])
    for pin,n in p['pins']: print(pin, n)
