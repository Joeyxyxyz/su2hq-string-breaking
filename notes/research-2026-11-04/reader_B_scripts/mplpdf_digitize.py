"""Digitize matplotlib-generated vector PDF figures (pure python, reads file given as argv[1]).
Outputs, per axes: tick calibration, polylines (with stroke colour) and marker sets (with fill colour)
in data coordinates.  Read-only; never executes anything from the PDF."""
import sys, re, zlib, json

def get_streams(data):
    objs = {}
    for m in re.finditer(rb'(\d+)\s+(\d+)\s+obj(.*?)endobj', data, re.S):
        num = int(m.group(1)); body = m.group(3)
        sm = re.search(rb'<<(.*?)>>\s*stream\r?\n', body, re.S)
        if not sm:
            objs[num] = (body, None); continue
        d = sm.group(1); raw = body[sm.end():body.rfind(b'endstream')]
        if b'/FlateDecode' in d:
            try: raw = zlib.decompress(raw)
            except Exception: raw = zlib.decompressobj().decompress(raw)
        objs[num] = (d, raw)
    return objs

TOK = re.compile(rb'\((?:\\.|[^\\)])*\)|/[^\s/\[\]()<>]+|-?\d*\.\d+|-?\d+|[A-Za-z\'"*]+\d?\*?|\[|\]|<<|>>|<[0-9A-Fa-f\s]*>')

def mat_mul(m1, m2):
    a,b,c,d,e,f = m1; A,B,C,D,E,F = m2
    return [a*A+b*C, a*B+b*D, c*A+d*C, c*B+d*D, e*A+f*C+E, e*B+f*D+F]

def apply(m, x, y):
    a,b,c,d,e,f = m
    return (a*x+c*y+e, b*x+d*y+f)

def interpret(stream):
    toks = TOK.findall(stream)
    stack = []
    gs = {'ctm':[1,0,0,1,0,0], 'stroke':(0,0,0), 'fill':(0,0,0), 'clip':None, 'lw':1}
    gstack = []
    path = []  # list of subpaths, each list of points
    cur = None
    items = []
    text = None
    pending_re = None
    def num(t):
        return float(t)
    i = 0
    while i < len(toks):
        t = toks[i]; i += 1
        if re.fullmatch(rb'-?\d*\.\d+|-?\d+', t):
            stack.append(float(t)); continue
        if t.startswith(b'/') or t.startswith(b'(') or t.startswith(b'<') or t in (b'[', b']'):
            stack.append(t); continue
        op = t.decode('latin1')
        if op == 'q':
            gstack.append(dict(gs, ctm=list(gs['ctm']))); stack=[]
        elif op == 'Q':
            if gstack: gs = gstack.pop()
            stack=[]
        elif op == 'cm':
            m = [x for x in stack[-6:]]; gs['ctm'] = mat_mul(m, gs['ctm']); stack=[]
        elif op == 'w':
            gs['lw'] = stack[-1] if stack else 1; stack=[]
        elif op in ('RG',):
            gs['stroke'] = tuple(round(x,4) for x in stack[-3:]); stack=[]
        elif op in ('rg',):
            gs['fill'] = tuple(round(x,4) for x in stack[-3:]); stack=[]
        elif op == 'G':
            gs['stroke'] = (round(stack[-1],4),)*3; stack=[]
        elif op == 'g':
            gs['fill'] = (round(stack[-1],4),)*3; stack=[]
        elif op in ('SC','SCN'):
            nums=[x for x in stack if isinstance(x,float)]
            if len(nums)>=3: gs['stroke']=tuple(round(x,4) for x in nums[-3:])
            stack=[]
        elif op in ('sc','scn'):
            nums=[x for x in stack if isinstance(x,float)]
            if len(nums)>=3: gs['fill']=tuple(round(x,4) for x in nums[-3:])
            stack=[]
        elif op == 'm':
            x,y = stack[-2:]; cur=[apply(gs['ctm'],x,y)]; path.append(cur); stack=[]
        elif op == 'l':
            x,y = stack[-2:]
            if cur is None: cur=[]; path.append(cur)
            cur.append(apply(gs['ctm'],x,y)); stack=[]
        elif op == 'c':
            x,y = stack[-2:]
            if cur is None: cur=[]; path.append(cur)
            cur.append(apply(gs['ctm'],x,y)); stack=[]
        elif op in ('v','y'):
            x,y = stack[-2:]
            if cur is None: cur=[]; path.append(cur)
            cur.append(apply(gs['ctm'],x,y)); stack=[]
        elif op == 'h':
            stack=[]
        elif op == 're':
            x,y,w,h = stack[-4:]
            pts=[apply(gs['ctm'],x,y),apply(gs['ctm'],x+w,y),apply(gs['ctm'],x+w,y+h),apply(gs['ctm'],x,y+h)]
            cur=pts; path.append(cur); stack=[]
        elif op in ('W','W*'):
            # clip to bounding box of current path
            if path:
                xs=[p[0] for sp in path for p in sp]; ys=[p[1] for sp in path for p in sp]
                gs['clip']=(min(xs),min(ys),max(xs),max(ys))
            stack=[]
        elif op in ('S','s','f','F','f*','B','B*','b','b*','n'):
            if op != 'n' and path:
                items.append({'type':'path','op':op,'subpaths':[list(sp) for sp in path],
                              'stroke':gs['stroke'],'fill':gs['fill'],'clip':gs['clip'],'lw':gs['lw']})
            path=[]; cur=None; stack=[]
        elif op == 'Do':
            name = stack[-1].decode('latin1') if stack else '?'
            x,y = apply(gs['ctm'],0,0)
            items.append({'type':'xobj','name':name,'pos':(x,y),'fill':gs['fill'],'stroke':gs['stroke'],'clip':gs['clip']})
            stack=[]
        elif op == 'BT':
            text={'tm':[1,0,0,1,0,0],'str':'', 'size':None}; stack=[]
        elif op == 'Tf':
            if text is not None: text['size']=stack[-1]
            stack=[]
        elif op == 'Td':
            if text is not None:
                tx,ty=stack[-2:]; text['tm']=mat_mul([1,0,0,1,tx,ty],text['tm'])
            stack=[]
        elif op == 'Tm':
            if text is not None: text['tm']=list(stack[-6:])
            stack=[]
        elif op in ('Tj',"'",'"'):
            if text is not None and stack:
                s=stack[-1]
                if s.startswith(b'('): text['str']+=s[1:-1].decode('latin1')
            stack=[]
        elif op == 'TJ':
            if text is not None:
                for s in stack:
                    if isinstance(s,bytes) and s.startswith(b'('): text['str']+=s[1:-1].decode('latin1')
            stack=[]
        elif op == 'ET':
            if text is not None:
                m=mat_mul(text['tm'],gs['ctm'])
                items.append({'type':'text','str':text['str'],'pos':(m[4],m[5]),'size':text['size'],'rot':(m[0],m[1])})
            text=None; stack=[]
        else:
            stack=[]
    return items

