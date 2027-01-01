"""Run the locally installed payload in a disposable Lab directory with an isolated test world."""

import collections
import json
import re
import shutil
import sys
import time
from pathlib import Path
from uuid import uuid4 as uuid4  # Used by the local multi-mode release runner.

from fixtures import fixture

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'work'))
import screens
from common import BUILD, DF, GAMEHASH, ROOT, TEST, W, digest, read, write
from hd_capture import PROFILES, verify_profile
from hd_scenarios import MODES, scenario
from leg_corpus import Page

# Resolve saves here, before the screen collector switches to launcher/test-output.
WORLDS={
    91: W/'QAone/DF-RU-53.18/Game/save/region1',
    20701: TEST/'save/region20701',
    20832: W/'test-test/save/region20832',
}

def gameplay_checks(mode,q,expected_width):
    def screen(name):
        return read(q/(name+'.txt')).split('\n')[1:]
    def visible(name):
        return ' '.join(' '.join(screen(name)).split())
    if mode=='adventure':
        assert 'Характеристики и навыки' in visible('step1') and 'Подтвердить выбор' in visible('step1')
        assert 'Принять характер' in visible('sampleChar')
        intro=visible('siege')
        assert 'Войска гоблина Дамсто Ныркобеспощаднова' in intro
        assert 'Во главе армии стоит гоблин Пебу Щеподушев. Они никого не пощадят.' in intro
        assert 'the гоблин' not in intro and 'Хорошо' in intro
        hold='Чтобы ухватиться за опору, нужна свободная рука.'
        assert hold in visible('outHOLD1') and hold in ' '.join(screen('journalHold')[35:])
        log=visible('tabBESTIARY')
        assert 'Личности' in log and 'Бестиарий' in log and 'разводят ради ценной шерсти.' in log
    elif mode=='journal':
        from test_journal_refresh import live
        width,counts=live(q)
        assert width==expected_width and counts['journal']==160
    elif mode=='stonework':
        from test_fort_stonework import state,native_grades
        native_grades(q,state(q),None)
        for key in ('residents1','sorted','reverse','afterSort'):
            assert 'Мафол Утирликот, каменщик' in visible(key)
            assert 'каменную дверь' in visible(key) and 'Изготовить: ro' not in visible(key)
        assert 'Изготовить каменную дверь' in visible('worker1')
        assert 'каменную дверь' not in visible('worker2')
        assert 'Камнерез — ур. 2' in visible('pickMaster')
    elif mode=='coins':
        from test_adventure_text import initial
        from test_coin_cards import inventory
        _,g,_,f=initial()
        inventory(q,g,f)
        assert 'золотые монеты (Кирарлимул, 30) [13]' in visible('gold')
        assert 'серебряная монета (Кирарлимул, 30)' in visible('silver')
        assert 'Год чеканки — 30.' in visible('gold') and 'Здесь 3 порции воды.' in visible('water')
    elif mode=='items':
        from test_item_refresh import NORMAL, item_text
        from test_item_refresh import DRESS
        from test_pigments import EXAMPLES
        assert item_text(q/'detail0.txt')[1]==item_text(q/'dye0.txt')[1]==NORMAL
        for i,sample in enumerate(EXAMPLES,1):
            assert item_text(q/f'dye{i}.txt')[1]==DRESS+' '+sample,(i,sample)
        assert 'красители из коры ясеня, листьев красного шпината, ягод восковницы и клюквы.' in visible('detail5')
    elif mode=='fortress':
        for name,expected in [('findTypes','Корпуса для «анека»'),('boots','Зазубренные сапоги'),
                              ('findMaterials','Грязь'),('flax','Лист льна'),
                              ('tissue','Лёгочная ткань кошмара'),('findTraits','Предметы белого цвета')]:
            assert expected in visible(name),(name,expected)
        assert 'Что считать — белые корпуса из грязи для «анека»' in visible('restoreTraits')
        from test_fort_production import fields
        before=fields(q,'actualTraits')
        assert before==fields(q,'reopened')
        assert [before[k] for k in ('item_type','item_subtype','mat_type','dye_color')]==['86','157','12','112']
        job=fields(q,'currentOrder')
        assert job['amount_left']==job['amount_total']=='10' and '10/10' in visible('restoreTraits')
    else:
        raise ValueError(mode)

