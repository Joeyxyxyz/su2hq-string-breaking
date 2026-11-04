import json, sys
nb = json.load(open(sys.argv[1], encoding='utf-8'))
maxout = int(sys.argv[2]) if len(sys.argv) > 2 else 400
for i, c in enumerate(nb.get('cells', [])):
    src = ''.join(c.get('source', []))
    print(f'##### cell {i} [{c.get("cell_type")}] exec={c.get("execution_count")}')
    print(src)
    if c.get('cell_type') == 'code':
        for o in c.get('outputs', []):
            txt = ''
            if 'text' in o:
                txt = ''.join(o['text'])
            elif 'data' in o and 'text/plain' in o['data']:
                txt = ''.join(o['data']['text/plain'])
            elif o.get('output_type') == 'error':
                txt = 'ERROR: ' + o.get('ename', '') + ': ' + o.get('evalue', '')
            if txt:
                print('----- output:')
                print(txt[:maxout] + (' ...[truncated]' if len(txt) > maxout else ''))
