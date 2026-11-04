import sys, json, math
sys.path.insert(0, sys.argv[1])
import check_L12 as C
tables = json.load(open(sys.argv[2]))
cl = {int(round(float(t['t'])/0.5)): [float(r[1]) for r in t['rows']] for t in tables if t['figure'] == 'fig:quarksIBM12'}
ns = sorted(cl)
cands = {'L=6 optimum': (0.178691664, 0.105896916), 'L->inf asymptote': (0.178133757, 0.078667144),
         'fit@L=52': (0.178133757, 0.080638586), 'L=10 optimum': (0.178211657, 0.100328414), 'L=3 optimum': (0.180046188, 0.110992849)}
for name, (a, b) in cands.items():
    rs = C.run(a, b, [6, 7, 8], 0.5, ns); rv = C.run(a, b, [], 0.5, ns)
    devs = [rs[n][x]-rv[n][x]-cl[n][x] for n in ns for x in range(12)]
    print(f'{name:18s}: RMS dev over 13 tables x 12 sites = {math.sqrt(sum(d*d for d in devs)/len(devs)):.5f}  max|dev| = {max(abs(d) for d in devs):.4f}')
