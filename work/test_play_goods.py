"""Check supplies in native announcements, including mixed-language input."""
from evidence import Evidence
from test_adventure_text import initial
from common import W, enc
import sys

CASES = [
    ('Forge iron spear', 'iron bar', 'нужен железный слиток'),
    ('Forge iron pick', '1 bar of iron', 'нужен 1 железный слиток'),
    ('Construct building', '3 blocks of granite', 'нужно 3 гранитных блока'),
    ('Construct building', '10 wooden blocks', 'нужно 10 деревянных блоков'),
    ('Construct building', 'iron chain', 'нужна железная цепь'),
    ('Pickup equipment', 'iron spear', 'нужно железное копьё'),
    ('Pickup equipment', '1 медь щит', 'нужен 1 медный щит'),
    ('Pickup equipment', 'железо кирка', 'нужна железная кирка'),
    ('Store item in stockpile', 'сталь слиток', 'нужен стальной слиток'),
    ('Store item in stockpile', '3 bars of pig iron', 'нужно 3 чугунных слитка'),
    ('Store item in stockpile', 'nickel silver bars', 'нужны нейзильберовые слитки'),
    ('Store item in stockpile', 'rose gold bar', 'нужен слиток из розового золота'),
    ('Make wooden barrel', 'ash logs', 'нужны брёвна из ясеня'),
    ('Make potash from ash', 'ash', 'нужна зола'),
    ('Make wooden bucket', '2 logs in linked stockpile', 'на связанном складе нужно 2 бревна'),
    ('Make cheese', 'barrel of milk', 'нужна бочка с молоком'),
    ('Make soap', 'lye-containing item', 'нужна ёмкость со щёлоком'),
    ('Make soap', 'lye-bearing items', 'нужны ёмкости со щёлоком'),
    ('Clean patient', 'bucket of water', 'нужно ведро с водой'),
    ('Clean patient', 'bar of soap', 'нужен брусок мыла'),
    ('Immobilize break', 'bag of plaster powder', 'нужен мешок с гипсовым порошком'),
    ('Make glass blocks', 'bags with sand', 'нужны мешки с песком'),
    ('Prepare easy meal', 'cave wheat flour', 'нужна мука из пещерной пшеницы'),
    ('Plant seeds', 'pig tail seeds', 'нужны семена свинохвоста'),
    ('Weave thread into cloth', 'flax thread', 'нужна нить из волокон льна'),
    ('Weave yarn into cloth', 'sheep wool yarn', 'нужна пряжа из шерсти овцы'),
    ('Weave thread into silk', 'giant cave spider silk thread', 'нужна нить из шёлка гигантского пещерного паука'),
    ('Dress wound', 'pig tail cloth', 'нужна ткань из волокон свинохвоста'),
    ('Suture', 'rope reed thread', 'нужна нить из волокон верёвочного тростника'),
    ('Suture', '2 pig tail threads in linked stockpile', 'на связанном складе нужно 2 нити из волокон свинохвоста'),
    ('Construct building', '4 синих камня', 'нужно 4 синих камня'),
    ('Construct building', '5 блоков', 'нужно 5 блоков'),
    ('Clean patient', '2 ведра с водой', 'нужно 2 ведра с водой'),
    ('Clean patient', '2 бруска мыла', 'нужно 2 бруска мыла'),
    ('Forge iron spear', '2 слитка', 'нужно 2 слитка'),
    ('Pickup equipment', '2 железо кирка', 'нужно 2 железные кирки'),
    ('Store item in stockpile', '3 ящика', 'нужно 3 ящика'),
    ('Store item in stockpile', '2 свободные бочки', 'нужно 2 свободные бочки'),
    ('Store item in stockpile', '3 свободные ёмкости', 'нужно 3 свободные ёмкости'),
    ('Forge iron spear', '3 стальных слитка in linked stockpile', 'на связанном складе нужно 3 стальных слитка'),
    ('Make wooden bucket', '3 logs of ash', 'нужно 3 бревна из ясеня'),
    ('Store item in stockpile', '2 empty wooden bins', 'нужно 2 пустых деревянных ящика'),
    ('Pickup equipment', '20 iron bolts', 'нужно 20 железных болтов'),
    ('Store squad equipment', '12 iron crossbows', 'нужно 12 железных арбалетов'),
    ('Clean patient', '3 available buckets', 'нужно 3 свободных ведра'),
]


