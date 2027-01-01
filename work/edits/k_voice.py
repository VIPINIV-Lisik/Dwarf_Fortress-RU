from common import W


def apply(t):
    # Some DF 53.18 subsystems render complete English lines before the
    # grammar hook runs. Keep direct lookups in step with the phrase table.
    manual={}
    for path in sorted((W/'edits/voice').glob('*.tsv')):
        for line in path.read_text('utf8').splitlines():
            key,ru=line.split('\t')
            assert key not in manual and key in t.tkeys and ru.strip()
            manual[key]=ru
    for key,rs in t.tkeys.items():
        if key in manual:
            t.term(key,t.replies.get(key,manual[key]),'existing')
            continue
        if key[-1:] not in ('.','?','!') or not key[0:1].isupper() or '{' in key:
            continue
        if len(set(r[2] for r in rs))!=1 or '{' in rs[0][2]:
            continue
        if not (key in t.data['exe_dict'] or key in t.data['dictionary']):
            continue
        t.term(key,rs[0][2],'existing')
    t.lines("""So easily broken...|До чего же мы хрупки...
Begone fear!|Прочь, страх!
I have improved my fighting.|Я лучше дерусь.
""",'existing')
    t.pattern('I have improved my {X@skill}.','Навык «{X}» у меня вырос.')
    t.pattern('I have improved my {X}.','Навык «{X}» у меня вырос.')
    t.pattern('Our time in {X} is so brief...','Как мало времени нам отведено в мире «{X}»...')
    t.meta['voice_dialogue']=len(manual)
