import re, sys, zlib
data = open(sys.argv[1], 'rb').read()
for m in re.finditer(rb'(\d+)\s+0\s+obj\s*<<(.*?)>>\s*stream\r?\n', data, re.S):
    d = m.group(2)
    if b'/Image' not in d: continue
    w = re.search(rb'/Width\s+(\d+)', d); h = re.search(rb'/Height\s+(\d+)', d)
    if not w: continue
    W, H = int(w.group(1)), int(h.group(1))
    if W < 100 and H < 100: continue
    ln = re.search(rb'/Length\s+(\d+)(\s+0\s+R)?', d)
    start = m.end()
    end = data.find(b'endstream', start)
    raw = zlib.decompress(data[start:end])
    pred = b'/Predictor' in d
    bpp = 3
    if pred:
        # PNG predictors: each row prefixed by filter byte
        rowlen = W * bpp
        out = bytearray(); prev = bytearray(rowlen)
        for r in range(H):
            ft = raw[r*(rowlen+1)]; row = bytearray(raw[r*(rowlen+1)+1:(r+1)*(rowlen+1)])
            for i in range(rowlen):
                a = row[i-bpp] if i >= bpp else 0; b = prev[i]; c = prev[i-bpp] if i >= bpp else 0
                if ft == 1: row[i] = (row[i] + a) & 255
                elif ft == 2: row[i] = (row[i] + b) & 255
                elif ft == 3: row[i] = (row[i] + ((a + b) >> 1)) & 255
                elif ft == 4:
                    p = a + b - c; pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
                    pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                    row[i] = (row[i] + pr) & 255
            out += row; prev = row
        raw = bytes(out)
    print(f'image obj {m.group(1).decode()} {W}x{H} predictor={pred} bytes={len(raw)} expected={W*H*3}')
    def px(x, y):
        i = (y*W + x)*3; return tuple(raw[i:i+3])
    # row bands along several columns
    for frac in [float(f) for f in sys.argv[2].split(',')]:
        x = min(W-1, int(frac*W))
        bands = []; cur = px(x, 0); s = 0
        for y in range(1, H):
            p = px(x, y)
            if max(abs(p[i]-cur[i]) for i in range(3)) > 6:
                bands.append((s, y-1, cur)); s = y; cur = p
        bands.append((s, H-1, cur))
        print(f'  column frac={frac} x={x}: {len(bands)} bands; heights={[b[1]-b[0]+1 for b in bands]}')
    # column bands along a row
    for frac in [float(f) for f in sys.argv[3].split(',')]:
        y = min(H-1, int(frac*H))
        bands = []; cur = px(0, y); s = 0
        for x in range(1, W):
            p = px(x, y)
            if max(abs(p[i]-cur[i]) for i in range(3)) > 6:
                bands.append((s, x-1, cur)); s = x; cur = p
        bands.append((s, W-1, cur))
        print(f'  row frac={frac} y={y}: {len(bands)} bands; widths={[b[1]-b[0]+1 for b in bands]}')
