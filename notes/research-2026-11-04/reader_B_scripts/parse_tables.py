import re, sys, json
src = open(sys.argv[1], encoding='utf-8').read()
outdir = sys.argv[2]
roman = ['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX']
blocks = re.findall(r'\\begin\{(table|longtable)\}(.*?)\\end\{\1\}', src, re.S)
tables = []
for k, (kind, body) in enumerate(blocks):
    cap = re.search(r'\\caption\{(.*?)\}\s*$', body.strip(), re.S)
    capm = re.search(r'\\caption\{(.*)\}', body, re.S)
    caption = capm.group(1).strip() if capm else ''
    tm = re.search(r't=([0-9.]+)\$', caption)
    fig = re.search(r'\\ref\{(fig:[^}]+)\}', caption)
    rows = []
    for line in body.splitlines():
        m = re.match(r'\s*(\d+)\s*&\s*(-?[0-9.]+)\s*&\s*(-?[0-9.]+)\$\s*\\pm\s*\$(-?[0-9.]+)\s*\\\\', line)
        if m:
            rows.append((int(m.group(1)), m.group(2), m.group(3), m.group(4)))
    tables.append({'label': 'TABLE ' + roman[k], 'kind': kind, 't': tm.group(1) if tm else None,
                   'figure': fig.group(1) if fig else None, 'caption_tex': caption, 'rows': rows})
for t in tables:
    fn = f"{outdir}/table_{t['label'].split()[1]}_t{t['t']}_{t['figure'].split(':')[1]}.csv"
    with open(fn, 'w') as f:
        f.write('x,classical,ibm_torino,ibm_torino_err\n')
        for r in t['rows']:
            f.write(','.join(str(v) for v in r) + '\n')
    xs = [r[0] for r in t['rows']]
    cl = [float(r[1]) for r in t['rows']]; hw = [float(r[2]) for r in t['rows']]; er = [float(r[3]) for r in t['rows']]
    s_cl = sum(cl); s_hw = sum(hw); s_er = sum(e*e for e in er) ** 0.5
    print(f"{t['label']:13s} {t['kind']:9s} t={t['t']:5s} fig={t['figure']:18s} nrows={len(xs)} x={xs[0]}..{xs[-1]} "
          f"sum_cl={s_cl:.4f} half={s_cl/2:.4f} sum_hw={s_hw:.4f} half={s_hw/2:.4f} (quad-err/2={s_er/2:.4f})")
json.dump(tables, open(f'{outdir}/all_tables.json', 'w'), indent=0)
