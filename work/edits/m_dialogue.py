from common import W, load_terms, term_rows


def apply(t):
    opts={}
    def add(key,v):
        assert key not in opts and key in t.data['dictionary'],key
        opts[key]=v
    natural = load_terms('emotion-absence.tsv')

    def absence(en,gen):
        add('Acknowledge lack of '+en,'Признать, что '+natural.pop(en,'не испытываете '+gen))
    for r in (W/'edits/dialogue_emotions.tsv').read_text('utf8').splitlines():
        if not r:
            continue
        en,regular,large,gen,small=r.split('\t')
        # The installed English menu contains two typos. Preserve the actual keys.
        add('State feelings of '+('embarassment' if en=='embarrassment' else en),regular)
        add('State feelings of great '+('flee' if en=='glee' else en),large)
        add('State minor feeling of '+en,small)
        absence(en,gen)
    for en, g, small, large, ins in term_rows('emotion-forms.tsv', 5):
        absence(en,g)
        add('Verbally struggle against '+en,'Попытаться выразить словами '+small)
        if en!='rage':
            add('Verbally struggle against great '+en,'Попытаться выразить словами '+large)
        if en not in ('pessimism','doubt'):
            add('Fail the struggle against great '+en,'Не справиться '+ins)
        if en!='doubt':
            add('Dismiss minor feeling of '+en,'Отогнать '+small)
    for en,ru in [('a thrill','трепета'),('being shaken','душевного потрясения'),('defeat','чувства поражения'),('existential crisis','экзистенциального кризиса'),('expectancy','предвкушения'),('rapture','упоения')]:
        absence(en,ru)
    if natural:
        raise ValueError(f'emotion-absence.tsv: unused emotions {sorted(natural)}')
    for key, value in load_terms('emotion-replies.tsv').items():
        add(key, value)
    for key,v in opts.items():
        t.term(key,v,'existing')
    t.meta['emotion_options']=len(opts)

