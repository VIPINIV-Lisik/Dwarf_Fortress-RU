from common import load_terms, term_rows


def apply(t):
    count=0
    # A name without its byname can be declined in nearby speech.
    for en, ru in load_terms('nearby-remarks.tsv').items():
        assert en in t.tkeys,en
        t.pattern(en,ru)
        if '{' not in en:
            t.term(en,ru,'existing')
        count+=1
    # Neither the speaker nor the relationship tells us the partner's sex.
    # The same roles occur in remarks about a burial and a haunting.
    relatives={'qmy':{'my spouse','my lover','my animal training partner'},
               'ghost':{'the ghost of my spouse','the ghost of my lover',
                        'the ghost of my animal training partner'}}
    for row in t.tables['phrases']+t.dprep:
        if row[0]=='D' and row[2] in relatives.get(row[1],()):
            text=t.value(row[2])  # terms/relations.tsv, loaded by d_relations
            assert text,row[2]
            t.change(row,3,text,'D/'+row[1],row[2])
    t.pattern('I was possessed by {H@ghost}.','В меня вселился {H}.')
    count+=1
    for who, obj, partner, attacked in term_rows('relative-remarks.tsv', 4):
        prep='со' if who=='animal training partner' else 'с'
        if ',' in partner:
            partner+=','
        if ',' in obj:
            obj+=','
        t.pattern(f'I am together with my {who}.',f'Мы {prep} {partner} вместе.')
        t.pattern(f'I am reunited with my {who}.',f'Мы {prep} {partner} снова вместе.')
        t.pattern(f'My {who} was expelled.',obj[0].upper()+obj[1:]+' изгнали.')
        t.pattern(f'I was attacked by my own dead {who}.',f'На меня {attacked}.')
        count+=4
    for key,ru in [('burial','Кому-то обеспечены похороны лучше, чем мне.'),
                   ('dining','У кого-то столовая лучше моей.'),
                   ('sleeping','У кого-то спальня лучше моей.'),
                   ('office','У кого-то кабинет лучше моего.')]:
        t.pattern(f'Somebody has better {key} arrangements than I do.',ru)
        count+=1
    t.term('I played make believe.', 'Как здорово было поиграть понарошку!', 'existing')
    t.term('Some children begin playing make believe.','Несколько детей начинают играть понарошку.','ui')
    t.meta['spoken_reactions']=count