def smoke(fixture,mode='legends',profile='F'):
    assert re.fullmatch(r'smoke[0-9]+',fixture)
    assert mode in MODES
    world,commands=scenario(mode,profile)
    x,y=PROFILES[profile][:2]
    qa=ROOT/'launcher/test-output'/fixture/'steamapps/common/Dwarf Fortress'
    screens.W=ROOT/'launcher/test-output'
    assert screens.W.resolve()==screens.W and qa.resolve().is_relative_to(screens.W)
    assert qa.resolve()==qa and (qa/'.df-ru-restore/state.tsv').is_file()
    assert digest(qa/'Dwarf Fortress.exe')==GAMEHASH
    assert not (qa/'prefs/portable.txt').exists()
    assert not (qa/'dfhooks_dfint.dll').exists()
    assert (qa/'save/region777/world.sav').read_text('utf8').startswith('Fixture only')
    # Only the disposable lab created by Lab.cs is used for this probe.
    # No music or sound assets are needed with SOUND:NO.
    for ln in (W/'game.tsv').read_text('utf8').splitlines():
        sha,name=ln.split('\t')
        path=Path(name)
        if path.parts[0]=='licenses' or name.startswith('data/sound/'):
            continue
        if name=='Dwarf Fortress.exe':
            continue
        assert path.parts[0]=='data' or len(path.parts)==1
        assert (qa/name).resolve().is_relative_to(qa)
        if (qa/name).exists():
            assert digest(qa/name)==sha,name
            continue
        assert digest(DF/name)==sha,name
        (qa/name).parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(DF/name,qa/name)
    for s in (BUILD/'data').rglob('*'):
        if not s.is_file():
            continue
        rel=s.relative_to(BUILD)
        if not (qa/rel).exists():
            assert digest(DF/rel)==digest(s),rel
            (qa/rel).parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(DF/rel,qa/rel)
    # Test-only save isolation marker, absent from the launcher and installed files.
    (qa/'prefs/portable.txt').write_text('QA only','ascii')
    init=qa/'prefs/init.txt'
    origprefs=init.read_bytes()
    # Keep the original scaling policy but set both dimensions explicitly.
    prefs=(W/'leanqa0/prefs/init.txt').read_bytes()
    for axis,value in ((b'X',str(x).encode('ascii')),(b'Y',str(y).encode('ascii'))):
        prefs,count=re.subn(rb'\[WINDOWED'+axis+rb':\d+\]',b'[WINDOWED'+axis+b':'+value+b']',prefs)
        assert count==1
    init.write_bytes(prefs)
    assert '[SOUND:NO]' in read(init) and '[MASTER_VOLUME:0]' in read(init)
    for name in ('qa','temp','user','data/sound','mods','save/current'):
        (qa/name).mkdir(exist_ok=True,parents=True)
    source=WORLDS[world]
    assert source.resolve()==source and source.is_relative_to(W)
    save=qa/'save'/source.name
    assert not save.exists()
    shutil.copytree(source,save)
    def saves(root):
        return {s.relative_to(root).as_posix():digest(s) for s in root.rglob('*') if s.is_file() and s.suffix!='.log'}
    original=saves(source)
    assert original and original==saves(save)
    entry=qa/'dfhack-config/init/dfhack.init'
    cfg=entry.read_bytes()
    assert cfg==b'ru-local\r\n'
    script=qa/'hack/scripts/ru-screen-test.lua'
    script.write_bytes((W/'screen_test.lua').read_bytes())
    write(qa/'qa/plan.txt','\n'.join(commands)+'\n')
    entry.write_bytes(cfg+b'ru-screen-test\r\n')
    beforegame=digest(qa/'Dwarf Fortress.exe')
    label='launchSteamQA'+fixture
    screens.start_wall=time.time()-.1
    screens.QA=qa
    try:
        screens.run(label,450 if mode=='stonework' else 240)
    finally:
        entry.write_bytes(cfg)
        script.unlink()
        (qa/'prefs/portable.txt').unlink()
        init.write_bytes(origprefs)
    q=screens.W/'screens'/label
    assert beforegame==digest(qa/'Dwarf Fortress.exe')
    assert original==saves(save)==saves(source)
    status=read(q/'status.txt')
    print(status[-410:])
    assert status.strip().endswith('test finished') and 'ERROR' not in status and 'timed out' not in status
    errors=[s for s in read(q/'stderr.log').split('\n') if re.search('ru-local:|ru-view:|stack traceback:',s)]
    assert not errors,errors[:3]
    assert json.loads((q/'summary.json').read_text('utf8'))['rc']==666
    verify_profile(q,profile)
    if mode!='legends':
        gameplay_checks(mode,q,PROFILES[profile][2])
        print(mode,'verified, save hashes intact:',len(original),flush=True)
        return
    legends_checks(q)
    print('Russian biography, destination and six event records verified. Save hashes intact:',len(original))

