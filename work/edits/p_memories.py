from common import *

def apply(t):
    # This file uses the original English phrase as its key, including
    # alternate fragments used at the beginning of a sentence.
    records=(W/'edits/memory/circ.tsv').read_text('utf8').splitlines()
    circumstances=dict(line.split('\t',1) for line in records)
    assert len(records)==len(circumstances)
    reactions={
        'accepting':'{готов|готова|готово} смириться',
        'ambivalent':'во власти противоречивых чувств',
        'amused':'{развеселён|развеселена|развеселено}',
        'bored':'в унынии от скуки',
        'contemptuous':'{полон|полна|полно} презрения',
        'disgusted':'{полон|полна|полно} отвращения',
        'disillusioned':'{разочарован|разочарована|разочаровано}',
        'eager':'{полон|полна|полно} рвения',
        'enthusiastic':'{полон|полна|полно} воодушевления',
        'exasperated':'вне себя от досады',
        'frustrated':'{раздосадован|раздосадована|раздосадовано}',
        'gleeful':'в восторге',
        'grouchy':'в дурном расположении духа',
        'mortified':'{готов провалиться|готова провалиться|готово провалиться} сквозь землю от стыда',
        'relieved':'{свободен|свободна|свободно} от тревоги',
        'shocked':'{потрясён|потрясена|потрясено}',
        'suspicious':'{полон|полна|полно} подозрений',
        'terrified':'вне себя от страха',
    }
    feelings={
        'affection':'привязанность',
        'aversion':'отторжение',
        'caring':'желание позаботиться о ком-нибудь',
        'empathy':'сопереживание',
        'ferocity':'прилив ярости',
        'fondness':'симпатию',
        'isolated':'себя {оторванным|оторванной|оторванным} от других',
        'jovial':'веселье',
        'nervous':'нервозность',
        'optimistic':'прилив оптимизма',
        'patient':'в себе достаточно терпения',
        'servile':'желание угодить',
        'unhappy':'себя {несчастным|несчастной|несчастным}',
    }
    tables={'circ':circumstances,'emo_is':reactions,'emo_feels':feelings}
    matches=collections.defaultdict(set)
    for r in t.tables['phrases']+t.dprep:
        if r[0]!='D' or r[1] not in tables:continue
        family,key=r[1:3]
        if key not in tables[family]:continue
        value=tables[family][key]
        assert sorted(re.findall(r'\{([XYZ])[:}]',r[3]))==sorted(re.findall(r'\{([XYZ])[:}]',value)),key
        t.change(r,3,value,'D/'+family,key)
        matches[family].add(key)
    for k,v in tables.items():
        assert set(v)==matches[k],(k,set(v)-matches[k])
    # These are names of emotions. Leave reflexive predicates (e.g.
    # "чувствует себя свободной") and sensations on the original path.
    experiences={
        'adoration','affection','anxious','aversion','disappointed','dislike',
        'displeasure','enjoyment','euphoric','fondness','gratitude','grim satisfaction',
        'hateful','joy','loathing','love','nostalgic','passionate','pleasure',
        'regretful','remorseful','indignant','satisfied','self-pity','sympathy',
        'tenderness','wonder','wrathful','restless','admiration',
    }
    found=set()
    for r in t.tables['phrases']+t.dprep:
        if r[:2]==['D','emo_feels'] and r[2] in experiences:
            t.domain('experience',r[2],r[3])
            found.add(r[2])
        elif r[:3]==['D','circ','talking with a friend']:
            t.change(r,3,' во время разговора с другом','D/circ',r[2])
    assert found==experiences
    for verb, ru in [('feels','испытывает'),('felt','{испытывал|испытывала|испытывало}')]:
        en='{P} '+verb+' [C:*]{E@experience} [C:*]'
        out='{P} '+ru+' [C:*]{E}'
        t.pattern(en+'remembering [C:*]{W@recall}.',out+' [C:*]при воспоминании [C:*]{W}.')
        t.pattern(en+'{W@circ}.',out+'[C:*]{W}.')
    t.meta['reviewed_memories']=sum(map(len,matches.values()))
    t.lines("""
It was raining on me.|На меня лил дождь.
I've been rained on.|Меня промочило дождём.
""",'existing')
