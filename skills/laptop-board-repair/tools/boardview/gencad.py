"""Minimal GenCAD (.cad) boardview parser.
python -I gencad.py FILE net NETNAME_REGEX      -> net nodes (part, pin, value, side)
python -I gencad.py FILE part REF               -> nets on every pin of a part
python -I gencad.py FILE find REGEX             -> net names matching a pattern
python -I gencad.py FILE parts REGEX            -> parts matching a pattern (crystals: "^Y[0-9]")
"""
import re, sys
from collections import defaultdict

def load(path):
    sec = None; nets = defaultdict(list); comps = {}; cur = None; curnet = None
    for line in open(path, encoding='latin-1'):
        s = line.strip()
        if s.startswith('$'):
            sec = s; continue
        if sec == '$SIGNALS':
            if s.startswith('SIGNAL '): curnet = s[7:].strip()
            elif s.startswith('NODE ') and curnet:
                _, ref, pin = s.split()[:3]; nets[curnet].append((ref, pin))
        elif sec == '$COMPONENTS':
            if s.startswith('COMPONENT '):
                cur = s.split()[1]; comps[cur] = {'dev': '', 'layer': '', 'xy': ''}
            elif cur and s.startswith('DEVICE '): comps[cur]['dev'] = s.split(None, 1)[1].strip('"')
            elif cur and s.startswith('LAYER '): comps[cur]['layer'] = s.split()[1]
            elif cur and s.startswith('PLACE '): comps[cur]['xy'] = ' '.join(s.split()[1:3])
    return nets, comps

def side(l): return 'BOTTOM' if 'BOT' in l.upper() else 'TOP'

if __name__ == '__main__':
    path, mode, arg = sys.argv[1:4]
    nets, comps = load(path)
    if mode == 'find':
        for n in sorted(nets):
            if re.search(arg, n, re.I): print(n, len(nets[n]))
    elif mode == 'parts':
        for r in sorted(comps):
            if re.search(arg, r, re.I): c = comps[r]; print(f'{r:8} {c.get("dev",""):40} {side(c.get("layer",""))} {c.get("xy","")}')
    elif mode == 'net':
        for n in sorted(nets):
            if re.fullmatch(arg, n, re.I):
                print('==', n)
                for ref, pin in nets[n]:
                    c = comps.get(ref, {}); print(f'  {ref}.{pin:5} {c.get("dev",""):40} {side(c.get("layer",""))} {c.get("xy","")}')
    elif mode == 'part':
        c = comps.get(arg, {}); print(arg, c)
        rows = [(pin, n) for n, nodes in nets.items() for ref, pin in nodes if ref == arg]
        for pin, n in sorted(rows, key=lambda r: (len(r[0]), r[0])): print(f'  {pin:5} {n}')