def main():
    fn = sys.argv[1]
    data = open(fn,'rb').read()
    objs = get_streams(data)
    # page content stream: the object referenced by /Contents in the page dict
    m = re.search(rb'/Type\s*/Page[^s].*?/Contents\s+(\d+)\s+0\s+R', data, re.S)
    if not m:
        m = re.search(rb'/Contents\s+(\d+)\s+0\s+R', data)
    cnum = int(m.group(1))
    stream = objs[cnum][1]
    items = interpret(stream)
    # identify axes: clip rects used for data
    clips = []
    for it in items:
        c = it.get('clip')
        if c and c not in clips: clips.append(c)
    out = {'file':fn, 'axes':[]}
    # tick detection: 2-point straight paths of short length, adjacent to a clip rect edge
    for ax in clips:
        x0,y0,x1,y1 = ax
        if (x1-x0) < 20 or (y1-y0) < 20: continue
        xt=[]; yt=[]
        for k,it in enumerate(items):
            if it['type']!='path' or it.get('clip') is not None: continue
            sps = it['subpaths']
            if len(sps)!=1 or len(sps[0])!=2: continue
            (ax_,ay_),(bx_,by_) = sps[0]
            L = ((ax_-bx_)**2+(ay_-by_)**2)**0.5
            if L>8 or L<1: continue
            # following text label
            lab=None
            for j in range(k+1,min(k+6,len(items))):
                if items[j]['type']=='text':
                    lab=items[j]['str']; tx,ty=items[j]['pos']
                    # minus sign drawn as a glyph XObject just left of the text on the same baseline
                    for jj in range(max(0,k-3),min(len(items),j+4)):
                        g=items[jj]
                        if g['type']=='xobj' and 'minus' in g['name'] and abs(g['pos'][1]-ty)<1.0 and 0<tx-g['pos'][0]<14:
                            lab='-'+lab
                    break
                if items[j]['type']=='path': break
            if abs(ax_-bx_)<1e-6 and abs(ay_-y0)<0.6 and x0-0.6<=ax_<=x1+0.6:
                xt.append((ax_,lab))
            elif abs(ay_-by_)<1e-6 and abs(ax_-x0)<0.6 and y0-0.6<=ay_<=y1+0.6:
                yt.append((ay_,lab))
        def calib(ticks):
            pts=[]
            for p,lab in ticks:
                try: pts.append((p,float(lab.replace('−','-'))))
                except Exception: pass
            if len(pts)<2: return None, pts
            # least squares linear fit value = a*p + b
            n=len(pts); sp=sum(p for p,_ in pts); sv=sum(v for _,v in pts)
            spp=sum(p*p for p,_ in pts); spv=sum(p*v for p,v in pts)
            a=(n*spv-sp*sv)/(n*spp-sp*sp); b=(sv-a*sp)/n
            resid=max(abs(a*p+b-v) for p,v in pts)
            return (a,b,resid), pts
        cx, xpts = calib(xt); cy, ypts = calib(yt)
        axd={'clip':ax,'xticks':xpts,'yticks':ypts,'xcal':cx,'ycal':cy,'lines':[],'markers':[]}
        def tod(p):
            X = cx[0]*p[0]+cx[1] if cx else None
            Y = cy[0]*p[1]+cy[1] if cy else None
            return (X,Y)
        mk={}
        for it in items:
            if it.get('clip')!=ax: continue
            if it['type']=='path':
                for sp in it['subpaths']:
                    if len(sp)>=2:
                        axd['lines'].append({'op':it['op'],'stroke':it['stroke'],'fill':it['fill'],'lw':it['lw'],'npts':len(sp),
                                             'pts':[tod(p) for p in sp]})
            elif it['type']=='xobj':
                key=(it['name'],it['fill'])
                mk.setdefault(key,[]).append(tod(it['pos']))
        for (name,fill),pts in mk.items():
            axd['markers'].append({'name':name,'fill':fill,'pts':pts})
        out['axes'].append(axd)
    # also all texts (legend etc.)
    out['texts']=[(it['str'],round(it['pos'][0],2),round(it['pos'][1],2)) for it in items if it['type']=='text']
    out['glyphs']=[(it['name'],round(it['pos'][0],2),round(it['pos'][1],2)) for it in items if it['type']=='xobj' and not it['name'].startswith('/M')]
    print(json.dumps(out, indent=1, default=str))

main()
