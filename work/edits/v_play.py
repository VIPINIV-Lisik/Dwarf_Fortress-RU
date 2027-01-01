"""Short labels in the unit overview, combat status and wound list."""
import re


def apply(t):
    # These prefixes are part of a 30-cell column. DF clips long names
    # before the overlay sees them. Leave space for the name at the source.
    for key, label in [
        ('Spouse: ', 'Брак: '), ('Lover: ', 'Пара: '),
        ('Experiencing mortal fear!', 'В смертельном страхе!'),
        ('Overwhelmed by horror!', 'В ужасе!'),
        ('Mortally afraid', 'В смертельном страхе'),
        ('Tired', 'Усталость'), ('Over-exerted', 'Перенапряжение'),
        ('Exhausted', 'Изнеможение'), ('Stunned', 'Оглушение'),
        ('Sluggish', 'Вялость'), ('Drowsy', 'Сонливость'),
        # Match the coloured status labels for every sex. The lower-case
        # adjectives used in fragments of sentences have separate keys.
        ('Hungry', 'Голод'), ('Dehydrated', 'Обезвоживание'),
        ('Very drowsy', 'Сильная сонливость'),
        ('Partially paralyzed', 'Частичный паралич'),
        ('Unconscious', 'Без сознания'), ('Webbed', 'В паутине'),
        # A unit with a local bruise can still have this overall status.
        ('Healthy', 'В норме'),
        ('Injured', 'Есть ранения'), ('Seriously injured', 'Тяжёлые ранения'),
        ('[C:6:0:1]Ability to grasp lost', '[C:6:0:1]Не может удерживать предметы'),
        ('[C:6:0:1]Ability to grasp somewhat impaired', '[C:6:0:1]С трудом удерживает предметы'),
    ]:
        assert t.value(key, 'exe_dict') is not None, key
        t.term(key, label, 'existing')

    # One line per injury under the affected tissue. Nouns also work
    # after scrolling the header off the screen. Keep every colour tag.
    wounds = {
        'Motor nerve severed': 'Рассечение двигательного нерва',
        'Sensory nerve severed': 'Рассечение чувствительного нерва',
        'Major artery torn': 'Разрыв крупной артерии',
        'Heavy bleeding': 'Сильное кровотечение',
        'Butchered': 'Разделка туши', 'Gelded': 'Кастрация',
        'Spilled': 'Выпадение внутренностей',
        'Torn open': 'Надрыв', 'Torn apart': 'Полный разрыв',
        'Cut open': 'Порез', 'Cut apart': 'Полное рассечение',
        'Smashed open': 'Размозжение', 'Smashed apart': 'Полное размозжение',
        'Broken open': 'Надлом', 'Broken apart': 'Раздробление',
        'Needs setting': 'Требуется вправление',
        'Extreme pain': 'Сильнейшая боль',
        'Moderate bruising': 'Умеренный ушиб',
        'Moderate burn': 'Умеренный ожог',
        'Minor burn': 'Лёгкий ожог',
        'Moderate frost-bite': 'Умеренное обморожение',
        'Minor frost-bite': 'Лёгкое обморожение',
        'Minor blistering': 'Небольшие волдыри',
        'Moderate blistering': 'Умеренное образование волдырей',
        'Serious blistering': 'Обширные волдыри',
        'Some sluggishness': 'Лёгкая заторможенность',
        'Advanced rot': 'Сильное гниение',
        'Serious boiling': 'Сильное кипение',
        'Moderate boiling': 'Умеренное кипение',
        'Minor boiling': 'Слабое кипение',
        'Serious melting': 'Сильное плавление',
        'Serious condensation': 'Сильная конденсация',
        'Serious freezing': 'Сильное промерзание',
        'Moderate freezing': 'Умеренное промерзание',
        'Minor freezing': 'Слабое промерзание',
    }
    found = set()
    for key, old in t.tables['exe_dict']:
        match = re.fullmatch(r'(\[C:\d:0:\d\])\.([A-Za-z ()-]+)', key)
        if not match:
            continue
        tag, kind = match.groups()
        assert old.startswith(tag + '.'), (key, old)
        found.add(kind)
        label = wounds.get(kind, old[len(tag)+1:])
        t.term(key, tag + '· ' + label, 'existing')
    assert set(wounds) <= found, set(wounds)-found
    t.meta['wound_labels'] = len(found)
