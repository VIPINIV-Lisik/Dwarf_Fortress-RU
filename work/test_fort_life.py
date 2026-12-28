"""Reproduce fortress messages in the real report list and its zoom popup."""
import re
import sys
from common import BUILD, W, dec, enc, read, rows
from edits.y_workshops import STRUCTURES, WORK
from screens import verify_finished, verify_overlay
from test_adventure_text import initial
import test_reports


EXAMPLES = {
    'The дварфы suspended the construction of гранит Шлюз.':
        'Дварфы приостанавливают строительство гранитного шлюза.',
    'The dwarves suspended a linkage from granite Lever to granite Floodgate.':
        'Дварфы приостанавливают подключение гранитного рычага к гранитному шлюзу.',
    'The miner suspended the construction of a marble wall.':
        'Шахтёр приостанавливает строительство мраморной стены.',
    'The dwarves suspended the construction of a green glass window.':
        'Дварфы приостанавливают строительство окна из зелёного стекла.',
    'The dwarves suspended the construction of гранит Шлюз. x4':
        'Дварфы приостанавливают строительство гранитного шлюза. х4',
    'Make rock door (10) has been completed.':
        'Выполнен заказ «Изготовить каменную дверь» (10).',
    'Урист, Stoneworker cancels Make four granite blocks: Needs 3 boulders and 2 logs.':
        'Каменотёс Урист отменяет задание «Изготовить 4 гранитных блока». Нужно 3 валуна и 2 бревна.',
    'The stray cat (Tame) has given birth to kittens.':
        'Ручная кошка без хозяина рожает котят.',
    'Урист, Farmer has given birth to a girl.':
        'Фермер Урист рожает девочку.',
    'Урист, Miner has been found dead, dehydrated.':
        'Найдена жертва жажды — шахтёр Урист.',
    "Урист, Legendary Carpenter has claimed a Carpenter's Workshop.":
        'Легендарный плотник Урист занимает плотницкую мастерскую.',
    'Урист has been appointed to the position of bookkeeper.':
        'Урист получает назначение на должность «счетовод».',
    'The fortress attracted no migrants this season.':
        'В этом сезоне в крепость не пришёл ни один переселенец.',
    'A vile force of darkness has arrived, seeking a parley!':
        'Силы тьмы у наших ворот! Они требуют переговоров!',
    'The enemy have come and are laying siege to the fortress.':
        'Враг осадил крепость!',
}
MORE = """
The dwarves suspended the construction of a wooden pressure plate.
The dwarves suspended the construction of a granite gear assembly.
The dwarves suspended the construction of камень Стена.
The dwarves suspended a linkage from гранит Рычаг to гранит Шлюз.
The dwarves suspended the construction of an iron bridge.
The dwarves suspended the construction of a screw pump.
The dwarves suspended the construction of a magma smelter.
The dwarves suspended the construction of a farmer's workshop.
The dwarves suspended the construction of a trade depot.
The dwarves suspended the construction of a carpenter's workshop.
The dwarves suspended the construction of a water wheel.
The dwarves suspended the construction of a farm plot.
The dwarves suspended the construction of a windmill.
The dwarves suspended the construction of a steel lever.
The dwarves suspended the construction of a cage trap.
The dwarf cancels Forge iron spear: Needs 2 bars of iron and 1 fuel.
The carpenter cancels Make bed: Needs 3 logs or 2 blocks in linked stockpile.
The mason cancels Construct a mason's workshop: Needs 3 boulders.
The miner cancels Construct a gear assembly: Needs 3 mechanisms.
The farmer cancels Process plants (bag): Needs 2 empty bags.
The jeweler cancels Encrust furniture with gems: Needs cut gems.
The dwarf cancels Make rock slab (engrave memorial): Needs rock.
The dwarf cancels Store squad equipment: Needs 1 pair of iron gauntlets.
The dwarf cancels Pickup equipment: Needs 2 pairs of leather gloves.
The dwarf cancels Make soap: Needs 2 units of lye.
The dwarf cancels Store item in bin: Needs 2 empty wooden bins.
The dwarf cancels Bring water to patient: Needs bucket of water.
The dwarf cancels Make cloth shirt: Needs 2 pig tail cloth.
Make four rock blocks (12) has been completed.
Forge steel battle axe (5) has been completed.
The dwarven baby has grown to become a dwarven child.
The dog has given birth to a puppy.
The cow has given birth to a calf.
The goat has given birth to kids.
The sheep has given birth to lambs.
The pig has given birth to piglets.
Урист, Miner has been elected to the position of mayor.
Урист has been appointed to the position of manager.
Урист has claimed the position of baron.
Урист has been re-elected.
Урист has been missing for a week.
Урист has ended a mandate.
Урист has begun a mysterious construction!
Урист, Woodworker has gone berserk!
Урист, Carpenter has claimed a Craftsdwarf's Workshop.
Урист and others have returned.
Урист has brought back a few rumors.
The merchants from Далёких Гор will be leaving soon.
The merchants from Далёких Гор have embarked on their journey.
The human caravan from Далёких Гор has arrived.
The annual tribute from Далёких Гор has arrived.
The temple agreement with Лунный свет has been satisfied.
The guildhall agreement with Братство кузнецов has been abandoned.
The residency petition of Урист has been ignored.
The citizenship petition of Урист has been ignored.
The army is commanded by Урист.
An ambush!  Skulking vermin!
Cavern dwellers!  Send them back to the darkness!
Your fortress is out of food!
Merchants have arrived and are unloading their goods.
"""
SAMPLES = list(EXAMPLES)+MORE.strip().splitlines()


