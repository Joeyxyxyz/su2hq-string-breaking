import sys, re, zlib
data = open(sys.argv[1], 'rb').read()
outdir = sys.argv[2] if len(sys.argv) > 2 else None
# find objects
for m in re.finditer(rb'(\d+)\s+(\d+)\s+obj(.*?)endobj', data, re.S):
    num = int(m.group(1)); body = m.group(3)
    sm = re.search(rb'<<(.*?)>>\s*stream\r?\n', body, re.S)
    if not sm:
        continue
    d = sm.group(1)
    start = sm.end()
    end = body.rfind(b'endstream')
    raw = body[start:end]
    if b'/FlateDecode' in d:
        try:
            raw = zlib.decompress(raw)
        except Exception as e:
            try:
                raw = zlib.decompressobj().decompress(raw)
            except Exception as e2:
                raw = b'<<decompress failed>>'
    kind = 'other'
    if b'/Subtype /Form' in d or b'/Subtype/Form' in d:
        kind = 'form'
    elif b'/Subtype /Image' in d or b'/Subtype/Image' in d:
        kind = 'image'
    elif b'/Length1' in d or b'/FontFile' in d or b'/Subtype /Type1C' in d:
        kind = 'font'
    print(f'obj {num} kind={kind} dict={d[:200]!r} len={len(raw)}')
    if outdir and kind in ('other', 'form'):
        open(f'{outdir}/obj{num}.txt', 'wb').write(raw)
