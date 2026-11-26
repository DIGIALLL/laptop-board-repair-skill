"""Net -> parts from an OrCAD/LCFC schematic PDF + highlight on placement PDFs (TOP/BOT).

Wires are maroon (0.5,0,0.25) lines, pins and off-page ports are red (1,0,0) lines,
part bodies are blue (0,0,1). Net names are text lying on/next to a wire group.

  python -I schnet.py build <schematic.pdf> <netlist.json> [TOP.pdf BOT.pdf]
  python -I schnet.py net   <netlist.json> <NET>            (regex ok, case-insensitive)
  python -I schnet.py part  <netlist.json> <REFDES>
  python -I schnet.py show  <netlist.json> <NET|REFDES,...> <TOP.pdf> <BOT.pdf> <out_prefix>
"""
import json, re, sys
from collections import defaultdict
import pymupdf as fitz

WIRE = (0.5, 0.0, 0.25)
PIN = (1.0, 0.0, 0.0)
BODY = (0.0, 0.0, 1.0)
TOL = 0.6
REF_RE = re.compile(r'^(?:[A-Z]{1,3}_)?[A-Z]{1,4}\d{1,5}[A-Z]?$')
REFSET = set()


def is_ref(t):
    return t in REFSET if REFSET else bool(REF_RE.match(t))
NOT_NET = re.compile(r'(_0201|_0402|_0603|_0805|_1206|%|^\d+(\.\d+)?[UPNKMΩ]?$|^Title$|^Size|^Rev$|^Date|^Sheet|^@|^EMC@|ASM|^PAGE$|^Custom$|POWERPAK|_VMT|_VMN|_UF6|_PAK|_SOT|_SC70|_DFN|_QFN|MOLEX|^SHORT|^JUMP_|-T1|\.WR|^NC\d*$|^SYMBOL$|^ONLY$|^[A-Z]{1,2}\d{1,4}$)', re.I)
NET_RE = re.compile(r'^[+\-#_A-Z0-9][A-Za-z0-9_#+\-\.]{1,40}$')


def col(c):
    return tuple(round(v, 2) for v in c) if c else None


class DSU:
    def __init__(s, n): s.p = list(range(n))
    def f(s, a):
        while s.p[a] != a:
            s.p[a] = s.p[s.p[a]]; a = s.p[a]
        return a
    def u(s, a, b): s.p[s.f(a)] = s.f(b)


def seg_pt_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return ((ax + t * dx - px) ** 2 + (ay + t * dy - py) ** 2) ** 0.5


def rect_seg_dist(r, a, b):
    if r.contains(fitz.Point(a)) or r.contains(fitz.Point(b)):
        return 0
    corners = [(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1)]
    d = min(seg_pt_dist(c, a, b) for c in corners)
    for i in range(4):
        c1, c2 = corners[i], corners[(i + 1) % 4]
        d = min(d, seg_pt_dist(a, c1, c2), seg_pt_dist(b, c1, c2))
    return d


def lines_of(drawings, color):
    out = []
    for dr in drawings:
        if col(dr.get('color')) != color:
            continue
        for it in dr['items']:
            if it[0] == 'l':
                out.append(((it[1].x, it[1].y), (it[2].x, it[2].y)))
            elif it[0] == 'c':
                out.append(((it[1].x, it[1].y), (it[4].x, it[4].y)))
            elif it[0] == 're':
                r = it[1]
                pts = [(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1)]
                out += [(pts[i], pts[(i + 1) % 4]) for i in range(4)]
    return out


