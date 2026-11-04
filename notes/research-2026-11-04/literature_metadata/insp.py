import sys, json
full='--abs' in sys.argv
for f in [a for a in sys.argv[1:] if not a.startswith('--')]:
    d=json.load(open(f))
    hits=d.get('hits',{})
    print('TOTAL', hits.get('total'))
    for h in hits.get('hits',[]):
        m=h['metadata']
        t=m.get('titles',[{}])[0].get('title')
        ax=[e.get('value') for e in m.get('arxiv_eprints',[])]
        pi=m.get('publication_info',[])
        pis=[]
        for p in pi:
            pis.append(' '.join(str(p.get(k,'')) for k in ['journal_title','journal_volume','artid','page_start','year'] if p.get(k)))
        dois=[x.get('value') for x in m.get('dois',[])]
        au=[a.get('full_name') for a in m.get('authors',[])]
        nau=m.get('author_count', len(au))
        cc=m.get('citation_count')
        print(ax, '|', t)
        print('   AU(%s):'%nau, '; '.join(au[:8]))
        print('   PUB:', pis, 'DOI:', dois[:2], 'cites:', cc)
        if full:
            ab=m.get('abstracts',[])
            if ab: print('   ABS:', ' '.join(ab[0].get('value','').split()))
        print()
