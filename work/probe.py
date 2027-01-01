"""Run the copy's documented -gen diagnostic on SDL's headless driver only."""

import argparse
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from common import BASE, BUILD, DF, GAMEHASH, W, dec, digest, savejson


def prepare(source=BASE):
    assert TEST.resolve().is_relative_to(W) and (not TEST.exists() or (TEST/'prefs/portable.txt').is_file())
    assert digest(DF/'Dwarf Fortress.exe')==GAMEHASH, 'version mismatch'
    TEST.mkdir(exist_ok=True)
    (TEST/'prefs').mkdir(exist_ok=True)
    (TEST/'prefs/portable.txt').write_text('Portable test copy.\n',encoding='ascii')
    for p in DF.iterdir():
        if p.name=='Dwarf Fortress.exe' or (p.suffix.lower()=='.dll' and not p.name.lower().startswith('dfhooks')):
            if not (TEST/p.name).exists():
                shutil.copyfile(p,TEST/p.name)
    if not (TEST/'data/vanilla/vanilla_text').exists():
        for d in ['art','init','vanilla']:
            shutil.copytree(DF/'data'/d,TEST/'data'/d,dirs_exist_ok=True)
        shutil.copyfile(DF/'data/credits.txt',TEST/'data/credits.txt')
        for d in ['installed_mods','sound']:
            (TEST/'data'/d).mkdir(exist_ok=True)
    for p in (source.rglob('*') if source is not None else ()):
        if not p.is_file():
            continue
        r = p.relative_to(source)
        if r.parts[0] not in ('df-ru','data','dfhooks.dll','dfhooks_dfru.dll') or p.suffix=='.log':
            continue
        if p.suffix=='.dll':
            assert digest(p)==digest(BASE/r)
        target=TEST/r
        target.parent.mkdir(exist_ok=True,parents=True)
        if not target.exists() or digest(p)!=digest(target):
            shutil.copyfile(p,target)
    init=(DF/'data/init/init_default.txt').read_text('cp437')
    for tag,val in dict(SOUND='NO',MASTER_VOLUME=0,WINDOWED='YES',PRINT_MODE='SOFTWARE',G_FPS_CAP=16,FPS_CAP=60,WINDOWEDX=1280,WINDOWEDY=800,TITLE_SHOW_GRAPHICS_LOGOS='NO',DISPLAY_ALL_ERRORLOGS='NO').items():
        init=re.sub(r'\['+tag+r':[^]]+\]','['+tag+':'+str(val)+']',init)
    for path in ['prefs/init.txt','data/init/init_default.txt']:
        (TEST/path).write_text(init,encoding='cp437')
    assert not (TEST/'dfhooks_dfint.dll').exists()
    print('Ready', TEST, flush=True)
