"""Reproduce the two HD layouts against an isolated copy of the current build."""
from pathlib import Path
import hashlib
import json
import re
import sys
import tempfile
import time

import screens as sc
from common import W, BUILD, read, write, digest, enc, savejson


PROFILES = {
    'F': (1920, 1080, 192, 67, 10, 16),
    'Q': (2560, 1440, 182, 68, 14, 21),
}
# Existing HD suites iterate PROFILES and require both archived sizes.
# The UHD audit has its own plans and is available as an optional run.
CAPTURE_SIZES = {**PROFILES, 'U': (3840, 2160, 174, 65, 22, 33),
                 'L': (3440, 1440, 245, 68, 14, 21)}


def caption(y, value, attempts=20):
    """Wait for the game to repaint, even when focus has already changed."""
    return f'untilcaption {y} {attempts} ' + ' '.join(map(str, enc(value)))


def verify_profile(out, profile):
    """Prove the selected window, the automatic font and the text grid independently."""
    sc.verify_finished(out)
    sc.verify_overlay(out)
    x,y,width,height,tw,th=CAPTURE_SIZES[profile]
    log=(out/'stdout.log').read_text('utf8',errors='replace')
    sizes=re.findall('New window size: ([0-9]+x[0-9]+)',log)
    fonts=re.findall('Resizing font to ([0-9]+x[0-9]+)',log)
    assert sizes and sizes[-1]==f'{x}x{y}', (out.name, sizes)
    assert fonts and fonts[-1]==f'{tw}x{th}', (out.name, fonts)
    assert 'no display match' not in read(out/'status.txt'), out.name
    cmds=(out/'plan.txt').read_text('ascii').splitlines()
    frames=[c.split()[1] for c in cmds if c.startswith('snap ')]
    assert frames, out.name
    for frame in frames:
        head=read(out/(frame+'.txt')).splitlines()[0]
        assert head.startswith(f'{width} x {height}  '), (out.name, frame, head)
    if (out/'profile.json').exists():
        # A replay can be run after the temporary capture directory is gone.
        meta=json.loads((out/'profile.json').read_text('utf8'))
        assert meta['pixels']==[x,y] and meta['grid']==[width,height] and meta['cell']==[tw,th]
        assert meta['trial']==out.name and meta['plan_sha256']==digest(out/'plan.txt')
        if 'png_sha256' in meta:
            from hd_raster import check_png
            assert meta['png_sha256'] and meta['capture_sources']
            for name,expected in meta['png_sha256'].items():
                assert name in frames and re.fullmatch(r'[A-Za-z0-9_]+',name), name
                assert check_png(out/(name+'.png'),(x,y))==expected, (out.name,name)


def plan(name):
    return [s.strip() for s in re.split(r'[;\n]', sc.read_plan(name)) if s.strip()]


def fingerprint(qa):
    """Hash the files actually present, including intentional control-run changes."""
    manifest=hashlib.sha256()
    paths=sorted(p.relative_to(BUILD) for p in BUILD.rglob('*') if p.is_file())
    assert paths and Path('hack/scripts/ru-view.lua') in paths
    for relative in paths:
        sha=digest(qa/relative)
        manifest.update(f'{sha}  {relative.as_posix()}\n'.encode('utf8'))
    return manifest.hexdigest()


