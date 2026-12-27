"""Run the locally installed payload in a disposable Lab directory with an isolated test world."""
from pathlib import Path
import sys,subprocess,shutil,time,re,json
from uuid import uuid4
base=Path(__file__).resolve().parents[2]/'work'
sys.path.insert(0,str(base))
from common import *
import screens
from leg_corpus import Page

# Keep the world and interaction plan paired when adding an installation check.
FORT=W/'QAone/DF-RU-53.18/Game/save/region1'
ADVENTURE=TEST/'save/region20701'
MODES={
    'legends':(W/'test-test/save/region20832',None),
    'adventure':(ADVENTURE,'playRelease'),
    'fortress':(FORT,'fortOrdersFind'),
    'items':(FORT,'playDye'),
    'coins':(ADVENTURE,'playCoin'),
    'journal':(ADVENTURE,'playJournal'),
    'stonework':(FORT,'fortStonework'),
}

def legends_plan():
    plan=read(W/'testplans/tryChronicle15.txt').split('books titles')[0]
    plan+='tab 0\nwait 5\nclick 55 18\nwait 12\nlegpos 1 402\nclick 9 43\nwait 16\nlegend subject 1 412\nsnap bio\nlegfollow 20\nwait 12\nsnap city\nlegend destination\n'
    # Exercise the event resolvers in the installed payload. Each page
    # is opened from the game index with the same IDs as the reference.
    for pos in (0,114,122,354,653):
        start=pos//17*17
        plan+='tab 0\nwait 5\nclick 55 18\nwait 12\n'
        plan+=f'legpos 1 {start}\nclick 9 {13+3*(pos-start)}\nwait 14\nlegend lex1p{pos} 1 {pos}\n'
    plan+='quit\n'
    return plan

def gameplay_checks(mode,q):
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
        assert width==160 and counts['journal']==160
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
        from test_pigments import DRESS, EXAMPLES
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
    else:
        raise ValueError(mode)

def smoke(fixture,mode='legends'):
    assert re.fullmatch(r'smoke[0-9]+',fixture)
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
        if path.parts[0]=='licenses' or name.startswith('data/sound/'):continue
        if name=='Dwarf Fortress.exe':continue
        assert path.parts[0]=='data' or len(path.parts)==1
        assert (qa/name).resolve().is_relative_to(qa)
        if (qa/name).exists():
            assert digest(qa/name)==sha,name
            continue
        assert digest(DF/name)==sha,name
        (qa/name).parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(DF/name,qa/name)
    for s in (BUILD/'data').rglob('*'):
        if not s.is_file():continue
        rel=s.relative_to(BUILD)
        if not (qa/rel).exists():
            assert digest(DF/rel)==digest(s),rel
            (qa/rel).parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(DF/rel,qa/rel)
    # Test-only save isolation marker, absent from the launcher and installed files.
    (qa/'prefs/portable.txt').write_text('QA only','ascii')
    init=qa/'prefs/init.txt'
    origprefs=init.read_bytes()
    # tryChronicle15 clicks the 160 by 66 grid. Other tests may have used
    # the 192-column viewport in leanqa0 just before this isolated run.
    prefs=(W/'leanqa0/prefs/init.txt').read_bytes()
    for axis,value in ((b'X',b'1280'),(b'Y',b'800')):
        prefs,count=re.subn(rb'\[WINDOWED'+axis+rb':\d+\]',b'[WINDOWED'+axis+b':'+value+b']',prefs)
        assert count==1
    init.write_bytes(prefs)
    assert '[SOUND:NO]' in read(init) and '[MASTER_VOLUME:0]' in read(init)
    for name in ('qa','temp','user','data/sound','mods','save/current'):(qa/name).mkdir(exist_ok=True,parents=True)
    source,script_name=MODES[mode]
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
    if mode=='legends':
        plan=legends_plan()
    else:
        plan=read(W/'testplans'/(script_name+'.txt'))
    write(qa/'qa/plan.txt',plan)
    entry.write_bytes(cfg+b'ru-screen-test\r\n')
    beforegame=digest(qa/'Dwarf Fortress.exe')
    label='launchSteamQA'+fixture
    screens.start_wall=time.time()-.1
    screens.QA=qa
    try:
        screens.run(label,450 if mode=='stonework' else 180)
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
    if mode!='legends':
        gameplay_checks(mode,q)
        print(mode,'verified, save hashes intact:',len(original),flush=True)
        return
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
    print('Russian biography, destination and six event records verified. Save hashes intact:',len(original))

if __name__=='__main__':
    here=ROOT/'launcher'
    lab=here/'bin/Lab.exe'
    game=(W/'staging/english').resolve(strict=True)
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--gameplay',action='store_true',help='Run all modes in separate test installations, including journal frames and stonework')
    args=parser.parse_args()
    def run(op):
        subprocess.run([lab,op,tag,game],cwd=here,timeout=240,check=True)
    for mode in (MODES if args.gameplay else ('legends',)):
        tag='smoke'+str(uuid4().int)[:9]
        assert not (here/'test-output'/tag).exists()
        print(tag,mode,flush=True)
        run('prepare-clean')
        run('install')
        smoke(tag,mode)
        run('remove-smoke')
