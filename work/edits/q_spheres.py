from common import W


def apply(t):
    # The English strings "hunting" and "war" are also modifiers of
    # equipment and trained animals. Never change those global adjectives.
    table=[r.split('\t') for r in (W/'edits/spheres.tsv').read_text('utf8').splitlines()]
    assert len(table)==130
    aliases={}
    for en,src,nom,ins in table:
        assert t.data['dictionary'][en][0][1]==src,(en,src)
        keys=[en,nom]
        # Older saves used this longer label. «Сумерки» belongs to twilight.
        if en=='dusk':
            keys.append('вечерние сумерки')
        else:
            keys.append(src)
        if en=='war':
            keys.append('боевой')
        if en=='hunting':
            keys.append('охотничий')
        for k in keys:
            assert k and aliases.get(k,(nom,ins))==(nom,ins)
            aliases[k]=(nom,ins)
    for k,(nom,ins) in aliases.items():
        t.domain('sph_n',k,nom)
        t.domain('sph_i',k,ins)
    # The game expands each element of a list separately. Keep the original
    # target and its links. Word order and inflections follow in Legends.
    first=len(t.tprep)
    for en,ru in [('was most often depicted as','чаще всего предстаёт на изображениях в облике'),
                  ('most often takes the form of','чаще всего принимает облик')]:
        for sex,gender in [('male ',' мужского пола'),('female ',' женского пола'),('','')]:
            for tense,verb in [('is','связывают'),('was','связывали')]:
                t.pattern('{A} '+en+' a '+sex+'{X} and '+tense+' associated with {B@sph*}.',
                          '{A} '+ru+' {X:gen}'+gender+'. Этот образ '+verb+' с {B}.',promote=True)
    t.tprep[:]=t.tprep[first:]+t.tprep[:first]
    for tense,verb in [('is','связывают'),('was','связывали')]:
        t.pattern('{A} '+tense+' associated with {B@sph*}.','Имя «{A}» '+verb+' с {B}.')
    t.pattern('It was the only one of its kind.','Другого такого существа не было.')
    t.meta['spheres']={'concepts':len(table),'aliases':len(aliases)}