def fixture():
    return [f'Урист, Miner cancels {job}: Needs {item}.' for job, item, _ in CASES]


def check():
    _, _, _, f = initial()
    assert len(CASES) == len(set(fixture())) == 45
    for (job, item, wanted), message in zip(CASES, fixture()):
        actual = f('cancel_cause', 'Needs ' + item)
        assert actual == wanted, (job, item, actual, wanted)
        out = f('translate_report', message)
        assert out.endswith('». ' + wanted[0].upper() + wanted[1:] + '.'), (message, out)
        assert len(out) <= 119, (len(out), out)
    for item, wanted in [
        ('steel bars', 'нужны стальные слитки'), ('salt', 'нужна соль'),
        ('мельхиор слитки', 'нужны мельхиоровые слитки'),
        ('3 стальных слитка', 'нужно 3 стальных слитка'), ('ash', 'нужна зола'),
        ('железо слитки', 'нужны железные слитки'), ('wooden bucket', 'нужно деревянное ведро'),
        ('plant fiber cloth', 'нужна ткань из растительных волокон'),
        ('bag containing flour', 'нужен мешок с мукой'),
        ('iron bars in a bag', 'нужны железные слитки в мешке'),
        ('rock doors', 'нужны каменные двери'), ('barrels of milk', 'нужны бочки с молоком'),
        ('raw adamantine blocks', 'нужны блоки из необработанного адамантина'),
        ('crystal glass blocks', 'нужны блоки из хрусталя'),
        ('3 bars of rose gold', 'нужно 3 слитка из розового золота'),
        ('2 iron spear', 'нужно 2 железных копья'),
        ('5 lye-containing items', 'нужно 5 ёмкостей со щёлоком'),
        ('5 logs of oak', 'нужно 5 брёвен из дуба'),
        ('8 pig tail threads', 'нужно 8 нитей из волокон свинохвоста'),
        ('24 iron battle axes', 'нужно 24 железных боевых топора'),
        ('5 bags of plaster powder', 'нужно 5 мешков с гипсовым порошком'),
        ('22 brass blocks', 'нужно 22 латунных блока'),
        ('bucket of ashes', 'нужно ведро с золой'),
    ]:
        assert f('cancel_cause', 'Needs ' + item) == wanted, item
    for key,gender,one,few,many in (
        ('free barrels','нужна','свободная бочка','свободные бочки','свободных бочек'),
        ('empty bags','нужен','пустой мешок','пустых мешка','пустых мешков'),
        ('iron spears','нужно','железное копьё','железных копья','железных копий'),
    ):
        for n in range(201):
            part=2 if 11<=n%100<=14 else {1:0,2:1,3:1,4:1}.get(n%10,2)
            form=(one,few,many)[part]
            wanted=f'{gender if part==0 else "нужно"} {n} {form}'
            assert f('cancel_cause',f'Needs {n} {key}')==wanted,(key,n,wanted)
    assert f('thing', 'ash') == 'ясень'
    assert f('work_label', 'Smelt magnetite ore') == 'Переплавить руду (магнетит)'
    assert not f('cancel_cause', 'Needs unknown supply')
    print('Supply names, agreement, containers and amounts OK')


def trial(tag):
    import test_reports
    t = Evidence(tag)
    sent = [r[2] for n in range(3) for r in t.table('sent'+str(n))]
    assert sent == fixture()
    assert t.table('groupAll')
    test_reports.trial(tag)
    assert t.result('supply')


if __name__ == '__main__':
    check()
    for arg in sys.argv[1:]:
        if arg == '--fixture':
            (W/'leanqa91/qa/goods.in').write_bytes(enc('\n'.join(fixture())+'\n'))
        else:
            trial(arg)
