import sys, difflib, re
a = open(sys.argv[1], encoding='utf-8', errors='replace').read()
b = open(sys.argv[2], encoding='utf-8', errors='replace').read()
# optionally cut b at a marker
if len(sys.argv) > 3:
    cut = sys.argv[3]
    i = b.find(cut)
    if i >= 0:
        b = b[:i]
    j = a.find(cut)
    if j >= 0:
        a = a[:j]
ta = re.findall(r'\S+|\n', a)
tb = re.findall(r'\S+|\n', b)
sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False)
C = 10
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal':
        continue
    pre = ' '.join(t for t in ta[max(0, i1 - C):i1] if t != '\n')
    post = ' '.join(t for t in ta[i2:i2 + C] if t != '\n')
    old = ' '.join(t if t != '\n' else '\\n' for t in ta[i1:i2])
    new = ' '.join(t if t != '\n' else '\\n' for t in tb[j1:j2])
    print(f'--- [{tag}] ...{pre} [-{old}-] {{+{new}+}} {post}...')
    print()
