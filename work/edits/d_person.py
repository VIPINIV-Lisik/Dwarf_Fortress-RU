import collections
import re

from common import load_terms, rows


def genders(m):
    other = {
        'покрыт': ('покрыта', 'покрыто'),
        'был': ('была', 'было'),
        'был бы': ('была бы', 'было бы'),
        'долговязым': ('долговязой', 'долговязым'),
        'высок': ('высока', 'высоко'),
        'слаб': ('слаба', 'слабо'),
        'выглядит': ('выглядит', 'выглядит'),
        'сложен': ('сложена', 'сложено'),
        'мог': ('могла', 'могло'),
        'стал': ('стала', 'стало'),
        'мускулист': ('мускулиста', 'мускулисто'),
        'должен': ('должна', 'должно'),
        'рождён': ('рождена', 'рождено'),
        'похож': ('похожа', 'похоже'),
        'окружен': ('окружена', 'окружено'),
        'нагружен': ('нагружена', 'нагружено'),
        'обладает': ('обладает', 'обладает'),
        'его': ('её', 'его'),
    }

    def word(m):
        w = m[0]
        if w in other:
            f, n = other[w]
            if f == w == n:
                return w
        elif w.endswith(('ый', 'ий', 'ой')) and w not in (
            'большой',
            'сухой',
            'такой',
            'другой',
            'небольшой',
            'своей',
            'слабой',
            'маленькой',
            'огромной',
            'длиной',
            'толщиной',
            'массой',
            'силой',
            'горой',
            'шириной',
            'шей',
            'мышечной',
            'тяжёлой',
            'долговязой',
            'худой',
            'довольно',
            'худощавой',
            'невероятной',
            'подкожной',
            'тонкой',
            'мускулистой',
            'сильной',
            'высокой',
            'покрытой',
        ):
            h = w[:-2]
            if w.endswith('ий') and h.endswith(('ж', 'ч', 'ш', 'щ')):
                f, n = h + 'ая', h + 'ее'
            elif w.endswith('ий') and not h.endswith(('к', 'г', 'х')):
                f, n = h + 'яя', h + 'ее'
            elif not w.endswith('ой'):
                f, n = h + 'ая', h + 'ое'
            else:
                return w
        elif w in ('большой', 'сухой', 'небольшой', 'худой', 'такой', 'тощой'):
            f, n = w[:-2] + 'ая', w[:-2] + 'ое'
        else:
            return w
        return '{' + w + '|' + f + '|' + n + '}'

    return re.sub(r'[а-яё]+', word, m)


def apply(t):
    t.domain('conflict','{p} is conflicted by this part of себя','эта черта вызывает у {p:gen_n} противоречивые чувства')
    t.domain('conflict','{p} is conflicted by this part of {refl}','эта черта вызывает у {p:gen_n} противоречивые чувства')
    for r in t.tables['phrases']:
        if r[0]!='D':
            continue
        group,src,ru=r[1:]
        if group in ('facet','value','conflict','circ','mact','reason') and '{refl}' in src:
            t.domain(group,src.replace('{refl}','себя'),ru)
        if 'from {obj}' in src:
            t.domain(group,src.replace('from {obj}','from себя'),ru)
        if group=='chin' and src.startswith('has a prominent'):
            t.domain(group,src.replace('a prominent','a jutting'),ru.replace('выдающийся','выступающий'))
    bodies={
        'indefatigable':'не знает усталости','absolutely inexhaustible':'совсем не устаёт',
        'amazingly agile':'удивительно {ловок|ловка|ловко}','extremely agile':'чрезвычайно {ловок|ловка|ловко}',
        'incredibly tough':'невероятно {вынослив|вынослива|выносливо}','basically unbreakable':'почти {неуязвим|неуязвима|неуязвимо}',
        'incredibly quick to heal':'удивительно быстро оправляется от ран',
        'possessed of amazing recuperative powers':'обладает поразительной способностью восстанавливать силы',
        'virtually never sick':'практически никогда не болеет',
    }
    for k,v in bodies.items():
        t.domain('body',k,v)
    for act in ('is','are'):
        for ar in ('{Q@app} {R@app_post}', '{R@app_post} {Q@app}', '{Q@app} {R@app}', '{R@app_post} {Q@app} {C}', '{Q@app} {R@app_post} {C}', '{Q@app} {C}', '{R@app_post} {C}'):
            out=''
            if '{Q@app}' in ar:
                out+='{Q} '
            if '{R@app}' in ar:
                out+='{R} '
            if '{C}' in ar:
                out+='{C:@B} '
            out+='{B}'
            if '{R@app_post}' in ar:
                out+=' {R}'
            t.pattern('{Pos} '+ar+' {B@bp} '+act+' {M@app}.','{Pos} '+out+' {M}.')
            if act=='are':
                t.pattern('{Pos} '+ar+' {B@bp} {H@app_have}.','{Pos} '+out+' {H}.')
    t.pattern('{P} {H@has}, and {p} {K@chin} chin.','У {p:gen_n} {H} и {K} подбородок.')
    t.pattern('{P} {H@has}, and {p} {I@has}.','У {p:gen_n} {H} и {I}.')
    t.pattern('{P} {H@buildru}.','{P} {H}.')
    t.pattern('{P} is not distracted {W@needcause}.','{P} сохраняет сосредоточенность {W}.',front=False)
    # DF can substitute a whole physique clause while the pronoun is still
    # English. Preserve the old Russian keys as well as the current labels.
    originals={k:v for k,v in rows('exe_dict')[11175:11629] if k!='body part'}
    counts=collections.Counter(originals.values())
    forms={ru:genders(ru) for ru in originals.values()}
    for key,text in load_terms('physique.tsv').items():
        old=originals[key]
        label=re.sub(r'\{([^{}|]+)\|[^{}|]+\|[^{}|]+\}', r'\1', text)
        if '{' in label or '}' in label:
            raise ValueError(f'Invalid gender forms for {key!r}')
        # A few earlier labels collapsed multiple distinct English clauses.
        # With no surviving distinction, retain their earlier agreement.
        if counts[old]==1:
            forms[old]=text
        if label in forms and forms[label]!=text:
            raise ValueError(f'Conflicting physique label: {label!r}')
        forms[label]=text
        t.term(key,label,'existing')
    for label,text in forms.items():
        t.domain('buildru',label,text)
    t.domain('pref','crystal glass','хрусталь')
    t.domain('pref','clear glass','прозрачное стекло')
    t.domain('pref','green glass','зелёное стекло')
    t.domain('pref','rock crystal','горный хрусталь')
    t.domain('pref','raw crystal glass','необработанный хрусталь')

