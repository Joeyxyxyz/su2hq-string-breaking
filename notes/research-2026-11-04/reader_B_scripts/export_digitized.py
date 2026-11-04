import json, sys, os
src, outdir = sys.argv[1], sys.argv[2]
names = {
 'heavy_trunc_el': ('Fig1', {'line': 'untruncated', 'mark': 'heavy-quark-truncated'}),
 'heavy_trunc_chi': ('Fig2', {'line': 'untruncated', 'mark': 'heavy-quark-truncated'}),
 'electric_trunc': ('Fig3', {'line': 'untruncated', 'mark': 'qubit-Hamiltonian'}),
 'chi_trunc': ('Fig4', {'line': 'untruncated', 'mark': 'qubit-Hamiltonian'}),
 'overlap_G2_M1': ('Fig5', {}), 'theta1_G2_M1': ('Fig6', {}), 'theta2_G2_M1': ('Fig7', {}),
 'string1_TotalP1Ev': ('Fig9', {}), 'string3_TotalP1Ev': ('Fig10lower', {}), 'prob_plot': ('Fig11', {}),
 'meson_dispersion': ('Fig13', {}), 'meson_number_ibm_L12': ('Fig14lower', {}), 'meson_number_ibm_L104': ('Fig16lower', {}),
}
colour = {(0.0, 0.5451, 0.5451): 'teal', (0.502, 0.0, 0.502): 'purple', (0.0, 0.502, 0.0): 'green', (1.0, 0.549, 0.0): 'orange', (0.0, 0.0, 0.0): 'black'}
for base, (fig, _) in names.items():
    d = json.load(open(os.path.join(src, base + '.json')))
    ax = d['axes'][0]
    fn = os.path.join(outdir, f'{fig}_{base}_digitized.csv')
    with open(fn, 'w') as f:
        f.write('series,kind,colour,x,y\n')
        for i, ln in enumerate(ax['lines']):
            kind = 'errorbar' if ln['npts'] == 2 else 'line'
            for x, y in ln['pts']:
                f.write(f"line{i},{kind},{colour.get(tuple(ln['stroke']), str(ln['stroke']))},{x:.10g},{y:.10g}\n")
        for j, mk in enumerate(ax['markers']):
            for x, y in mk['pts']:
                if x is None: continue
                f.write(f"marker{j}:{mk['name']},marker,{colour.get(tuple(mk['fill']), str(mk['fill']))},{x:.10g},{y:.10g}\n")
    print('wrote', fn)
