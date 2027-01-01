"""Use the same action text for native prompts, the HUD and the adventure journal."""
from common import load_terms, to_tsv


def opening_fragments(t):
    # Reports reuse L24732-61 as individual sentences, sometimes with
    # only one of the two parts of the rescue request already in Russian.
    def add(source, target):
        t.domain('adventure_intro', ' '.join(source.split()), ' '.join(target.split()))

    def native(key):
        value = t.value(key, 'exe_dict')
        assert value, key
        return value

    for key in (
        '  Perhaps some of your friends here can remind you.',
        '  Perhaps some of the people here will be worth talking to before you continue on your way.',
        '  Perhaps some of your friends here have ideas.',
        'Your most trusted local companions are meeting you here today.',
        'Your most trusted companions have made the journey to meet you here today.',
        'Your wanderings have brought you to this place after a long journey.',
        'Just reunited after a long journey, you are together with your companions again.  ',
        '  Let the party venture forth!',
        "In the rush of excitement, you've forgotten where you were going to go.",
        'After a long journey, you are here to meet your most trusted companion.',
        'Your most trusted companion has made the journey to meet you here today.',
        ' is from here and might have some local information.',
        ' will have no mercy.  There is little time -- you must flee.  Perhaps your family and friends can be convinced to leave.',
    ):
        add(key, native(key))
    phrase = "You've finally got your equipment together, such as it is.  Now it's time for action and adventure!  "
    add(phrase, native(phrase))
    add('В порыве азарта вы забыли, куда вы хотели отправиться.',
        native("In the rush of excitement, you've forgotten where you were going to go."))
    rescue = '  A foolhardy soul might try to rescue the '
    for child, verb in (('child','has'), ('children','have')):
        end = f'{child} that {verb} been kidnapped.'
        result = native(rescue) + native(end)
        for start in (rescue, native(rescue), 'Если хватит отваги, попробуйте спасти '):
            add(start + end, result)
            add(start + 'kidnapped ' + child + '.', result)
        add(rescue + native(end), result)


def divine_guidance(t):
    # Some adventure reports use two language layers around a generated
    # name or state. Store only fixed fragments, never the substituted text.
    parts = load_terms('divine-quests.tsv')
    ice = '  Remember that ice and snow can be heated by a campfire.'
    parts = {**parts, ice: t.value(ice, 'exe_dict')}
    starts = ('"You are close.', 'in need of ', 'in a state', '  But my chosen, ',
              '!  See to yourself ', 'The journey is long. ', ', rather than walking ',
              "Why wasn't ", ', a jealous deity,')
    for key, text in parts.items():
        quoted = key.startswith('"') and key.endswith('"')
        if quoted or key == ice or key.startswith(starts):
            t.domain('adventure_guidance', ' '.join(key.split()), ' '.join(text.split()))


def apply(t):
    # DF uses the trailing space for the quality of an imprint (L24808-21).
    # In particular, "light" without a space can still mean illumination.
    for raw,ru in (('shallow','неглубокий'), ('light','лёгкий'),
                   ('faint','едва заметный'), ('vague','нечёткий')):
        t.term(raw+' ',ru+' ','exe')
    # Shrine to a deity and the name of a shrine have different titles.
    t.term('a shrine','святилище','existing')
    t.term('Shrine of ','Святилище — ','existing')
    t.term('Shrine to ','Святилище божества по имени ','existing')
    t.term('Site government','Власти поселения','existing')
    t.term('People','Личности','existing')
    t.term('The abduction of ','Похищение — ','existing')
    t.term('Your abduction','Ваше похищение','existing')
    # X569–570 and X573–574. A possessive ending touches the name in
    # English. Its Russian replacement needs a space before the verb.
    t.term('Your possession of ','У вас есть ','existing')
    t.term("'s possession of ",' владеет ','existing')
    t.term('Your lack of possession of ','У вас нет ','existing')
    t.term("'s lack of possession of ",' не владеет ','existing')
    t.term(' is rumored to be in ',', по слухам, находится в ','existing')
    # X13368 is the coloured task entry for the expulsion order
    # (X579, X8127–8128). Its target follows the final space.
    t.term('[C:2:0:1]You have been ordered to drive ','[C:2:0:1]Вам поручено прогнать ','existing')
    t.term('Centered on location','В центре','existing')
    t.term(': Toggle line',' Показать путь','existing')
    path='df-ru/adaptation/reports.tsv'
    # Existing reports and the character HUD use different hooks. An English
    # parent text is present even when DF has translated the rendered line.
    static=dict(row.split('\t',1) for row in t.extra[path].splitlines() if row)
    for key, ru in load_terms('adventure-reports.tsv').items():
        assert key in t.data['exe_dict'], key
        t.term(key,ru,'existing')
        if key in static:
            assert static[key]==ru,key
        static[key]=ru
    t.extra[path]=to_tsv(static.items())
    opening_fragments(t)
    divine_guidance(t)
