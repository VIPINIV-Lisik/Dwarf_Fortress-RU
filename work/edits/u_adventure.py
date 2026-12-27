"""Adventure actions, body agreement and thoughts with an optional possessive."""
import re
from common import BASE


def gloss_labels(labels,glosses,gender):
    """BODYGLOSS replaces just the noun. Inflect a retained side or ordinal too."""
    def adjective(word,g):
        if g=='f':return word
        if word=='третья':return {'m':'третий','n':'третье','p':'третьи'}[g]
        if g=='m' and word in ('вторая','шестая','седьмая','восьмая'):return word[:-2]+'ой'
        endings={'ая':{'m':'ый','n':'ое','p':'ые'},'яя':{'m':'ий','n':'ее','p':'ие'}}
        return word[:-2]+endings[word[-2:]][g]
    for source,one,plural,many in sorted(glosses):
        for bp,bps in labels.items():
            if not bp.endswith(' '+source):continue
            assert bps.endswith(' '+plural),(bp,bps)
            g=gender[one][2]
            side=bp[:-len(source)].split()
            corrected=' '.join([*(adjective(w,g) for w in side),one])
            yield bp[:-len(source)]+one,corrected,g
            yield corrected,corrected,g
            words=bps[:-len(plural)]+many
            yield words,words,'p'


def anatomy(t):
    # The game emits both BP names verbatim. This includes plurals (e.g.
    # false ribs), even in sentences with an English singular predicate.
    labels={}
    glosses=set()
    for file in sorted((BASE/'data/vanilla/vanilla_bodies/objects').glob('body*.txt')):
        raw=t.text(file.relative_to(BASE).as_posix())
        glosses.update(re.findall(r'\[BODYGLOSS:[^]:]+:([^]:]+):([^]:]+):([^]:]+):([^]:]+)\]',raw))
        for one,many in re.findall(r'\[BP:[^]:]+:([^]:]+):([^]:]+)\]',raw):
            assert one not in labels or labels[one]==many
            labels[one]=many
    assert len(labels)>=319
    rows=t.tables['phrases']
    seen={r[2] for r in rows+t.dprep if r[:2]==['D','bp']}
    gender={r[1]:r for r in rows if r[0]=='N'}
    add=[]
    for name in sorted(set(labels).union(labels.values())):
        if name not in seen:
            t.domain('bp',name,name)
        if name not in labels or labels[name]==name:
            g='p'
        elif name.endswith((' нога','булава щупальца')):
            g='f'
        elif name in ('верх тела','низ тела') or name.endswith(('палец ноги','коренной зуб','отдел позвоночника')):
            g='m'
        else:
            assert name in gender and gender[name][2]!='p',name
            continue
        if name in gender:
            t.change(gender[name],2,g,'N',name)
        else:
            add.append(['N',name,g])
            t.changes.append((t.mark,'N',name,'',g))
    # A bear's "левая лапа" and a horse's "левая копыто" do not occur
    # verbatim in BP. DF builds them from "левая ступня" and a caste gloss.
    seen.update(labels)
    seen.update(labels.values())
    gender.update({r[1]:r for r in add})
    for source,target,g in gloss_labels(labels,glosses,gender):
        if source not in seen:
            t.domain('bp',source,target)
            seen.add(source)
        if source in gender:
            assert gender[source][2]==g,(source,gender[source],g)
        else:
            row=['N',source,g]
            add.append(row)
            gender[source]=row
            t.changes.append((t.mark,'N',source,'',g))
    j=next(i for i,row in enumerate(rows) if row[0]=='N')
    rows[j:j]=add
    t.meta['body_labels']=len(labels)


def apply(t):
    anatomy(t)
    # Keep these precise. The existing circumstance dictionary also handles
    # memories and other thoughts with a possessive pronoun.
    for verb,past in [('feels',False),('felt',True),('is',False),('was',True)]:
        domain='emo_feels' if verb in ('feels','felt') else 'emo_is'
        lead={'feels':'чувствует ','felt':'{чувствовал|чувствовала|чувствовало} ',
              'is':'','was':'{был|была|было} '}[verb]
        for kind,suffix in [('improving',', повысив навык «{X}».'),
                            ('mastering',', в совершенстве освоив навык «{X}».')]:
            key='{P} '+verb+' [C:*]%s [C:*]upon '+kind+' {X@skill}.'
            happy='ростом навыка' if kind=='improving' else 'овладением навыком'
            t.pattern(key%'satisfied','{P} '+('{был|была|было} ' if past else '')+
                      '[C:*]{доволен|довольна|довольно} [C:*]'+happy+' «{X}».')
            t.pattern(key%('{E@'+domain+'}'),'{P} '+lead+'[C:*]{E}[C:*]'+suffix)
    # Bare "square" also describes geometry. Disambiguate on the two attack
    # screens and keep the original short prefix until the label is composed.
    t.lines("""
very square|почти идеальный удар
direct hit|прямое попадание
fairly solid|довольно плотный
can't land squarely|только наискось
can't quite connect|неполный контакт
can only graze|только вскользь
Charge attack: move toward your opponent|Атака с разбега. Вы движетесь к противнику
Quick attack: faster to strike and recover, but not powerful|Быстрая атака. Удар слабее, зато вы быстрее восстановитесь
Precise attack: very slow to strike, improved accuracy|Точная атака. Очень медленный удар с повышенной точностью
Heavy attack: slower to strike and recover, but hits harder|Мощная атака. Удар сильнее, но замах и восстановление дольше
Wild attack: fast strike, slow recovery, hard but unbalancing/inaccurate|Яростная атака. Быстро и сильно, но неточно. Трудно удержать равновесие
Multi-attack: choose another simultaneous action afterward|Серия атак. Выберите ещё одно одновременное действие
What do you want to aim for?|Куда нанести удар?
""",'existing')