def instructions(group, q):
    if group in ('NativeHero','NativeLeg','NativeKey'):
        group=group.removeprefix('Native')
    dx,dy = (-5,1) if q else (0,0)
    if group=='Symbols':
        # Record the icon row before testing selection. The assignment buttons
        # have no text and can move independently of the position names.
        world,steps=instructions('Fort',q)
        steps=steps[:steps.index('snap rFort')+1]
        steps+=['savecheck region1 50','key D_NOBLES','wait 30','closehelp','wait 30',
                'snap admin','hover 70 24','wait 50','snap hoverLeft',
                f'hover {102+2*dx} 24','wait 50','snap hoverRight','quit']
        return world,steps
    if group == 'Key':
        return 0, ['wait 48','snap title',f'click {94+dx} {45+dy}',caption(41, 'Игра использует SDL'),'wait 24','snap about',
                   'key LEAVESCREEN','wait 24',f'click {94+dx} {42+dy}','wait 25',
                   'snap video','click 31 1','wait 22','snap key','quit']
    if group=='Leg':
        return 20832,['wait 32','snap title',f'click {89+dx} {36+dy}','wait 22','snap worlds','picklocal region20832',
            'until choose_game_type 800','wait 150','snap mode',f'click {94+dx} 29',
            'until legends/Default 900','wait 50','snap homeL','quit']
    if group=='Hero':
        commands=plan('advPetsWide')
        commands=commands[:commands.index('petcheck dwarf0')]+['snap pets1','quit']
        if q:
            commands=[{'click 89 36':'click 84 37','click 94 26':'click 89 26',
                       'click 94 19':'click 89 20','click 94 64':'click 89 65',
                       'click 60 14':'click 55 14','click 6 64':'click 6 65','click 91 64':'click 86 65'}.get(c,c) for c in commands]
        commands.insert(commands.index('picklocal region20701'),'snap worlds')
        return 20701,['wait 32']+commands
    cmds=plan('fortLabelsHD')
    if q:
        for i,c in enumerate(cmds):
            if i<cmds.index('until dwarfmode/Default') and c.startswith('click '):
                _,x,y=c.split()
                cmds[i]=f'click {int(x)-5} {int(y)+int(int(y)!=38)}'
            elif cmds.index('snap citizen') < i < cmds.index('snap allWork') and c.startswith('click '):
                _,x,y=c.split()
                cmds[i]=f'click {int(x)-10} {y}'
            elif i>cmds.index('snap options') and c.startswith('click '):
                cmds[i]={'click 93 34':'click 88 35','click 120 36':'click 115 37',
                         'click 131 6':'click 121 6','click 117 15':'click 107 15'}.get(c,c)
    if group in ('Fort','Bare','Native'):
        for frame, y, value in [
                ('about', 41, 'Игра использует SDL'),
                ('unitLabor', 17, 'Бригады'),
                ('assignedOnly', 20, 'Выполняет только порученные задания'),
                ('unitAnimals', 23, 'рабочих животных'),
                ('allWork', 20, 'Берётся за любые доступные задания'),
                ('editDetails', 11, 'Удалить'),
                ('options', 28+dy, 'Сохранить и продолжить')]:
            i = cmds.index('snap '+frame)
            cmds[i:i] = [caption(y, value), 'wait 6']
        cmds.insert(0,'wait 36')
        return 91,cmds
    if group in ('Wagon','CartBare'):
        wagon=plan('tryWagon4')
        wagon=[c for c in wagon[wagon.index('key D_HAULING'):wagon.index('snap hm0')] if not c.startswith(('edge ','game ','routeobs '))]
        wagon[wagon.index('mappoint locZone 535 322 place')]='mappoint locZone '+('1280 720' if q else '960 540')+' place'
        wagon+=['routeobs observations stopControlC','wait 24','snap stopped','routeobs observations stopped']
        return 91,['wait 32']+cmds[cmds.index('snap main'):cmds.index('snap rFort')+1]+wagon+['quit']
    raise ValueError(group)


