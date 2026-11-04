import json, sys
d = json.load(open(sys.argv[1]))
maxpts = int(sys.argv[2]) if len(sys.argv) > 2 else 400
print('#', d['file'])
for k, ax in enumerate(d['axes']):
    print(f'## axes {k} clip={ax["clip"]}')
    print('xcal', ax['xcal'], '\nycal', ax['ycal'])
    print('xticks', ax['xticks'])
    print('yticks', ax['yticks'])
    for ln in ax['lines']:
        pts = ln['pts']
        def f(v, n):
            return None if v is None else float(f'{v:.{n}g}')
        print(f'LINE op={ln["op"]} stroke={ln["stroke"]} fill={ln["fill"]} lw={ln["lw"]} n={ln["npts"]}')
        print('   ', [(f(x, 8), f(y, 9)) for x, y in pts[:maxpts]])
    for mk in ax['markers']:
        print(f'MARK {mk["name"]} fill={mk["fill"]} n={len(mk["pts"])}')
        print('   ', [(None if x is None else float(f'{x:.8g}'), None if y is None else float(f'{y:.9g}')) for x, y in mk['pts'][:maxpts]])
print('TEXTS', d['texts'])
print('GLYPHS', d['glyphs'])
