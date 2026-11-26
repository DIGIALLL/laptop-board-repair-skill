"""Decode a p80sniff capture: UART 115200 on channel B, burst summary for A.
python -I decode.py cap.txt"""
import sys; sys.stdout.reconfigure(encoding='utf-8')
L=open(sys.argv[1]).read().split('\n')
hdr=L[0].split(); mhz=int(hdr[1]); a0,b0=int(hdr[2]),int(hdr[3])
ev=[]
for l in L[1:]:
    f=l.split()
    if len(f)==3 and f[0].isdigit(): ev.append((int(f[1])/mhz, int(f[2][0]), int(f[2][1])))
def trans(idx, init):
    out=[]; p=init
    for e in ev:
        if e[idx]!=p: out.append((e[0],e[idx])); p=e[idx]
    return out
tb=trans(2,b0); ta=trans(1,a0)
import bisect
tbt=[t for t,_ in tb]
def lvl(t):
    i=bisect.bisect_right(tbt,t); return tb[i-1][1] if i else b0
bit=1e6/115200; out=[]; i=0
while i<len(tb):
    t,v=tb[i]
    if v==0 and lvl(t-bit*0.5)==1:
        val=sum((lvl(t+bit*(1.5+k))<<k) for k in range(8)); out.append((t,val,lvl(t+bit*9.5)))
        e=t+bit*9.6
        while i<len(tb) and tb[i][0]<e: i+=1
        continue
    i+=1
print(f'B: {len(tb)} edges, {len(out)} UART bytes; A: {len(ta)} edges; capture {ev[-1][0]/1000 if ev else 0:.0f} ms')
line=''; t0=None
for t,v,s in out:
    if t0 is None: t0=t
    c=chr(v) if 32<=v<127 else ('\n' if v==10 else '' if v==13 else f'<{v:02X}>')
    if c=='\n': print(f'{t0/1000:8.1f} ms  {line}'); line=''; t0=None
    else: line+=c
if line: print(f'{t0/1000:8.1f} ms  {line}')
# A bursts
if ta:
    bursts=[]; cur=[ta[0]]
    for x,y in zip(ta,ta[1:]):
        if y[0]-x[0]>200: bursts.append(cur); cur=[y]
        else: cur.append(y)
    bursts.append(cur)
    print('A bursts (gap>200us):')
    for b in bursts[:80]:
        w=[(b[k+1][0]-b[k][0]) for k in range(len(b)-1)]
        print(f'  {b[0][0]/1000:8.2f} ms  edges {len(b):4d}  dur {b[-1][0]-b[0][0]:8.1f} us  minw {min(w) if w else 0:.2f} us')
