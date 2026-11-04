import sys, xml.etree.ElementTree as ET
ns={'a':'http://www.w3.org/2005/Atom','x':'http://arxiv.org/schemas/atom'}
full = '--abs' in sys.argv
for f in [a for a in sys.argv[1:] if not a.startswith('--')]:
    t=ET.parse(f).getroot()
    for e in t.findall('a:entry',ns):
        gid=e.find('a:id',ns).text
        tt=e.find('a:title',ns)
        if tt is None:
            print('NO ENTRY', gid); continue
        title=' '.join(tt.text.split())
        auths=[a.find('a:name',ns).text for a in e.findall('a:author',ns)]
        affs=[]
        jr=e.find('x:journal_ref',ns); doi=e.find('x:doi',ns); cm=e.find('x:comment',ns)
        pub=e.find('a:published',ns).text; upd=e.find('a:updated',ns).text
        print(gid, '| pub', pub[:10], '| upd', upd[:10])
        print('  T:', title)
        print('  A:', ', '.join(auths[:15]), ('... (+%d more)'%(len(auths)-15) if len(auths)>15 else ''))
        print('  JR:', ' '.join(jr.text.split()) if jr is not None else None, '| DOI:', doi.text if doi is not None else None)
        print('  C:', ' '.join(cm.text.split()) if cm is not None else None)
        if full:
            print('  ABS:', ' '.join(e.find('a:summary',ns).text.split()))
        print()
