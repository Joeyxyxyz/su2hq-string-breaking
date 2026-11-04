import sys, json, glob, math
sys.path.insert(0, sys.argv[1])
import check_L12 as C
tables = json.load(open(sys.argv[2]))
cl = {}
for t in tables:
    if t['figure'] == 'fig:quarksIBM12':
        cl[int(round(float(t['t'])/0.5))] = [float(r[1]) for r in t['rows']]
th0, th1 = 0.178691664, 0.105896916
ns = sorted(cl)
rs = C.run(th0, th1, [6, 7, 8], 0.5, ns)
rv = C.run(th0, th1, [], 0.5, ns)
for n in ns:
    diff = [rs[n][x]-rv[n][x] for x in range(12)]
    dev = [diff[x]-cl[n][x] for x in range(12)]
    print(f't={n*0.5:4.1f} n={n:2d} my_half_sum={sum(diff)/2:.4f} table_half_sum={sum(cl[n])/2:.4f} max|dev|={max(abs(d) for d in dev):.4f} at x={max(range(12), key=lambda x: abs(dev[x]))}')
