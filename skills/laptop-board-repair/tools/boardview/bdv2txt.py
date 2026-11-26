"""Decode a Honhan .bdv boardview to text: python -I bdv2txt.py in.bdv out.txt"""
import sys
data = open(sys.argv[1], 'rb').read()
out = bytearray(); key = 160
for line in data.split(b'\r\n'):
    out += bytes(((key - b) & 0xFF) for b in line) + b'\n'
    key += 1
    if key > 285: key = 159
open(sys.argv[2], 'wb').write(out)
