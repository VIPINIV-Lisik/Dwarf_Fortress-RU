def forms(text):
    lead='богом ' if text.startswith('богом ') else ''
    head,_,tail=text[len(lead):].partition(' ')
    reflex=head.endswith('ся')
    a=head[:-2] if reflex else head
    stem=lead+a[:-2]
    suffix=('ся' if reflex else '')+(' '+tail if tail else '')
    if a in ('девичий','паучий'):
        endings=('ий ьего ьему ий ьим ьем','ья ьей ьей ью ьей ьей',
                 'ье ьего ьему ье ьим ьем','ьи ьих ьим ьи ьими ьих')
    elif a=='большой':
        endings=('ой ого ому ой им ом','ая ой ой ую ой ой','ое ого ому ое им ом','ие их им ие ими их')
    elif a.endswith(('щий','ший','чий','жий')):
        endings=('ий его ему ий им ем','ая ей ей ую ей ей','ее его ему ее им ем','ие их им ие ими их')
    else:
        assert a.endswith('ый') and a[-3] in 'твн',(text,a)
        endings=('ый ого ому ый ым ом','ая ой ой ую ой ой','ое ого ому ое ым ом','ые ых ым ые ыми ых')
    return [[stem+end+suffix for end in row.split()] for row in endings]

def apply(t):
    table=t.tables['words']
    phrases=t.tables['phrases']
    lookup={r[2]:r for r in phrases if r[:2]==['W','a']}
    pos=max(i for i,r in enumerate(phrases) if r[0]=='W')+1
    extra=[]
    t.name_adjectives={}
    t.name_forms={}
    changes={'с ямочками':'ямчатый','красного дерева':'махагоновый',
             'доведённый до совершенства':'усовершенствованный'}
    for idx,r in enumerate(table):
        for col,part in ((6,2),(10,7)):
            base=r[col]
            # The native fallback uses -ой for feminine names, including
            # Нырнувшая and Грезящая. Supply the actual six forms.
            # Больший shares three nominatives with большой. Keep its
            # distinct masculine forms and use большой for size in names.
            if not base or base=='больший' or not (' ' in base or base.endswith(('ся','щий','ший','чий','жий')) or base=='большой'):
                continue
            corrected=changes.get(base,base)
            group=forms(corrected)
            t.name_adjectives[idx,part]=corrected
            for i,cases in enumerate(group):
                value=cases[0]
                t.change(r,col+i,value,'words',base)
                if value in lookup:
                    line=lookup[value]
                    for j,v in enumerate(cases,3):
                        t.change(line,j,v,'W',value)
                else:
                    line=['W','a',value,*cases]
                    lookup[value]=line
                    extra.append(line)
                    t.changes.append((t.mark,'W',value,'',' / '.join(cases)))
                assert t.name_forms.get(value,(i,cases))==(i,cases),(base,value,cases)
                t.name_forms[value]=(i,cases)
    assert len(t.name_adjectives)==232
    phrases[pos:pos]=extra
    t.meta['generated_modifiers']={'words':len(t.name_adjectives),'forms':len(t.name_forms),'new':len(extra)}
