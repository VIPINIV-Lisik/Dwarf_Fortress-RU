import collections
import re

from common import W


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
        if r[0]!='D' or r[1] not in tables:
            continue
        family,key=r[1:3]
        if key not in tables[family]:
            continue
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
    # These standalone fragments also occur after an already translated
    # prefix. Reuse the wording without the preceding comma or space.
    fragments={
        'receiving water','bringing up job scarcity in a meeting',
        'being unable to find somebody to complain to about job scarcity',
    }
    # X20312-45 also supplies the unmet need by itself, after the colour
    # change. Only one of the two durations exists for each need in X.
    fragments.update(key for key in circumstances
                     if key.endswith((' for too long',' for so long'))
                     and key in t.data['exe_dict'] and '{' not in key)
    # The deity and duration are separate here. Do not copy {X} into X20322.
    t.term('being unable to pray','из-за того, что не удавалось помолиться','existing')
    for r in t.tables['phrases']+t.dprep:
        if r[:2]==['D','emo_feels'] and r[2] in experiences:
            t.domain('experience',r[2],r[3])
            found.add(r[2])
        elif r[:3]==['D','circ','talking with a friend']:
            t.change(r,3,' во время разговора с другом','D/circ',r[2])
        elif r[:2]==['D','circ'] and r[2] in fragments:
            t.term(r[2],r[3].lstrip(', '),'existing')
    assert found==experiences
    # These thoughts need a verb with its own complement. Keep the two
    # colour changes around the emotion and take gender from the resident.
    def thoughts(present, previous, entries):
        for feeling, cause, now, past, detail in entries:
            for verb, wording in ((present,now),(previous,past)):
                t.pattern('{P} '+verb+' [C:*]'+feeling+' [C:*]'+cause+'.',
                          '{P} [C:*]'+wording+'[C:*]'+detail+'.')

    thoughts('is','was',(
        ('proud', 'at work', 'гордится', '{гордился|гордилась|гордилось}', ' своей работой'),
        ('proud', 'to be elected', 'гордится', '{гордился|гордилась|гордилось}',
         ' тем, что {его|её|его} избрали'),
        ('proud', 'after entering the nobility', 'гордится', '{гордился|гордилась|гордилось}',
         ' тем, что {вошёл|вошла|вошло} в число знати'),
        ('relieved', 'after being able to rest and recuperate', 'испытывает облегчение',
         '{испытал|испытала|испытало} облегчение', ', отдохнув и набравшись сил'),
        ('worried', 'when hungry', 'тревожится', '{тревожился|тревожилась|тревожилось}',
         ' из-за голода'),
        ('uneasy', 'when thirsty', 'испытывает беспокойство',
         '{испытывал|испытывала|испытывало} беспокойство', ' из-за жажды'),
        ('disgusted', 'eating the same old food', 'с отвращением ест',
         'с отвращением {ел|ела|ело}', ' одно и то же изо дня в день'),
        ('disgusted', 'after eating rotten food', 'испытывает отвращение',
         '{испытал|испытала|испытало} отвращение', ', съев испорченную еду'),
        ('disgusted', 'drinking nasty water', 'с отвращением пьёт',
         'с отвращением {пил|пила|пило}', ' мерзкую воду'),
        ('ashamed', 'to have no shirt', 'стыдится', '{стыдился|стыдилась|стыдилось}',
         ' того, что у {него|неё|него} нет рубахи'),
        ('ashamed', 'after being evicted', 'испытывает стыд',
         '{испытал|испытала|испытало} стыд', ' из-за выселения'),
        ('ashamed', 'after being confined', 'испытывает стыд',
         '{испытал|испытала|испытало} стыд', ', оказавшись взаперти'),
        ('ashamed', 'having to conduct an official meeting in a dining room',
         'стыдится', '{стыдился|стыдилась|стыдилось}',
         ' того, что пришлось провести официальную встречу в столовой'),
        ('angry', 'having to conduct an official meeting in a bedroom',
         'злится', '{злился|злилась|злилось}',
         ' из-за того, что пришлось провести официальную встречу в спальне'),
        ('delighted', 'to be re-elected', 'в восторге', '{был|была|было} в восторге',
         ' от того, что {его|её|его} переизбрали'),
        ('angry', 'during long patrol duty', 'злится', '{злился|злилась|злилось}',
         ' во время долгого дозора'),
    ))
    thoughts('feels','felt',(
        ('sad', 'after losing a pet', 'грустит', '{грустил|грустила|грустило}',
         ' из-за потери питомца'),
        ('miserable', 'when utterly sleep-deprived', 'страдает',
         '{страдал|страдала|страдало}', ' от сильного недосыпа'),
        ('gratitude', 'after receiving food', '{благодарен|благодарна|благодарно}',
         '{был благодарен|была благодарна|было благодарно}', ' за полученную еду'),
        ('gratitude', 'after receiving water', '{благодарен|благодарна|благодарно}',
         '{был благодарен|была благодарна|было благодарно}', ' за полученную воду'),
        ('satisfied', 'after giving somebody food', '{доволен|довольна|довольно}',
         '{был доволен|была довольна|было довольно}', ' тем, что {дал|дала|дало} кому-то еды'),
        ('satisfied', 'after giving somebody water', '{доволен|довольна|довольно}',
         '{был доволен|была довольна|было довольно}', ' тем, что {дал|дала|дало} кому-то воды'),
    ))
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