class Grid:
    def __init__(s, cell=8): s.c = cell; s.g = defaultdict(list)
    def key(s, x, y): return int(x // s.c), int(y // s.c)
    def add_seg(s, i, a, b):
        x0, x1 = sorted((a[0], b[0])); y0, y1 = sorted((a[1], b[1]))
        for gx in range(int(x0 // s.c), int(x1 // s.c) + 1):
            for gy in range(int(y0 // s.c), int(y1 // s.c) + 1):
                s.g[(gx, gy)].append(i)
    def near(s, x, y, r=1):
        kx, ky = s.key(x, y); out = set()
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                out.update(s.g.get((kx + dx, ky + dy), ()))
        return out


def page_nets(pg, pno):
    dr = pg.get_drawings()
    wires = lines_of(dr, WIRE)
    pins = lines_of(dr, PIN)
    bodies = lines_of(dr, BODY)
    segs = wires + pins
    n = len(segs)
    if not n:
        return []
    grid = Grid()
    for i, (a, b) in enumerate(segs):
        grid.add_seg(i, a, b)
    dsu = DSU(n)
    for i, (a, b) in enumerate(segs):
        for p in (a, b):
            for j in grid.near(*p):
                if j != i and seg_pt_dist(p, *segs[j]) < TOL:
                    # a pin end touching a wire interior/end, or wire T-junction
                    dsu.u(i, j)
    # body clusters
    bgrid = Grid()
    for i, (a, b) in enumerate(bodies):
        bgrid.add_seg(i, a, b)
    bd = DSU(len(bodies)) if bodies else None
    for i, (a, b) in enumerate(bodies):
        for p in (a, b):
            for j in bgrid.near(*p):
                if j != i and seg_pt_dist(p, *bodies[j]) < TOL:
                    bd.u(i, j)
    bclus = defaultdict(list)
    for i in range(len(bodies)):
        bclus[bd.f(i)].append(i)
    bbox = {}
    for k, idx in bclus.items():
        xs = [c for i in idx for pt in bodies[i] for c in (pt[0],)]
        ys = [c for i in idx for pt in bodies[i] for c in (pt[1],)]
        bbox[k] = fitz.Rect(min(xs), min(ys), max(xs), max(ys))
    words = pg.get_text('words')
    refs = [(w[4], fitz.Rect(w[:4])) for w in words if is_ref(w[4])]
    nums = [(w[4], fitz.Rect(w[:4])) for w in words if re.fullmatch(r'\d{1,3}|[A-Z]\d{1,2}', w[4])]

    def body_ref(k):
        r = bbox[k]
        best = None
        for name, wr in refs:
            c = (wr.x0 + wr.x1) / 2, (wr.y0 + wr.y1) / 2
            dx = max(r.x0 - c[0], 0, c[0] - r.x1); dy = max(r.y0 - c[1], 0, c[1] - r.y1)
            d = (dx * dx + dy * dy) ** 0.5
            if best is None or d < best[0]:
                best = (d, name)
        return best[1] if best and best[0] < 25 else None

    ref_cache = {}
    nets = defaultdict(lambda: {'names': set(), 'pins': set()})
    # pins: red segment with one end on a body
    for pi in range(len(wires), n):
        a, b = segs[pi]
        for p, q in ((a, b), (b, a)):
            hit = None
            for j in bgrid.near(*p):
                if seg_pt_dist(p, *bodies[j]) < TOL:
                    hit = bd.f(j); break
            if hit is None:
                continue
            if hit not in ref_cache:
                ref_cache[hit] = body_ref(hit)
            ref = ref_cache[hit]
            if not ref:
                continue
            mid = fitz.Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            pn = None; bestd = 7
            for t, wr in nums:
                d = ((wr.x0 + wr.x1) / 2 - mid.x) ** 2 + ((wr.y0 + wr.y1) / 2 - mid.y) ** 2
                if d ** 0.5 < bestd:
                    bestd = d ** 0.5; pn = t
            nets[dsu.f(pi)]['pins'].add(f'{ref}.{pn}' if pn else ref)
            break
    big = [r for r in bbox.values() if r.width > 12 and r.height > 12]
    # names: net-like words touching a wire group (not pin names inside IC bodies)
    for w in words:
        t = w[4]
        wc = fitz.Point((w[0] + w[2]) / 2, (w[1] + w[3]) / 2)
        if any(b.contains(wc) for b in big):
            continue
        if is_ref(t) or NOT_NET.search(t) or not NET_RE.match(t) or not re.search(r'[A-Z]', t):
            continue
        r = fitz.Rect(w[:4])
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        best = None
        for j in grid.near(cx, cy, r=3):
            d = rect_seg_dist(r, *segs[j])
            if d < 1.6 and (best is None or d < best[0]):
                best = (d, j)
        if not best:  # power / off-page port symbol: label sits a few pt away
            for j in grid.near(cx, cy, r=3):
                if j < len(wires):
                    continue
                d = rect_seg_dist(r, *segs[j])
                if d < 7.5 and (best is None or d < best[0]):
                    best = (d, j)
        if best:
            nets[dsu.f(best[1])]['names'].add(t)
    out = []
    for k, v in nets.items():
        if v['pins'] or v['names']:
            out.append({'page': pno, 'names': sorted(v['names']), 'pins': sorted(v['pins'])})
    return out


def build(pdf, out, top=None, bot=None):
    for p in (top, bot):
        if p:
            REFSET.update(w[4] for w in fitz.open(p)[0].get_text('words') if REF_RE.match(w[4]))
    print('refdes from placement:', len(REFSET))
    d = fitz.open(pdf)
    allnets = []
    for i, pg in enumerate(d):
        allnets += page_nets(pg, i + 1)
    # merge across pages by name
    byname = defaultdict(lambda: {'pins': set(), 'pages': set()})
    unnamed = []
    for nt in allnets:
        if not nt['names']:
            if len(nt['pins']) > 1:
                unnamed.append(nt)
            continue
        for nm in nt['names']:
            byname[nm]['pins'].update(nt['pins']); byname[nm]['pages'].add(nt['page'])
            byname[nm].setdefault('alias', set()).update(nt['names'])
    res = {nm: {'pins': sorted(v['pins']), 'pages': sorted(v['pages']), 'alias': sorted(v['alias'] - {nm})}
           for nm, v in byname.items()}
    json.dump({'nets': res, 'unnamed': [{'page': u['page'], 'pins': sorted(u['pins'])} for u in unnamed]},
              open(out, 'w', encoding='utf-8'), indent=0)
    print(f'{len(res)} named nets, {len(unnamed)} unnamed groups -> {out}')


def load(p):
    return json.load(open(p, encoding='utf-8'))


def find_nets(db, pat):
    rx = re.compile(pat, re.I)
    exact = [k for k in db['nets'] if k.upper() == pat.upper()]
    return exact or sorted(k for k in db['nets'] if rx.search(k))


def cmd_net(db, pat):
    for k in find_nets(db, pat)[:30]:
        v = db['nets'][k]
        print(f"{k}  (p. {','.join(map(str, v['pages']))})" + (f"  alias: {','.join(v['alias'])}" if v['alias'] else ''))
        print('   ', ' '.join(v['pins']) or '-')


def cmd_part(db, ref):
    ref = ref.upper()
    rows = []
    for k, v in db['nets'].items():
        ps = [p for p in v['pins'] if p.split('.')[0] == ref]
        if ps:
            rows.append((ps, k))
    for ps, k in sorted(rows, key=lambda r: r[0]):
        print(f"{','.join(ps):14s} {k}")
    for u in db['unnamed']:
        ps = [p for p in u['pins'] if p.split('.')[0] == ref]
        if ps:
            print(f"{','.join(ps):14s} (unnamed, p. {u['page']}): {' '.join(u['pins'])}")


def cmd_show(db, what, top, bot, prefix):
    refs = set()
    for item in what.split(','):
        exact = item.upper() in (k.upper() for k in db['nets'])
        if not exact and REF_RE.match(item.upper()):
            refs.add(item.upper())
        else:
            for k in find_nets(db, item)[:1]:
                refs.update(p.split('.')[0] for p in db['nets'][k]['pins'])
                print('net', k)
    found = {}
    for side, path in (('TOP', top), ('BOT', bot)):
        d = fitz.open(path); pg = d[0]; hits = []
        for w in pg.get_text('words'):
            if w[4] in refs:
                r = fitz.Rect(w[:4]); hits.append(r); found[w[4]] = side
                a = pg.add_rect_annot(r + (-3, -3, 3, 3)); a.set_colors(stroke=(1, 0, 0)); a.set_border(width=2); a.update()
        if hits:
            u = hits[0]
            for r in hits: u |= r
            pg.get_pixmap(dpi=220, clip=(u + (-60, -60, 60, 60)) * pg.rotation_matrix).save(f'{prefix}_{side}.png')
            pg.get_pixmap(dpi=110).save(f'{prefix}_{side}_full.png')
            print(f'{side}: {len(hits)} -> {prefix}_{side}.png')
    for r in sorted(refs):
        print(f'  {r:8s} {found.get(r, "not on placement")}')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'build': build(*a[1:5])
    elif a[0] == 'net': cmd_net(load(a[1]), a[2])
    elif a[0] == 'part': cmd_part(load(a[1]), a[2])
    elif a[0] == 'show': cmd_show(load(a[1]), a[2], a[3], a[4], a[5])