def check():
    _, g, _, f = initial()
    assert len(SAMPLES) == len(set(SAMPLES)) == 75
    for src in SAMPLES:
        ru = f('translate_report', src)
        assert ru and not re.search('[a-zA-Z{}]', ru) and len(ru) <= 119, (src,ru)
        assert ru == EXAMPLES.get(src,ru), (src,ru,EXAMPLES.get(src))
    for source, original in [
            ('Изготовить: rock door (10) has been completed.', 'Make rock door (10) has been completed.'),
            ('Ковать steel battle axe (5) has been completed.', 'Forge steel battle axe (5) has been completed.'),
            ('Изготовить: four rock blocks (12) has been completed.', 'Make four rock blocks (12) has been completed.')]:
        assert f('translate_report',source) == f('translate_report',original)
    assert f('translate_report','The stray horse (Tame) has given birth to a foal.') == (
        'Ручная лошадь без хозяина рожает жеребёнка.')
    count = 0
    for row in STRUCTURES.strip().splitlines():
        gender,rest = row.split(' ',1)
        keys,ru = rest.split('=')
        gen = dec(g[b'inflect'](enc(ru),2))
        assert gen != ru, ru
        prefix = {'m':'гранитного','n':'гранитного','f':'гранитной','p':'гранитных'}[gender]
        for key in keys.split('|'):
            for item in ('granite '+key,'гранит '+ru.capitalize(),'granite '+ru):
                src = 'The dwarves suspended the construction of '+item+'.'
                dst = f('translate_report', src)
                assert dst == f'Дварфы приостанавливают строительство {prefix} {gen}.', (src,dst)
                count += 1
    # Compare both ways a material can reach the same report. No exception
    # for long or compound names, e.g. silver maple or raw adamantine.
    materials = 0
    for domain in ('gear_wood', 'gear_solid'):
        for raw, translated in g.d[enc(domain)].items():
            for name, ru in [('floodgate','Шлюз'), ('door','Дверь'), ('bridge','Мост'),
                             ('pressure plate','Нажимная плита')]:
                original = f'The dwarves suspended the construction of {dec(raw)} {name}.'
                mixed = f'The дварфы suspended the construction of {dec(translated)} {ru}.'
                expected = f('translate_report',original)
                assert expected == f('translate_report',mixed), (original,mixed)
                assert expected and not re.search('[a-zA-Z]|объекта «', expected) and len(expected)<=119, expected
                materials += 1
    assert materials == 1676
    for line in WORK.strip().splitlines():
        key,_ = line.split('|')
        ru = f('work_label',key)
        assert ru and not re.search('[A-Za-z{}]',ru), (key,ru)
    for source,dest in [
            ('1 pair of silk socks','нужна 1 пара шёлковых носков'),
            ('11 pairs of leather gloves','нужно 11 пар кожаных перчаток'),
            ('22 pairs of iron gauntlets','нужно 22 пары железных латных рукавиц'),
            ('5 pig tail cloth','нужно 5 единиц ткани из волокон свинохвоста'),
            ('101 units of fuel','нужна 101 единица топлива'),
            ('3 iron bars, 1 flux stone and 1 fuel','нужно 3 железных слитка, 1 флюсовый камень и 1 единица топлива'),
            ('a bucket and a bag','нужны ведро и мешок'),
            ('2 steel bars or 3 copper bars','нужно 2 стальных слитка или 3 медных слитка'),
            ('leaves or fruit','нужны листья или плоды'),
            ('2 bags and 3 logs in linked stockpile','на связанном складе нужно 2 мешка и 3 бревна')]:
        actual = f('cancel_cause','Needs '+source)
        assert actual == dest, (source,actual)
    for source,dest in [
            ('Amount of wooden beds','Что считать — деревянные кровати'),
            ('Amount of blocks (iron)','Что считать — блоки (железо)'),
            ('Amount of empty bags','Что считать — пустые мешки'),
            ('Что считать — iron bars','Что считать — железные слитки'),
            ('Amount of non-economic hard boulders','Что считать — обычные твёрдые валуны'),
            ('available is at most 5','В наличии не больше 5'),
            ('available is at least 3','В наличии не меньше 3'),
            ('В наличии greater than 4','В наличии больше 4'),
            ('available is less than 10','В наличии меньше 10'),
            ('available is exactly 12','В наличии ровно 12'),
            ('available is not 1','Количество не равно 1')]:
        assert f('condition_line',source) == dest, source
        assert f('condition_line',dest) is None, dest
    assert not g[b'report_structure'](enc('Урист Шлюз'))
    assert not f('translate_report','Named Project (19) has been completed.')
    assert not f('cancel_cause','Needs 4 logs and unknown supply')
    assert not f('condition_line','Custom description')
    data = rows('phrases',BUILD)
    for group in ('fort_m','fort_f','fort_n','fort_p'):
        assert any(row[:2]==['D',group] for row in data)
    activities = {r[2] for r in data if r[:2]==['D','fort_activity']}
    assert len(activities) == 219
    for title in activities:
        value = f('work_label',title.title())
        assert value and not re.search('[a-zA-Z{}]', value), (title,value)
    assert f('work_label','Seek Fill Bucket') == 'Найти, где наполнить ведро'
    assert f('work_label','Grab Animal Trap') == 'Взять ловушку для животных'
    assert f('work_label','Go to Shear Station') == 'Отправиться на стрижку'
    assert f('work_label','Seek Patient for Diagnosis') == 'Найти пациента для осмотра'
    print(len(SAMPLES),'fortress alerts,', count,'building variants,', materials,
          'material pairs,',len(activities),'activities, supply lists and order conditions OK')


def trial(tag):
    p = W/'screens'/tag
    verify_finished(p)
    verify_overlay(p)
    sent = [r.split('\t',2)[2] for i in range(5) for r in read(p/f'sent{i}.txt').splitlines()]
    assert sent == SAMPLES
    assert (p/'groupAll.txt').is_file()
    test_reports.trial(tag)


if __name__ == '__main__':
    check()
    for arg in sys.argv[1:]:
        if arg == '--fixture':
            (W/'leanqa91/qa/life.in').write_bytes(enc('\n'.join(SAMPLES)+'\n'))
        else:
            trial(arg)