def execute(tag,world,cmds,detail=True,timeout=195,generated=None,pictures=()):
    out=W/'screens'/tag
    assert tag.isalnum() and tag[-1] in CAPTURE_SIZES and not out.exists()
    here=W/'staging/hd-capture'
    here.mkdir(exist_ok=True,parents=True)
    assert here.resolve()==here
    x,y,width,height,tw,th=CAPTURE_SIZES[tag[-1]]
    with tempfile.TemporaryDirectory(prefix='bench_',dir=here) as folder:
        d=Path(folder).resolve()
        assert d.parent==here and d==Path(folder) and d.name.startswith('bench_')
        sc.QA=qa=d/'test'
        sc.prep('build',world,True,True,generated=generated)
        (qa/'save/current').mkdir(parents=True,exist_ok=True)
        for filename in ['hack/scripts/ru-local.lua','hack/scripts/ru-view.lua']:
            (qa/filename).write_bytes((BUILD/filename).read_bytes())
        if tag.startswith('hdNative'):
            p=qa/'hack/scripts/ru-view.lua'
            raw=p.read_bytes()
            painters=[b'local function draw()']
            if tag.startswith('hdNativeHero'):
                # The creator is registered separately from fortress labels.
                painters.append(b'function PackLabels:onRenderFrame(dc,rect)')
            for fn in painters:
                assert raw.count(fn)==1
                raw=raw.replace(fn,fn+b'\n    if true then return end')
            p.write_bytes(raw)
        if tag.startswith('hdCartBare'):
            p=qa/'df-ru/adaptation/hauling.lua'
            raw=p.read_bytes()
            fn=b'local function draw(mi,scr,w,h,text,paint)'
            assert raw.count(fn)==1
            p.write_bytes(raw.replace(fn,fn+b'\n    if true then return end'))
        if tag.startswith('hdBare'):
            # Use the same game and dictionaries but let the native button
            # frames and oversized captions through for a direct comparison.
            p=qa/'df-ru/adaptation/placement.lua'
            raw=p.read_bytes()
            for fn in (b'local function compact_labels(scr,w,h,text,paint)',b'local function plate(req,raws,w,h,text,paint)'):
                assert raw.count(fn)==1
                raw=raw.replace(fn,fn+b'\n    if true then return end')
            p.write_bytes(raw)
        if detail:
            cmds=['tilecapture on']+cmds
        optional={}
        if pictures:
            import hd_raster
            optional['capture_sources']=hd_raster.install(qa,cmds,pictures)
        def hashes():
            return {p.relative_to(qa):digest(p) for p in (qa/'save').glob('region*/**/*') if p.is_file() and p.suffix!='.log'}
        before=hashes()
        assert before or (not world and generated is None)
        cfg=qa/'prefs/init.txt'
        data=cfg.read_text('ascii')
        for k,v in [('WINDOWEDX',x),('WINDOWEDY',y),('G_FPS_CAP',48)]:
            data,n=re.subn(r'\['+k+r':\d+\]',f'[{k}:{v}]',data)
            assert n==1
        data=re.sub(r'(\[[A-Z_]*VOLUME(?:_ADV)?:)\d+',r'\g<1>0',data)
        assert '[SOUND:NO]' in data and '[MASTER_VOLUME:0]' in data
        write(cfg,data)
        build_sha256=fingerprint(qa)
        sc.start_wall=time.time()-.1
        write(qa/'qa/plan.txt','\n'.join(cmds)+'\n')
        sc.run(tag,timeout)
        assert before==hashes()
        verify_profile(out, tag[-1])
        if pictures:
            optional['png_sha256']=hd_raster.collect(qa,out,pictures,(x,y))
        savejson(out/'profile.json', dict(
            **optional,
            trial=tag, pixels=[x,y], grid=[width,height], cell=[tw,th], build_sha256=build_sha256,
            world=generated.name if generated else world, verified_files=len(before),
            plan_sha256=digest(qa/'qa/plan.txt'), test_sha256=digest(qa/'hack/scripts/ru-screen-test.lua'),
            scripts={p.name:digest(p) for p in sorted([
                qa/'hack/scripts/ru-local.lua',qa/'hack/scripts/ru-view.lua',
                *(qa/'df-ru/adaptation').glob('*.lua')])}))
        # A mistimed click can end the script normally on the wrong screen.
        if tag.startswith(('hdWagon','hdCartBare')):
            for name in ['stopControlC','stopped']:
                assert 'HaulingStopConditions' in read(out/(name+'.txt')).splitlines()[0]
        if tag.startswith(('hdFort','hdBare')) or re.fullmatch(r'hdNative\d+[FQ]',tag):
            assert 'dwarfmode/Building/Placement' in read(out/'panelTrack.txt').splitlines()[0]
        if tag.startswith(('hdKey','hdNativeKey')):
            assert 'SDL' in read(out/'about.txt') and 'title/Settings' in read(out/'key.txt')
        if tag.startswith('hdHero'):
            assert 'Очки на снаряжение и животных' in read(out/'pets1.txt')
        if tag.startswith('hdNativeHero'):
            assert 'setupadventure' in read(out/'pets1.txt').splitlines()[0]
        if tag.startswith(('hdLeg','hdNativeLeg')):
            assert 'legends/Default' in read(out/'homeL.txt')
        print('completed',tag,len(before),'save files verified',flush=True)


if __name__=='__main__':
    failed=[]
    for arg in sys.argv[1:]:
        mode=re.fullmatch(r'hd([a-zA-Z]+)\d+([FQ])',arg)
        assert mode
        try:
            execute(arg,*instructions(mode[1],mode[2]=='Q'))
        except Exception:
            import traceback
            traceback.print_exc()
            failed.append(arg)
            break
    if failed:
        sys.exit('Incomplete: '+str(failed))
