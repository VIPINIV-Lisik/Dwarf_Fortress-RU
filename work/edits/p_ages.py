import re
from pathlib import Path

from common import rows


def apply(t):
    t.exe_rows("""
16799 Эпоха цивилизации
Эпоха пустоты
16802 Эпоха смерти
Эпоха сказок
Эпоха героев
Эпоха легенд
Эпоха сумерек
Эпоха единовластия
Эпоха мифов
16810 Двух сил
Эпоха троевластия
19418 Завершается создание произведений искусства... (
Подбирается обмундирование... (
Завершается обустройство поселений... (
19422 Определяются области добра и зла...
Размещаются пещеры... (
Начинается предыстория мира...
Подбираются материалы для цивилизаций... (
19526 Прервать создание мира?
Образуются озёра
и залежи минералов...
Землю покрывает растительность...
Проверяется рельеф...
19532 Формируется рельеф...
Устанавливается температура...
Реки прокладывают русла...
Возникают подземные цивилизации...
Заселяются пещеры...
Расселяются прочие чудовища...
Расселяются исполинские чудовища...
Мир заселяют дикие животные...
Составляются легенды...
Предыстория мира завершена.
Расселяются цивилизации... (
""")
    # These are printed around a variable number. Avoid a space before
    # the closing parenthesis and keep the original integer unchanged.
    t.term(' events total):',')','existing')
    t.term('An abridged chronicle (','Краткая летопись (всего событий — ','existing')
    base=rows('exe_dict')
    for index in [*range(16798,16809),16811]:
        en,prior=base[index]
        ru=t.data['exe_dict'][en][0][1]
        for name in dict.fromkeys((en.lower(),prior.lower(),ru.lower())):
            t.domain('ages',name,ru)
    # Worlds generated in English can name a single power in English.
    # Derive the singular and plural from the paired vanilla creature IDs.
    path=Path('data/vanilla/vanilla_creatures/objects/creature_standard.txt')
    keys=re.compile(r'\[CREATURE:([^\]]+)\]([\s\S]+?)(?=\[CREATURE:|$)')
    def creatures(text):
        return {key: re.search(r'\[NAME:([^\]]+)\]',body)[1].split(':')[:2]
                for key,body in keys.findall(text)
                if '[MEGABEAST]' in body or '[SEMIMEGABEAST]' in body}
    en=creatures((t.original/path).read_bytes().decode('cp437'))
    ru=creatures(t.text(path))
    assert en.keys()==ru.keys() and len(en)==8
    for key in en:
        for first,second in zip(en[key],ru[key]):
            t.domain('era_beast',first.lower(),second.lower())
    biomes={'swamp':'болотный','forest':'лесной','desert':'пустынный','tundra':'тундровый',
            'savanna':'титан саванны','glacier':'ледниковый','plains':'равнинный','mountain':'горный',
            'marsh':'титан топей','grassland':'степной','hills':'титан холмов','ocean':'океанский'}
    for name,ru in biomes.items():
        t.domain('era_beast',name+' titan',ru if ru.startswith('титан ') else ru+' титан')