def run(num,seed,param,limit):
    assert TEST.resolve().is_relative_to(W) and (TEST/'prefs/portable.txt').is_file()
    assert digest(TEST/'Dwarf Fortress.exe')==GAMEHASH
    assert (TEST/'prefs/init.txt').read_bytes().find(b'[SOUND:NO]')>=0
    if TEST.name in ('vanilla-test','raw-test'):
        assert not list(TEST.glob('dfhooks*.dll'))
    else:
        assert all(digest(TEST/n)==digest(BASE/n) for n in ('dfhooks.dll','dfhooks_dfru.dll'))
    assert not (TEST/'save'/f'region{num}').exists()
    output=W/'trials'/str(num)
    output.mkdir(exist_ok=False,parents=True)
    scratch=TEST/'temp'
    scratch.mkdir(exist_ok=True)
    cfg=TEST/'user'
    cfg.mkdir(exist_ok=True)
    env=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS='0',SDL_HINT_MOUSE_FOCUS_CLICKTHROUGH='0',TEMP=str(scratch),TMP=str(scratch),APPDATA=str(cfg),LOCALAPPDATA=str(cfg))
    si=subprocess.STARTUPINFO()
    si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    si.wShowWindow=subprocess.SW_HIDE
    start=time.monotonic()
    with (output/'capture.log').open('wb') as log:
        proc=subprocess.Popen([str(TEST/'Dwarf Fortress.exe'),'-gen',str(num),str(seed),param],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,env=env,cwd=TEST,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS,startupinfo=si)
        print('Isolated SDL dummy -gen',proc.pid,num,seed,param,flush=True)
        try:
            rc=proc.wait(timeout=limit)
        except subprocess.TimeoutExpired:
            proc.terminate()
            proc.wait(timeout=10)
            rc='probe-timeout'
    summary=dict(num=num,seed=seed,param=param,rc=rc,elapsed=round(time.monotonic()-start,2))
    print(summary)
    for p in [TEST/'errorlog.txt',TEST/'gamelog.txt',TEST/'df-ru/hook.log',TEST/'genlog.txt']:
        if p.exists():
            shutil.copyfile(p,output/p.name)
            print(p.name,p.stat().st_size,repr(p.read_text('utf8',errors='replace')[-125:] if p.name=='hook.log' else dec(p.read_bytes()[-500:])))
    print('Captured:',repr(dec((output/'capture.log').read_bytes()[-600:])))
    print('Root:',[p.name for p in TEST.iterdir() if p.suffix not in ('.exe','.dll')])
    summary['saves']={str(p.relative_to(TEST)):p.stat().st_size for p in (TEST/'save').rglob('world.dat')}
    print(summary['saves'])
    savejson(output/'result.json',summary)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--copy',choices=['base','build','original','raw','plugin','test'])
    a.add_argument('--config',default='')
    a.add_argument('--years',type=int)
    a.add_argument('--groups',default='ALL')
    a.add_argument('--luaretain',default='')
    a.add_argument('--run',type=int)
    a.add_argument('--seed',type=int,default=87917)
    a.add_argument('--param',default='POCKET ISLAND')
    a.add_argument('--limit',type=int,default=150)
    args=a.parse_args()
    if args.copy=='original':
        TEST=W/'vanilla-test'
        prepare(None)
    elif args.copy in ('raw','plugin','test'):
        TEST=W/(args.copy+'-test')
        prepare(None)
        if args.copy=='raw':
            shutil.copytree(BUILD/'data',TEST/'data',dirs_exist_ok=True)
        elif args.copy=='plugin':
            for n in ('dfhooks.dll','dfhooks_dfru.dll'):
                shutil.copyfile(BASE/n,TEST/n)
            shutil.copytree(BUILD/'df-ru',TEST/'df-ru',dirs_exist_ok=True)
        elif args.copy=='test':
            assert args.config.isalnum()
            prepare(BUILD)
            for f in (BUILD/'data').rglob('*'):
                if f.is_file() and f.suffix in ('.txt','.lua'):
                    rel=f.relative_to(BUILD)
                    key='lua' if f.suffix=='.lua' else rel.parts[2].replace('vanilla_','') if rel.parts[1]=='vanilla' else 'credits'
                    if args.groups!='ALL' and (key in args.groups.split(',') or (f.suffix=='.lua' and f.stem in args.groups.split(',')))==(args.config=='minus') and (DF/rel).is_file():
                        shutil.copyfile(DF/rel,TEST/rel)
            if args.luaretain:
                from difflib import SequenceMatcher
                rel=Path('data/vanilla/vanilla_procedural/scripts/generators/creatures/shared_info.lua')
                original=(DF/rel).read_bytes().splitlines()
                working=(TEST/rel).read_bytes().splitlines()
                result=[]
                a,b=(int(z) for z in args.luaretain.split('-'))
                for op,i,j,k,last in SequenceMatcher(None,original,working,autojunk=False).get_opcodes():
                    result.extend(working[k:last] if a<=k+1<=b else original[i:j])
                (TEST/rel).write_bytes(b'\n'.join(result)+b'\n')
    elif args.copy:
        prepare(BASE if args.copy=='base' else BUILD)
    if args.years:
        assert 1 <= args.years <=250
        old=(W/'vanilla-test/region20803-world_gen_param.txt').read_text('ascii')
        param='DFRUTEST'
        old=old[old.index('[WORLD_GEN]'):].replace('[TITLE:SMALL ISLAND]','[TITLE:'+param+']').replace('[END_YEAR:250]',f'[END_YEAR:{args.years}]')
        (TEST/'prefs/world_gen.txt').write_text(old, encoding='ascii')
        args.param=param
    if args.run:
        run(args.run,args.seed,args.param,args.limit)