def legends_checks(q):
    cap=read(q/'bio.txt')
    assert 'Миструм' in cap and 'Киксиосплек' in read(q/'destination.txt').split('\n')[0]
    a=Page(q/'subject.txt')
    b=Page(q/'destination.txt')
    assert a.title.startswith('Миструм Кандошал,') and b.title.startswith('Киксиосплек,')
    assert a.paras[0].text.startswith('Миструм Кандошал — человек.')
    assert b.paras[0].text=='Киксиосплек — селение.'
    for i,j,expected in [
        (9,76,'В начале лета 22-го года Миструм Кандошал переехала в селение Киксиосплек, чтобы быть ближе к наставнику.'),
        (10,84,'В конце весны 24-го года Миструм Кандошал написала сочинение «Ветер предрекает» в селении Киксиосплек.')]:
        assert a.paras[i].text==expected,a.paras[i].text
        assert b.paras[j].text==expected.replace('Кандошал','Кандошал (человек)'),b.paras[j].text
        assert a.paras[i].links==b.paras[j].links==collections.Counter([('0','412'),('1','40')])
    for pos,i,text,pairs in [
        (0,37,'В начале осени 62-го года Тефин Алмефасо Бок оторвал левое плечо у дварфа Вукара Нишкалана.',[(0,0),(0,998)]),
        (114,7,'В середине осени 19-го года Кел Мелбилниш приручил прожорливых пещерных ползунов в глубинах мира.',[(0,114),(5,58)]),
        (122,10,'В конце лета 46-го года Керол Узолгим участвовала в сражении «Опалённый Натиск», защищая крепость Мотдастдумат.',[(0,122),(1,26)]),
        (354,18,'В 31-м году Слишангер похитил плиту «Погребённая судьба» на рынке «Серебряная Плитка» крепости Устутстеттад. Это была вторая кража в истории крепости. Затем он унёс добычу в пещеру Идзанор Гудидтол.',[(0,354),(3,19),(7,69),(1,69),(1,3)]),
        (354,19,'В 31-м году Слишангер оставил на хранение плиту «Погребённая судьба» в пещере Идзанор Гудидтол.',[(0,354),(3,19),(1,3)]),
        (653,11,'В 37-м году Усел Аттемомба сдержал обещание и назначил Апуг Куиспепистру баронессой сообщества «Облачная Коалиция».',[(0,303),(0,653),(6,164)]),
    ]:
        p=Page(q/f'lex1p{pos}.txt').paras[i]
        assert p.text==text,(pos,i,p.text)
        assert list(p.links.elements())==[(str(k),str(v)) for k,v in pairs],(pos,i,p.links)

if __name__=='__main__':
    # Console encodings such as CP1251 cannot represent every captured glyph.
    sys.stdout.reconfigure(errors='backslashreplace')
    game=(W/'staging/english').resolve(strict=True)
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--gameplay',action='store_true',help='Run all modes in separate test installations, including journal frames and stonework')
    parser.add_argument('--profile',choices=('F','Q','both'),default='both',
                        help='F = 1920x1080, Q = 2560x1440. Run both by default.')
    parser.add_argument('--keep-fixtures',action='store_true',help='Retain successful Lab installations for inspection')
    args=parser.parse_args()
    for profile in (PROFILES if args.profile=='both' else [args.profile]):
        for mode in (MODES if args.gameplay else ('legends',)):
            with fixture('smoke', game, keep=args.keep_fixtures) as lab:
                print(lab.tag,mode,profile,flush=True)
                lab.run('install')
                smoke(lab.tag,mode,profile)
                lab.run('remove-smoke')
