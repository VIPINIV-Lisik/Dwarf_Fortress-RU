"""Case tables for plants, harvested parts and fruit in the Russian raws."""
from common import to_tsv


def write_cases(t, forms):
    # C is used by the native phrase engine and G.inflect. The name
    # generator also reads W. Change its nouns only for an exact match.
    table=t.tables['phrases']
    missing=set(forms)
    for row in table:
        if row[0]=='C':
            key=row[1]
            missing.discard(key)
            start=1
        elif row[:2]==['W','n'] and row[2]==row[3]:
            key=row[2]
            start=3
        else:
            continue
        if key in forms:
            for j,value in enumerate(forms[key],start):
                t.change(row,j,value,row[0],key)
    insert=max(i for i,row in enumerate(table) if row[0]=='C')+1
    extra=[]
    for key in sorted(missing):
        extra.append(['C',*forms[key]])
        t.changes.append((t.mark,'C',key,'',' / '.join(forms[key][1:])))
    table[insert:insert]=extra

    # Keep the Lua fallback vocabulary in sync when it contains the same
    # noun. In particular цветки and цветы are separate paradigms.
    path='df-ru/adaptation/nouns.tsv'
    nouns=[line.split('\t') for line in t.extra[path].splitlines()]
    for row in nouns:
        if row[0] in forms:
            for j,value in enumerate(forms[row[0]]):
                t.change(row,j,value,'nouns',row[0])
    t.extra[path]=to_tsv(nouns)


def plant_cases(t):
    forms={}
    def add(words):
        assert len(words)==6 and words[0] not in forms,words
        forms[words[0]]=words

    # Use the actual plant names. "Листы" is still correct for sheets of
    # paper, but a tree's foliage takes "листья" in both direct cases.
    parts=set()
    for row in t.dprep:
        if row[:2]==['D','harvest'] and row[2].startswith('PLANT_GROWTH/'):
            parts.add(row[3])
    heads=[
        'листья листьев листьям листья листьями листьях',
        'цветки цветков цветкам цветки цветками цветках',
        'плоды плодов плодам плоды плодами плодах',
    ]
    for line in heads:
        values=line.split()
        if values[0]=='цветки':
            add(values)
        for name in sorted(parts):
            if name.startswith(values[0]+' '):
                suffix=name[len(values[0]):]
                add([v+suffix for v in values])
    add(['чешуйчатые листья кедра','чешуйчатых листьев кедра',
         'чешуйчатым листьям кедра','чешуйчатые листья кедра',
         'чешуйчатыми листьями кедра','чешуйчатых листьях кедра'])

    # Restore the inanimate accusative. Some earlier paradigms were based
    # on a person's surname or on an animate noun with the same ending.
    direct=set('''тефф свинорой литопс литопсы бухарник дуриан макадамии
клинотрав щепоколючник щепоколючники башнешляпник башнешляпники
чёрношляпник чёрношляпники глубиношляпник глубиношляпники
гоблиношляпник гоблиношляпники грибодрев хмуророги высокодрев
какао-боб какао-бобы'''.split()) | {'конский боб','конские бобы'}
    for row in t.tables['phrases']:
        if row[0]=='C' and row[1] in direct:
            add([*row[1:4],row[1],*row[5:]])
    assert direct<=forms.keys(),direct-forms.keys()

    for name in ('канихуа','помело','личи'):
        add([name]*6)
    for row in """
фенестрария фенестрарии фенестрарии фенестрарию фенестрарией фенестрарии
фенестрарии фенестрарий фенестрариям фенестрарии фенестрариями фенестрариях
меч-трава меч-травы меч-траве меч-траву меч-травой меч-траве
абаки абак абакам абаки абаками абаках
карамболы карамбол карамболам карамболы карамболами карамболах
дурианы дурианов дурианам дурианы дурианами дурианах
кумкваты кумкватов кумкватам кумкваты кумкватами кумкватах
сливы слив сливам сливы сливами сливах
жёлуди желудей желудям жёлуди желудями желудях
толстошлемник толстошлемника толстошлемнику толстошлемник толстошлемником толстошлемнике
клинотравы клинотравов клинотравам клинотравы клинотравами клинотравах
мангры мангров манграм мангры манграми манграх
капок капока капоку капок капоком капоке
капоки капоков капокам капоки капоками капоках
ивы ив ивам ивы ивами ивах
грибодревы грибодревов грибодревам грибодревы грибодревами грибодревах
высокодревы высокодревов высокодревам высокодревы высокодревами высокодревах
какао-деревья какао-деревьев какао-деревьям какао-деревья какао-деревьями какао-деревьях
каперсы каперсов каперсам каперсы каперсами каперсах
бананы бананов бананам бананы бананами бананах
кешью-яблоки кешью-яблок кешью-яблокам кешью-яблоки кешью-яблоками кешью-яблоках
оливки оливок оливкам оливки оливками оливках
гранаты гранатов гранатам гранаты гранатами гранатах
кокосы кокосов кокосам кокосы кокосами кокосах
горькие дыни|горьких дынь|горьким дыням|горькие дыни|горькими дынями|горьких дынях
малый ямс|малого ямса|малому ямсу|малый ямс|малым ямсом|малом ямсе
белые ямсы|белых ямсов|белым ямсам|белые ямсы|белыми ямсами|белых ямсах
кобольдова луковица|кобольдовой луковицы|кобольдовой луковице|кобольдову луковицу|кобольдовой луковицей|кобольдовой луковице
кобольдовы луковицы|кобольдовых луковиц|кобольдовым луковицам|кобольдовы луковицы|кобольдовыми луковицами|кобольдовых луковицах
""".strip().splitlines():
        add(row.split('|') if '|' in row else row.split())
    return forms


def apply(t):
    forms=plant_cases(t)
    write_cases(t,forms)
    t.meta['botanical_cases']=len(forms)
