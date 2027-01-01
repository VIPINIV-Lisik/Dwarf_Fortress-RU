"""Capture Legends evidence using the project's private SDL harness."""
from history_rows import glob_pages, open_rows
import argparse
from pathlib import Path
import re
import shutil
import time
import screens
from common import W, REP, TEST, digest, write

# The numeric keys match the existing history and biography tests.
WORLDS={
    '3':(20832,'tryWorldBook3'), '6':(20833,'tryWorldBook4'),
    '8':(20816,'tryWorldBook1'), '9':(20701,'tryBook5'),
    'small':(0,'menuSmall1'), 'big':(0,'menuBig2'), 'gold':(0,'menuGold1'),
    'classic':(24002,'classicTown1'), 'legacy':(24002,'classicTown1'),
}
MENU={'small':'gameWorld50C','big':'gameWorld250A','gold':'gameWorld250B'}
TOPICS=('aliases','inlays','ownership','movement','writings','schemes','trophies','civic')


def focus(key,topic):
    original=WORLDS[key][1]
    if topic=='civic':
        from test_civic_live import focus_pages
        return focus_pages(key)
    if topic=='inlays':
        return {3:set(range(screens.legend_counts(original)[3]))}
    if topic=='trophies':
        from test_trophies_live import focus_pages
        return focus_pages(key)
    if topic=='schemes':
        from test_theft_plots_live import focus_pages
        return focus_pages(key)
    if topic=='writings':
        from test_written_custody_live import focus_pages
        return focus_pages(key)
    if topic=='movement':
        from test_custody_live import focus_pages
        return focus_pages(key)
    if topic=='ownership':
        from test_possessions_live import focus_pages
        return focus_pages(key)
    from test_disguises_live import SPOKEN, WORLDS as HISTORIES
    pages={}
    with open_rows(REP/HISTORIES[key][0]) as records:
        for line in records:
            name,_,_,english,_=line.split('\t',4)
            if not SPOKEN.search(english):
                continue
            section,i=map(int,name[3:].split('p'))
            pages.setdefault(section,set()).add(i)
    assert pages
    return pages


def source_for(key):
    if key in MENU:
        return screens.menu_save(MENU[key]),True
    region='region'+str(WORLDS[key][0])
    if key in ('classic','legacy'):
        return W/'staging/world-check/classicAenglish/save'/region,True
    source=TEST/'save'/region
    if not source.is_dir():
        source=W/'test-test/save'/region
    return source,False


def manifest(path):
    return {f.relative_to(path):digest(f) for f in path.rglob('*') if f.is_file() and f.suffix!='.log'}


def capture(key,topic,trial,wide=False,follow=None):
    assert re.fullmatch('[a-zA-Z0-9]+',trial) and not (W/'screens'/trial).exists()
    assert topic in TOPICS
    world,original=WORLDS[key]
    if follow:
        assert topic=='civic' and key=='3'
        from test_civic_links import plan_for
        plan,pages=plan_for(follow,screens.legend_counts(original),wide)
    else:
        pages=focus(key,topic)
        plan=screens.legend_plan(screens.legend_counts(original),pages=pages,wide=wide)
    assert plan.count('snap homeL')==1
    plan=plan.replace('snap homeL','snap homeL\nlegcheck '+topic)
    if topic!='inlays':
        plan=re.sub(r'^snap (?:L|opened).*\n','',plan,flags=re.M)
    src,generated=source_for(key)
    assert src.resolve()==src and (src/'world.dat').is_file()
    before=manifest(src)
    qa=screens.QA=W/'staging/legends-validation'/key
    assert qa.resolve()==qa
    screens.prep('build',world,True,True,src if generated else None)
    copied=qa/'save'/src.name
    assert before==manifest(copied)
    driver=qa/'hack/scripts/ru-screen-test.lua'
    marker="    elseif op=='legend' then"
    code=driver.read_text('utf8')
    assert code.count(marker)==1 and driver.resolve()==driver and driver.stat().st_nlink==1
    probe=Path(__file__).with_name('civic_probe.lua' if topic=='civic' else 'legend_probe.lua')
    copied_probe=qa/'qa/legend_probe.lua'
    assert copied_probe.resolve()==copied_probe and (not copied_probe.exists() or copied_probe.stat().st_nlink==1)
    shutil.copyfile(probe,copied_probe)
    write(driver,code.replace(marker,"    elseif op=='legcheck' then\n        assert(loadfile('qa/legend_probe.lua'))()(report_file,t[2])\n"+marker))
    prefs=qa/'prefs/init.txt'
    data=prefs.read_text('ascii')
    x,y=(1920,1080) if wide else (1280,800)
    data=re.sub(r'\[WINDOWEDX:\d+\]',f'[WINDOWEDX:{x}]',data)
    data=re.sub(r'\[WINDOWEDY:\d+\]',f'[WINDOWEDY:{y}]',data)
    data=re.sub(r'\[G_FPS_CAP:\d+\]','[G_FPS_CAP:100]',data)
    assert '[SOUND:NO]' in data and '[MASTER_VOLUME:0]' in data
    write(prefs,data)
    write(qa/'qa/plan.txt',plan.strip()+'\n')
    screens.start_wall=time.time()-0.15
    screens.run(trial,3600)
    assert manifest(src)==before==manifest(copied)
    dest=W/'screens'/trial
    screens.verify_overlay(dest)
    screens.verify_finished(dest)
    assert (dest/(topic+'.txt')).is_file()
    assert {p.stem for p in glob_pages(dest)}=={f'lex{k}p{i}' for k,ids in pages.items() for i in ids}
    print('Verified',trial,len(before),'save files unchanged')


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('key',choices=WORLDS)
    args.add_argument('topic',choices=TOPICS)
    args.add_argument('trial')
    args.add_argument('--wide',action='store_true')
    args.add_argument('--follow',metavar='REFERENCE',help='Click links from a verified civic capture of world 3')
    a=args.parse_args()
    if a.follow and (a.topic!='civic' or a.key!='3'):
        args.error('The civic link sample uses world 3')
    if a.topic=='aliases' and a.key in ('big','small','legacy'):
        args.error('No paired identity corpus for this world')
    if a.topic in ('ownership','movement') and a.key=='9':
        args.error('No matching artifact events in this world')
    if a.topic=='schemes' and a.key not in ('classic','legacy','gold','big'):
        args.error('No plotted thefts in this world')
    if a.topic=='inlays' and a.key=='legacy':
        args.error('Use classic for artifact cards')
    capture(a.key,a.topic,a.trial,a.wide,a.follow)
