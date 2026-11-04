"""My own check: interior of a long string ~ ring fully covered by flux (all links excited).
Vacuum-subtracted <P0_x P1_x+1 + P1_x P0_x+1> after U^dag U_Tr^n U, for ring sizes N, to compare with
Table XIV-XVIII interior means and discriminate the theta2 used on the 104-site run."""
import sys, importlib
N = int(sys.argv[1])
sys.argv = [sys.argv[0], str(N)]
sys.path.insert(0, sys.argv[0].rsplit('/', 1)[0])
import check_L12 as C
assert C.N == N
cands = {'fit@L=52': (0.178133757, 0.080638586), 'L->inf': (0.178133757, 0.078667144), 'L=10 opt': (0.178211657, 0.100328414)}
for name, (t0, t1) in cands.items():
    rs = C.run(t0, t1, list(range(N)), 0.5, [2, 4, 6, 8, 10])
    rv = C.run(t0, t1, [], 0.5, [2, 4, 6, 8, 10])
    vals = []
    for n in (2, 4, 6, 8, 10):
        d = [rs[n][x]-rv[n][x] for x in range(N)]
        vals.append((sum(d[0::2])/len(d[0::2]), sum(d[1::2])/len(d[1::2])))
    print(f'N={N} {name:9s}: ' + '  '.join(f't={n*0.5:.0f}: {e:.4f}/{o:.4f}' for n, (e, o) in zip((2, 4, 6, 8, 10), vals)), flush=True)
