"""Clear picture of where parts are: whole side + zoom, numbered markers, legend.

  python -I board_pic.py <placement.pdf> <out.png> "<title>" REF[=note] REF[=note] ... [--land REF=label ...]

Placement PDF = LCFC silkscreen (TOP or BOT). Orientation is kept as in the PDF
(checked for NM-A251 BOT: matches the board seen with the bottom cover removed).
"""
import sys
import pymupdf as fitz
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

COLORS = [(230, 0, 0), (0, 140, 0), (0, 90, 230), (220, 120, 0), (170, 0, 170), (0, 150, 150), (120, 70, 0), (90, 90, 90)]


def font(sz):
    for f in ('arialbd.ttf', 'arial.ttf', 'DejaVuSans-Bold.ttf'):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def main(a):
    pdf, out, title = a[0], a[1], a[2]
    items, lands, mode = [], [], 'p'
    for x in a[3:]:
        if x == '--land':
            mode = 'l'; continue
        ref, _, note = x.partition('=')
        (items if mode == 'p' else lands).append((ref.upper(), note))
    pg = fitz.open(pdf)[0]
    m = pg.rotation_matrix
    pos = {}
    for w in pg.get_text('words'):
        p = fitz.Point((w[0] + w[2]) / 2, (w[1] + w[3]) / 2) * m
        pos.setdefault(w[4].upper(), p)
    dpi = 160; k = dpi / 72
    pix = pg.get_pixmap(dpi=dpi)
    base = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    base = ImageEnhance.Contrast(base.convert('L').convert('RGB')).enhance(1.6)
    # overview
    ov = base.copy(); d = ImageDraw.Draw(ov)
    for ref, lab in lands:
        if ref in pos:
            x, y = pos[ref].x * k, pos[ref].y * k
            d.rectangle([x - 6, y - 6, x + 6, y + 6], fill=(0, 0, 160))
            d.text((x + 10, y - 14), lab or ref, fill=(0, 0, 160), font=font(26))
    pts = []
    for i, (ref, note) in enumerate(items):
        if ref not in pos:
            continue
        c = COLORS[i % len(COLORS)]
        x, y = pos[ref].x * k, pos[ref].y * k; pts.append((x, y))
        d.ellipse([x - 28, y - 28, x + 28, y + 28], outline=c, width=6)
    if pts:
        x0 = min(p[0] for p in pts) - 90; x1 = max(p[0] for p in pts) + 90
        y0 = min(p[1] for p in pts) - 90; y1 = max(p[1] for p in pts) + 90
        d.rectangle([x0, y0, x1, y1], outline=(255, 160, 0), width=5)
    ov.thumbnail((1500, 1500))
    # zoom
    zdpi = 600; zk = zdpi / 72
    if pts:
        cx0, cy0, cx1, cy1 = (x0 / k, y0 / k, x1 / k, y1 / k)
        clip = fitz.Rect(cx0, cy0, cx1, cy1)  # get_pixmap clip is in displayed (rotated) coords
        zp = pg.get_pixmap(dpi=zdpi, clip=clip)
        zoom = Image.frombytes('RGB', (zp.width, zp.height), zp.samples)
        zoom = ImageEnhance.Contrast(zoom.convert('L').convert('RGB')).enhance(1.6)
        zd = ImageDraw.Draw(zoom)
        for i, (ref, note) in enumerate(items):
            if ref not in pos:
                continue
            c = COLORS[i % len(COLORS)]
            x, y = (pos[ref].x - cx0) * zk, (pos[ref].y - cy0) * zk
            zd.ellipse([x - 45, y - 45, x + 45, y + 45], outline=c, width=8)
            zd.ellipse([x + 30, y - 75, x + 80, y - 25], fill=c)
            zd.text((x + 55, y - 50), str(i + 1), fill='white', font=font(34), anchor='mm')
        zoom.thumbnail((1500, 1100))
    else:
        zoom = Image.new('RGB', (10, 10), 'white')
    # legend
    lf = font(28)
    rows = [(i, ref, note) for i, (ref, note) in enumerate(items)]
    W = max(ov.width, zoom.width) if zoom.width > 10 else ov.width
    H = 60 + ov.height + 20 + (zoom.height + 20 if zoom.width > 10 else 0) + 44 * len(rows) + 20
    img = Image.new('RGB', (W + 40, H), 'white'); dd = ImageDraw.Draw(img)
    dd.text((20, 12), title, fill='black', font=font(34))
    y = 60
    img.paste(ov, (20, y)); y += ov.height + 20
    if zoom.width > 10:
        img.paste(zoom, (20, y)); dd.rectangle([18, y - 2, 22 + zoom.width, y + zoom.height + 2], outline=(255, 160, 0), width=4)
        y += zoom.height + 20
    for i, ref, note in rows:
        c = COLORS[i % len(COLORS)]
        dd.ellipse([20, y, 56, y + 36], fill=c); dd.text((38, y + 18), str(i + 1), fill='white', font=font(24), anchor='mm')
        dd.text((70, y + 2), f'{ref}  {note}' + ('' if ref in pos else '  (not on this side)'), fill='black', font=lf)
        y += 44
    img.save(out)
    print(out)


if __name__ == '__main__':
    main(sys.argv[1:])
