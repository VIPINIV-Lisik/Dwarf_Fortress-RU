"""Reproduce the 53.18 -gen experiment without touching an installed game.

Each case has its own empty save directory and private settings. Keep the
logs, exports and generated world so the same world can be reopened in QA.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import zipfile

from common import BASE, BUILD, DF, GAMEHASH, W, digest, savejson
from originals import prepare

LAB = W/'staging/world-check'
CASES = ('english','raw','hook','russian','dfhack','full')


def fixture(name, kind, profile='F'):
    if not name.isalnum() or kind not in CASES or LAB.resolve()!=LAB:
        raise ValueError('Expected new local test name and known variant')
    dst = LAB/name
    dst.mkdir(parents=True,exist_ok=False)
    for sub in ('prefs','data/installed_mods','data/sound','mods','save','qa','temp','user'):
        (dst/sub).mkdir(parents=True)
    def put(rel, data):
        target=dst/rel
        if not target.resolve().is_relative_to(dst):
            raise ValueError(rel)
        target.parent.mkdir(exist_ok=True,parents=True)
        target.write_bytes(data)
    original=prepare()
    for line in (W/'game.tsv').read_text('utf8').splitlines():
        sha,rel=line.split('\t')
        if not (rel.startswith(('data/art/','data/init/','data/vanilla/')) or
                '/' not in rel and rel.endswith('.dll')):
            continue
        data=(DF/rel).read_bytes()
        if hashlib.sha256(data).hexdigest()!=sha:
            raise ValueError('Changed game input: '+rel)
        put(rel,data)
    for p in original.rglob('*'):
        if p.is_file():
            put(p.relative_to(original),p.read_bytes())
    if kind in ('raw','russian','full'):
        shutil.copytree(BUILD/'data',dst/'data',dirs_exist_ok=True)
    if kind in ('hook','russian','full'):
        shutil.copytree(BUILD/'df-ru',dst/'df-ru')
        for dll in ('dfhooks.dll','dfhooks_dfru.dll'):
            assert digest(BUILD/dll)==digest(BASE/dll)
            put(dll,(BUILD/dll).read_bytes())
    if kind in ('dfhack','full'):
        archive=W/'dfhack-test.zip'
        assert digest(archive)=='8197508be6d953d569d46a4b67edc468d2f68b8858315136dcf9a4312b20a113'
        from runtime import runtime_file
        with zipfile.ZipFile(archive) as z:
            for entry in z.infolist():
                if not entry.is_dir() and runtime_file(entry.filename):
                    put(entry.filename,z.read(entry))
        for n in ('dfhack','default.dfhack','default.onMapLoad','default.onLoad'):
            put(f'dfhack-config/init/{n}.init',b'ru-local\r\n' if kind=='full' and n=='dfhack' else b'# QA\r\n')
        if kind=='full':
            for rel in ('dfhack-config/overlay.json','hack/scripts/ru-local.lua','hack/scripts/ru-view.lua'):
                put(rel,(BUILD/rel).read_bytes())
    put('prefs/portable.txt',b'Isolated DF-RU verification\n')
    from hd_capture import PROFILES
    settings=(W/'leanqa0/prefs/init.txt').read_bytes()
    for axis,value in zip(('X','Y'),PROFILES[profile][:2]):
        settings,count=re.subn(rb'\[WINDOWED'+axis.encode()+rb':\d+\]',
                               f'[WINDOWED{axis}:{value}]'.encode(),settings)
        assert count==1
    put('prefs/init.txt',settings)
    return dst


def exported_seeds(data):
    """-gen echoes its command line, but exported seeds can be empty or a single byte."""
    seeds=re.findall(rb'\[((?:HISTORY_|NAME_|CREATURE_)?SEED):([^\]\r\n]*)\]',data)
    return {key.decode('ascii'):value.decode('ascii',errors='backslashreplace') for key,value in seeds}


def checkpoint(root, num, times):
    """Report the last observed output. History text alone is not a saved world."""
    if 'exported' in times and 'world_file' in times:
        return 'saved'
    if 'world_file' in times:
        return 'world-incomplete'
    if 'image_exported' in times or any(root.glob(f'region{num}-*-detailed.bmp')):
        return 'image'
    if any(root.glob(f'region{num}-*-world_history.txt')):
        return 'history'
    return 'parameters' if 'parameters' in times else 'startup'


def run(name,kind,num=24002,seed=95482,param='SMALL ISLAND',limit=320,template=None,years=None,
        fixed=None,fps=None,classic=False,profile='F'):
    root=fixture(name,kind,profile)
    assert digest(root/'Dwarf Fortress.exe')==GAMEHASH and (root/'prefs/portable.txt').is_file()
    assert all(t in (root/'prefs/init.txt').read_bytes() for t in (b'[SOUND:NO]',b'[MASTER_VOLUME:0]'))
    assert not list((root/'save').iterdir())
    assert not (root/'dfhooks_dfint.dll').exists()
    if classic:
        init=root/'prefs/init.txt'
        data=init.read_bytes()
        assert data.count(b'[USE_CLASSIC_ASCII:NO]')==1
        init.write_bytes(data.replace(b'[USE_CLASSIC_ASCII:NO]',b'[USE_CLASSIC_ASCII:YES]'))
    if fps is not None:
        assert 10<=fps<=100
        init=root/'prefs/init.txt'
        data,count=re.subn(rb'\[G_FPS_CAP:\d+\]',f'[G_FPS_CAP:{fps}]'.encode('ascii'),init.read_bytes())
        assert count==1
        init.write_bytes(data)
    if template:
        if not template.isalnum():
            raise ValueError('Expected another test case name')
        source=LAB/template
        meta=json.loads((source/'qa/generation.json').read_text('utf8'))
        assert meta['param']==param and 'exported' in meta['times']
        data=(source/f"region{meta['world']}-world_gen_param.txt").read_bytes()
        data=data[data.index(b'[WORLD_GEN]'):]
        name_tag=b'[TITLE:'+param.encode('ascii')+b']'
        assert data.count(name_tag)==1
        param='DFRUTEST'
        data=data.replace(name_tag,b'[TITLE:DFRUTEST]')
        if years:
            assert 1<=years<=250 and data.count(b'[END_YEAR:250]')==1
            data=data.replace(b'[END_YEAR:250]',f'[END_YEAR:{years}]'.encode('ascii'))
        if fixed is not None:
            assert fixed.isascii() and fixed.isalnum() and len(fixed)<24
            data,count=re.subn(rb'\[((?:HISTORY_|NAME_|CREATURE_)?SEED):[^\]\r\n]*\]',
                lambda m:b'['+m[1]+b':'+fixed.encode('ascii')+b']',data)
            assert count==4 and set(exported_seeds(data).values())=={fixed}
        (root/'prefs/world_gen.txt').write_bytes(data)
    env=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',
             SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS='0',DFHACK_DISABLE_CONSOLE='1',DFHACK_HEADLESS='1',
             TEMP=str(root/'temp'),TMP=str(root/'temp'),APPDATA=str(root/'user'),LOCALAPPDATA=str(root/'user'))
    info=subprocess.STARTUPINFO()
    info.dwFlags|=subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow=subprocess.SW_HIDE
    world=root/f'save/region{num}/world.dat'
    out=root/'qa'
    times={}
    start=time.monotonic()
    def observe():
        log=root/'gamelog.txt'
        try:
            data=log.read_bytes() if log.is_file() else b''
        except PermissionError:
            return
        for step,found in [('started',b'World generation initiated.' in data),
                           ('parameters',b'parameter set located successfully.' in data),
                           ('world_file',world.exists() and world.stat().st_size>0),
                           ('image_exported',b'World image, detailed image and info exported.' in data),
                           ('exported',b'World exported.' in data)]:
            if found and step not in times:
                times[step]=round(time.monotonic()-start,2)
    with socket.socket() as reserve,(out/'console.log').open('wb') as log:
        reserve.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        reserve.bind(('127.0.0.1',0))
        port=reserve.getsockname()[1]
        if kind in ('dfhack','full'):
            savejson(root/'dfhack-config/remote-server.json',{'allow_remote':False,'port':port})
            env['DFHACK_PORT']=str(port)
        proc=subprocess.Popen([root/'Dwarf Fortress.exe','-gen',str(num),str(seed),param],cwd=root,
            stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,env=env,startupinfo=info,
            creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS)
        print(name,kind,num,seed,param,proc.pid,flush=True)
        while proc.poll() is None:
            observe()
            if time.monotonic()-start > limit:
                proc.terminate()
                proc.wait(timeout=12)
                rc='timeout'
                break
            time.sleep(.25)
        else:
            rc=proc.returncode
    observe()
    actual=root/f'region{num}-world_gen_param.txt'
    recorded=exported_seeds(actual.read_bytes()) if actual.exists() else None
    result=dict(kind=kind,profile=profile,world=num,param=param,seed=seed,template=template,years=years,fixed=fixed,fps=fps,classic=classic,
                exported_seeds=recorded,rc=rc,elapsed=round(time.monotonic()-start,2),
                times=times,world_size=world.stat().st_size if world.exists() else 0,
                checkpoint=checkpoint(root,num,times),
                exports=sorted(p.name for p in root.glob('region*') if p.is_file()))
    savejson(out/'generation.json',result)
    print(name,rc,times,result['world_size'],recorded,flush=True)
    return rc==0 and 'exported' in times and result['world_size']>0


def attempt(name, kind, num, seed, param, *, retry_classic=False, classic=False, **settings):
    if classic and retry_classic:
        raise ValueError('A classic run cannot fall back to itself')
    if run(name, kind, num, seed, param, classic=classic, **settings):
        return True
    if not retry_classic:
        return False
    second = name + 'Classic'
    print(f'{name} failed. Keeping its logs. Generating a different world in {second}.', flush=True)
    return run(second, kind, num, seed, param, classic=True, **settings)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label')
    parser.add_argument('variants',choices=CASES,nargs='+')
    parser.add_argument('--pocket',action='store_true')
    parser.add_argument('--profile',choices=('F','Q'),default='F',
                        help='Window size in the isolated copy. F = 1920x1080, Q = 2560x1440.')
    parser.add_argument('--seed',type=int)
    parser.add_argument('--id',type=int,default=24002)
    parser.add_argument('--template',help='Use exported settings from a successful local case')
    parser.add_argument('--years',type=int)
    parser.add_argument('--fixed',help='Supply each of the four text seeds in a test template')
    parser.add_argument('--fps',type=int,help='Limit graphics FPS in this test copy only')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--classic',action='store_true',help='Use classic display in this isolated copy')
    mode.add_argument('--retry-classic',action='store_true',
                      help='After a failed export try once in a new classic fixture. The history can differ.')
    a=parser.parse_args()
    if (a.years or a.fixed is not None) and not a.template:
        parser.error('Use --template to customise the end year or text seed')
    param='POCKET ISLAND' if a.pocket else 'SMALL ISLAND'
    seed=a.seed if a.seed is not None else (87917 if a.pocket else 95482)
    results=[attempt(a.label+k,k,a.id,seed,param,template=a.template,years=a.years,retry_classic=a.retry_classic,
                 fixed=a.fixed,fps=a.fps,classic=a.classic,profile=a.profile) for k in a.variants]
    sys.exit(not all(results))
