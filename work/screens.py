import argparse
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import time
import zipfile
from pathlib import Path

from common import BASE, BUILD, GAMEHASH, REP, TEST, W, digest, enc, read, savejson, write
from history_rows import PAGE, write_pages

QA=W/'uitest'


def read_plan(name):
    """Keep the original run name even when several runs share their steps."""
    root = W / 'testplans'
    if not re.fullmatch(r'[A-Za-z0-9_-]+', name):
        raise ValueError(f'Invalid plan name: {name}')
    path = root / (name + '.txt')
    if not path.is_file():
        aliases = (root / 'aliases.tsv').read_text('ascii').splitlines()
        target = dict(line.split('\t') for line in aliases).get(name)
        if target and re.fullmatch(r'[A-Za-z0-9_-]+', target):
            path = root / (target + '.txt')
    return path.read_text('ascii')


def verify_overlay(folder):
    """A completed input script can still be running without the translation."""
    for filename in ('stderr.log','capture.log'):
        path=folder/filename
        if not path.is_file():
            continue
        for row in path.read_bytes().split(b'\n'):
            if re.search(rb'(?:ru-(?:local|view)(?:\.lua:\d+)?: |df-ru/adaptation/[^\r\n]+\.lua:\d+: )',row):
                raise RuntimeError(f'{path}: {row.decode("utf8",errors="replace")}')

def verify_finished(folder):
    """A failed action can be followed by a successful quit in the same plan."""
    status=(folder/'status.txt').read_text('utf8',errors='replace')
    errors=[line for line in status.splitlines() if line.startswith(('ERROR ','timed out'))]
    summary=json.loads((folder/'summary.json').read_text('utf8'))
    if errors or not status.rstrip().endswith('test finished') or summary['rc']!=666:
        label=errors[0] if errors else status.rstrip()[-170:]
        raise RuntimeError(f'{folder.name}: incomplete capture ({summary["rc"]}) {label}')

def legend_counts(trial):
    assert trial.isalnum()
    home=read(W/'screens'/trial/'homeL.txt').split('\n')
    return (0,*(int(home[16+3*i].split()[-1]) for i in range(1,10)))

def legend_plan(counts,sections=None,pages=None,wide=False):
    """Recreate a Legends walk at 160 or 192 columns from an existing index."""
    plan=read_plan('inspectEnglish').split('tab 0')[0].splitlines()
    # The menu and index are centred. Entries in the opened list stay left aligned.
    offset=16 if wide else 0
    if wide:
        plan=[re.sub(r'^click (\d+) ',lambda m:'click '+str(int(m[1])+offset)+' ',s) for s in plan]
    if counts[1]>5000:
        plan=[s.replace('choose_game_type 420','choose_game_type 9000').replace('legends/Default 420','legends/Default 9000') for s in plan]
        plan.insert(plan.index('snap homeL'),'wait 350')
    for i in range(9,0,-1):
        if sections and i not in sections:
            continue
        if pages and i not in pages:
            continue
        n=counts[i]
        if not n:
            continue
        mode={6:12,7:6}.get(i,i)
        # The tab changes before the previous category has been repainted.
        # Let both the home grid and the section heading settle before capture.
        plan.extend(['tab 0','wait 16',f'snap homeAt{i}',f'click {55+offset} {15+3*i}','wait 36',f'snap listL{i}'])
        for j in (sorted(pages[i]) if pages else range(n)):
            if not 0<=j<n:
                raise ValueError((i,j,n))
            pos=max(0,min(j//17*17,n-17))
            plan.append(f'legpos {mode} {pos}')
            if j%17==0 or j==n-1:
                plan.append(f'snap L{i}at{pos}i{j}')
            plan.extend([f'click 9 {13+3*(j-pos)}',f'legend lex{i}p{j} {mode} {j}'])
            if pages or j==0 or j==n-1:
                plan.append(f'snap opened{i}p{j}')
    return '\n'.join(plan+['quit'])

def folder(world):
    return W/('uitest'+(str(world) if world!=20701 else ''))
def menu_save(name):
    assert re.fullmatch('gameWorld[0-9]+[A-Za-z0-9]+',name)
    info=json.loads((REP/f'world-{name}.json').read_text('utf8'))
    saved=(W/info['file']).parent
    assert saved.parent==W/f'leanqa_empty_{name}/save' and re.fullmatch(r'region\d+',saved.name)
    assert saved.resolve()==saved and digest(saved/'world.dat')==info['world_sha256']
    return saved
def prep(game,world,local,lean=False,generated=None):
    assert QA.resolve().is_relative_to(W)
    # Older lean captures may retain only the save, preferences and QA records.
    # Recreate the disposable runtime without overwriting those files.
    lean_bench=lean and QA.parent==W and QA.name.startswith('leanqa')
    if not QA.exists() or (lean_bench and not (QA/'Dwarf Fortress.exe').exists()):
        def skip(d,files):
            dest=QA/Path(d).relative_to(TEST)
            return [n for n in files if n in ('temp','save','user','df-ru','gamelog.txt','errorlog.txt')
                    or n.startswith('region') or (dest/n).exists()]
        shutil.copytree(TEST,QA,ignore=skip,dirs_exist_ok=True)
    z=W/'dfhack-test.zip'
    assert digest(z)=='8197508be6d953d569d46a4b67edc468d2f68b8858315136dcf9a4312b20a113'
    if not (QA/'hack/dfhooks_dfhack.dll').exists():
        with zipfile.ZipFile(z) as archive:
            for i in archive.infolist():
                if lean:
                    from runtime import runtime_file
                    if not runtime_file(i.filename):
                        continue
                assert (QA/i.filename).resolve().is_relative_to(QA)
                archive.extract(i,QA)
    if world==91:
        path=W/'QAone/DF-RU-53.18/Game/save/region1'
        assert (path/'world.sav').is_file(),path
        if not (QA/'save'/path.name).exists():
            shutil.copytree(path, QA/'save'/path.name)
    elif generated:
        assert generated.resolve().is_relative_to(W/'staging/world-check') or (
            generated.resolve()==generated and generated.parents[2]==W and generated.parent.name=='save'
            and re.fullmatch('leanqa_empty_gameWorld[0-9]+[A-Za-z0-9]+',generated.parents[1].name))
        target=QA/'save'/generated.name
        if not target.is_dir():
            shutil.copytree(generated,target)
        assert digest(target/'world.dat')==digest(generated/'world.dat')
    elif world:
        path=TEST/'save'/('region'+str(world))
        if not path.is_dir():
            path=W/'test-test/save'/path.name
        assert (path/'world.dat').is_file(),path
        if not (QA/'save'/path.name).exists():
            shutil.copytree(path, QA/'save'/path.name)
    root=BUILD if game=='build' else BASE
    if game!='vanilla':
        for p in root.rglob('*'):
            if not p.is_file():
                continue
            r=p.relative_to(root)
            if r.parts[0] not in ('df-ru','data','dfhooks_dfru.dll') or p.suffix=='.log':
                continue
            dst=QA/r
            dst.parent.mkdir(exist_ok=True,parents=True)
            if not dst.exists() or digest(p)!=digest(dst):
                shutil.copyfile(p,dst)
    for init in ('default.dfhack.init','default.onLoad.init','default.onMapLoad.init'):
        write(QA/'dfhack-config/init'/init,'# Test with DFHack defaults disabled\n')
    (QA/'hack/scripts').mkdir(exist_ok=True,parents=True)
    if local:
        code=read(BUILD/'hack/scripts/ru-local.lua')
        code=code.replace("local version=tostring(dfhack.getDFVersion())","local version=tostring(dfhack.getDFVersion())\ndfhack.printerr('RUQA version '..version)").replace('local function setup(scr)','local setup_once=true\nlocal function setup(scr)\n    if setup_once then dfhack.printerr("RUQA setup") setup_once=false end').replace('local function setbox(box,v,width)','local function setbox(box,v,width)\n    dfhack.printerr("RUQA translate "..#v)')
        (QA/'hack/scripts/ru-local.lua').write_bytes(enc(code))
    write(QA/'dfhack-config/init/dfhack.init',('ru-local\n' if local else '')+'ru-screen-test\n')
    shutil.copyfile(W/'screen_test.lua',QA/'hack/scripts/ru-screen-test.lua')
    if local and (BUILD/'hack/scripts/ru-view.lua').is_file():
        for r in ['hack/scripts/ru-view.lua','dfhack-config/overlay.json']:
            shutil.copyfile(BUILD/r,QA/r)
        if (QA/'hack/scripts/ru-qa-label.lua').exists():
            (QA/'hack/scripts/ru-qa-label.lua').write_text('-- Disabled test fixture.\n','ascii')
    (QA/'qa').mkdir(exist_ok=True)
    (QA/'temp').mkdir(exist_ok=True)
    (QA/'user').mkdir(exist_ok=True)
def collect_frames(bench,out,started,completed):
    """Keep finished Legends pages once. Other probes still read the live QA folder."""
    move_pages=(completed and bench.parent==W and
                bench.name.startswith(('leanqa_menu_', 'leanqa_world_')))
    if move_pages and (out.parent!=W/'screens' or out.resolve()!=out or (bench/'qa').resolve()!=bench/'qa'):
        raise ValueError('Unexpected capture path')
    pages=[]
    for path in (bench/'qa').glob('*.txt'):
        if path.name!='plan.txt' and path.stat().st_mtime<=started:
            continue
        dest=out/path.name
        if move_pages and PAGE.fullmatch(path.name) and not path.is_symlink():
            path.rename(dest)
            pages.append(dest)
        else:
            shutil.copyfile(path,dest)
    if pages:
        write_pages(out,pages)
        for path in pages:
            path.unlink()

def run(trial,limit,*,english_control=False):
    assert QA.resolve().is_relative_to(W) and (QA/'prefs/portable.txt').is_file()
    assert digest(QA/'Dwarf Fortress.exe')==GAMEHASH and (QA/'prefs/init.txt').read_bytes().find(b'[SOUND:NO]')>=0
    assert digest(QA/'dfhooks.dll')=='82740287f72c772d0d5a907bb2bc6c46baee50689a78ecc1dff21c231c169d19'
    if english_control:
        assert QA.parent==W/'staging/world-check' and QA.resolve()==QA
        assert not any((QA/r).exists() for r in ('dfhooks_dfru.dll','df-ru','hack/scripts/ru-local.lua'))
        assert digest(QA/'hack/dfhooks_dfhack.dll')=='7c66918e6610afc26f0d4a87d5a5c1453c16424f52a8723208cbd1dd00bc5925'
    else:
        assert digest(QA/'dfhooks_dfru.dll')==digest(BASE/'dfhooks_dfru.dll')
    assert trial.isalnum()
    out=W/'screens'/trial
    out.mkdir(exist_ok=False,parents=True)
    write(QA/'qa/status.txt','')
    start=time.monotonic()
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as reserve, (out/'capture.log').open('wb') as log:
        reserve.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        reserve.bind(('127.0.0.1',0))
        port=str(reserve.getsockname()[1])
        savejson(QA/'dfhack-config/remote-server.json',{'allow_remote':False,'port':int(port)})
        env=dict(os.environ,SDL_VIDEODRIVER='dummy',SDL_AUDIODRIVER='dummy',SDL_RENDER_DRIVER='software',SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS='0',DFHACK_PORT=port,DFHACK_DISABLE_CONSOLE='1',DFHACK_HEADLESS='1',TEMP=str(QA/'temp'),TMP=str(QA/'temp'),APPDATA=str(QA/'user'),LOCALAPPDATA=str(QA/'user'))
        si=subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow=subprocess.SW_HIDE
        proc=subprocess.Popen([str(QA/'Dwarf Fortress.exe')],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,env=env,cwd=QA,creationflags=subprocess.CREATE_NO_WINDOW|subprocess.BELOW_NORMAL_PRIORITY_CLASS,startupinfo=si)
        print('DF SDL-dummy test',proc.pid,'trial',trial,flush=True)
        try:
            rc=proc.wait(timeout=limit)
        except subprocess.TimeoutExpired:
            proc.terminate()
            proc.wait(timeout=12)
            rc='probe-timeout'
    summary=dict(trial=trial,rc=rc,elapsed=round(time.monotonic()-start,2))
    print(summary)
    status_path=QA/'qa/status.txt'
    status=status_path.read_text('utf8', errors='replace') if status_path.is_file() else ''
    collect_frames(QA,out,start_wall,rc==666 and status.rstrip().endswith('test finished'))
    for n in ['stdout.log','stderr.log','errorlog.txt','gamelog.txt','df-ru/hook.log']:
        p=QA/n
        if p.exists():
            shutil.copyfile(p,out/p.name)
    if not status_path.is_file():
        raise FileNotFoundError(status_path)
    print(status[-660:])
    savejson(out/'summary.json',summary)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--game',default='base',choices=['base','build'])
    a.add_argument('--local',action='store_true')
    a.add_argument('--lean',action='store_true')
    a.add_argument('--fresh',action='store_true',help='Use a new empty QA directory for first launch')
    a.add_argument('--x',type=int,default=1280)
    a.add_argument('--y',type=int,default=800)
    a.add_argument('--labels',action='store_true')
    a.add_argument('--verify-stock',action='store_true')
    a.add_argument('--plain',action='store_true')
    a.add_argument('--world',type=int,default=20701)
    a.add_argument('--generated',help='Use a saved test world from work/world_check.py')
    a.add_argument('--menu-source',help='Open a copy of the isolated world checked by test_menu_world.py')
    a.add_argument('--trial',required=True)
    a.add_argument('--plan',default='snap menu')
    a.add_argument('--file',default='')
    a.add_argument('--finish',action='store_true',help='Quit after the last step of an older interactive plan')
    a.add_argument('--index-from',help='Walk every Legends page using an existing homeL capture')
    a.add_argument('--verify-local',action='store_true',help='Check the portable save location and loaded region before replaying Legends')
    a.add_argument('--legend-facts',nargs='+',choices=('aliases','inlays'),
                   help='Record the original world facts alongside a local Legends replay')
    cap=a.add_mutually_exclusive_group()
    cap.add_argument('--legend-fps',type=int,choices=(16,48,96),help='Temporary graphics frame cap for the local Legends replay')
    cap.add_argument('--frame-cap',type=int,choices=(16,48,96),help='Temporary graphics frame cap in an isolated lean test')
    a.add_argument('--sections',type=int,nargs='+',choices=range(1,10),help='Limit a diagnostic walk to selected list IDs')
    a.add_argument('--pages',nargs='+',help='Inspect individual Legends entries such as lex2p31 lex1p412')
    a.add_argument('--menu-years',type=int,choices=(5,50,100,250,500),help='Generate and reopen a world in the fresh test menu')
    a.add_argument('--limit',type=int,default=400)
    args=a.parse_args()
    if args.verify_local and not (args.index_from and args.lean):
        a.error('--verify-local needs --index-from and --lean')
    if args.legend_facts and not (args.index_from and args.lean and args.local):
        a.error('--legend-facts needs --index-from, --lean and --local')
    if args.legend_fps and not (args.index_from and args.lean):
        a.error('--legend-fps needs --index-from and --lean')
    if args.frame_cap and not args.lean:
        a.error('--frame-cap needs --lean')
    pages={}
    if args.pages:
        if not args.index_from or args.sections:
            a.error('--pages needs --index-from without --sections')
        for key in args.pages:
            m=re.fullmatch(r'lex([1-9])p([0-9]+)',key)
            if not m:
                a.error('Invalid page name '+key)
            pages.setdefault(int(m[1]),set()).add(int(m[2]))
    QA=folder(args.world)
    if args.lean:
        QA=W/('leanqa'+str(args.world))
    generated=None
    if args.generated:
        assert args.lean and not args.fresh and args.generated.isalnum() and args.world>91
        source=W/'staging/world-check'/args.generated
        result=json.loads((source/'qa/generation.json').read_text('utf8'))
        assert result['world']==args.world and 'exported' in result['times']
        generated=source/f'save/region{args.world}'
        assert (generated/'world.dat').stat().st_size==result['world_size']>0
        QA=W/('leanqa_world_'+args.generated)
        # A long control capture and its localised counterpart must not
        # replace each other's plan, log or game files.
        if args.index_from and args.local:
            QA=QA.with_name(QA.name+'_ru')
        if pages:
            QA=QA.with_name(QA.name+'_inspect')
    if args.menu_source:
        name=args.menu_source
        assert args.lean and not args.fresh and not args.generated
        generated=menu_save(name)
        QA=W/('leanqa_menu_'+name+('_ru' if args.local else ''))
        if pages:
            QA=QA.with_name(QA.name+'_inspect')
    if args.fresh:
        assert args.lean and not args.world and re.fullmatch('[A-Za-z0-9]+',args.trial)
        QA=W/('leanqa_empty_'+args.trial)
        assert not QA.exists()
    start_wall=time.time()-0.1
    prep(args.game,args.world,args.local,args.lean,generated)
    if args.lean:
        assert 800<=args.x<=3000 and 600<=args.y<=1700
        data=(QA/'prefs/init.txt').read_text('ascii')
        if args.fresh:
            assert not (QA/'save').exists()
            (QA/'save').mkdir()
            data=re.sub(r'(\[[A-Z_]*VOLUME(?:_ADV)?:)[0-9]+',r'\g<1>0',data)
            data=re.sub(r'\[G_FPS_CAP:\d+\]','[G_FPS_CAP:48]',data)
            assert '[SOUND:NO]' in data and '[MASTER_VOLUME:0]' in data
        data=re.sub(r'\[WINDOWEDX:\d+\]','[WINDOWEDX:%s]'%args.x,data)
        data=re.sub(r'\[WINDOWEDY:\d+\]','[WINDOWEDY:%s]'%args.y,data)
        write(QA/'prefs/init.txt',data)
    if args.labels:
        p=QA/'hack/scripts/ru-view.lua'
        s=read(p).replace('local function draw_gear','local qaGear={}\nlocal function draw_gear')
        for marker in ('local dest=shown_title(unit.inventory[i].item,old,38)','local dest=shown_title(item,old,36)'):
            assert marker in s
            s=s.replace(marker,marker+"""
    if not qaGear[old] then
        dfhack.printerr('RUQA paint '..x..' '..(i or y)..' '..old..' -> '..tostring(dest))
        qaGear[old]=true
    end""")
        p.write_bytes(enc(s))
    if args.verify_stock:
        assert args.lean and args.local
        p=QA/'df-ru/adaptation/stock.lua'
        s=read(p)
        for marker in ('    local changed\n','            local raw=it.name','                changed=changed or i','    local idx=changed or 0'):
            assert s.count(marker)==1,marker
        s=s.replace('    local changed\n','    local changed\n    local qaCount,qaSame,qaNonNil=0,0,0\n')
        s=s.replace('            local raw=it.name','            local raw=it.name\n            local qaPtr,qaOn=it.set_pointer,it.on')
        s=s.replace('                changed=changed or i',"""                qaCount=qaCount+1
                if qaPtr then qaNonNil=qaNonNil+1 end
                if qaPtr==it.set_pointer and qaOn==it.on and it==items[i] then qaSame=qaSame+1 end
                changed=changed or i""")
        s=s.replace('    local idx=changed or 0',"""    dfhack.printerr('RUQA stock '..tostring(kind)..' '..n..' '..qaCount..' '..qaSame..' '..qaNonNil)
    local idx=changed or 0""")
        p.write_bytes(enc(s))
    if args.plain:
        db=QA/'df-ru/phrases.txt'
        db.write_bytes(b'\r\n'.join(x for x in db.read_bytes().splitlines() if not x.startswith(b'T\t'))+b'\r\n')
    if args.menu_years:
        assert args.fresh and not args.file and not args.index_from and args.x==1280 and args.y==800
        x=6+22*(5,50,100,250,500).index(args.menu_years)
        template=read_plan('gameWorld50')
        assert template.count('click 28 9')==1
        args.plan=template.replace('click 28 9',f'click {x} 9').replace('snap gen50',f'snap gen{args.menu_years}')
    if args.index_from:
        assert not args.file and args.world>91
        args.plan=legend_plan(legend_counts(args.index_from),args.sections,pages,wide=(args.x,args.y)==(1920,1080))
        if args.verify_local:
            region=generated.name if generated else f'region{args.world}'
            assert re.fullmatch('region[0-9]+',region) and (QA/'save'/region/'world.dat').is_file()
            # Pick the physical test save even when the list also contains
            # other folders. Check the in-memory region before opening pages.
            args.plan,n=re.subn(r'^click (?:59|75) 36$',f'picklocal {region}',args.plan,count=1,flags=re.M)
            assert n==1 and args.plan.count('snap homeL')==1
            args.plan=args.plan.replace('snap homeL',f'savecheck {region}\nsnap homeL')
        if args.legend_facts:
            assert args.plan.count('snap homeL')==1
            dest=QA/'qa/legend_probe.lua'
            assert dest.resolve()==dest and dest.is_relative_to(W)
            assert not dest.exists() or dest.stat().st_nlink==1
            shutil.copyfile(W/'legend_probe.lua',dest)
            steps=['snap homeL']+['recordfacts '+x for x in dict.fromkeys(args.legend_facts)]
            args.plan=args.plan.replace('snap homeL','\n'.join(steps))
    if args.file:
        assert args.file.isalnum()
        args.plan=read_plan(args.file).rstrip('\r\n')
    if args.finish and not args.plan.strip().endswith('quit'):
        args.plan=args.plan.rstrip()+'\nquit'
    if 'samples facets ' in args.plan:
        from test_gem_items import fixture
        fixture(QA)
    if 'samples nature ' in args.plan:
        from test_natural_items import fixture
        fixture(QA)
    if 'mintprobe ' in args.plan:
        if 'mintprobe 69' in args.plan:
            # The archive suite replays 69 actual descriptions in a fixed order.
            # Keep the original and restored item out of the sample file.
            raw=read(W/'screens/playMintUnified110S/coinproof.txt').splitlines()
            samples=[row.split('\t')[2] for row in raw[1:-1]]
            assert len(samples)==len(set(samples))==69
            checksum=hashlib.sha256(enc('\n'.join(samples)+'\n')).hexdigest()
            assert checksum=='61f31229f4946be57a33836d39833ab0f65ccedc4398b9c4892be79d4ba9c085'
        else:
            from coin_samples import coin_samples
            samples=list(coin_samples())
        assert samples
        (QA/'qa/mint-cards.tsv').write_bytes(enc('\n'.join(samples)+'\n'))
    if 'winterprobe ' in args.plan:
        from test_winter import CARDS,JOURNAL
        (QA/'qa/winter-cards.tsv').write_bytes(enc('\n'.join(CARDS)+'\n'))
        if 'samples winter113 ' in args.plan:
            (QA/'qa/winter113.in').write_bytes(enc('\n'.join(JOURNAL)+'\n'))
    if 'samples shared114 ' in args.plan:
        from test_114_release import JOURNAL
        (QA/'qa/shared114.in').write_bytes(enc('\n'.join(JOURNAL)+'\n'))
    if 'samples observe114 ' in args.plan:
        from test_114_release import OBSERVATIONS
        (QA/'qa/observe114.in').write_bytes(enc('\n'.join(OBSERVATIONS)+'\n'))
    if 'samples native114 ' in args.plan:
        from test_114_release import native_messages
        (QA/'qa/native114.in').write_bytes(enc('\n'.join(native_messages())+'\n'))
    if 'samples action114 ' in args.plan:
        from test_114_release import action_messages
        (QA/'qa/action114.in').write_bytes(enc('\n'.join(action_messages())+'\n'))
    if 'samples travel114 ' in args.plan:
        from test_114_release import travel_messages
        (QA/'qa/travel114.in').write_bytes(enc('\n'.join(travel_messages())+'\n'))
    if 'samples impact114 ' in args.plan:
        from test_114_release import impact_messages
        (QA/'qa/impact114.in').write_bytes(enc('\n'.join(impact_messages())+'\n'))
    write(QA/'qa/plan.txt',args.plan.replace(';','\n')+'\n')
    if generated:
        path=QA/'save'/generated.name
        def hashes(p):
            return {f.relative_to(p):digest(f) for f in p.rglob('*') if f.is_file() and f.suffix!='.log'}
        initial=hashes(generated)
        assert initial==hashes(path)
    frame_cap=args.frame_cap or args.legend_fps
    if frame_cap:
        prefs=QA/'prefs/init.txt'
        original=prefs.read_bytes()
        adjusted,n=re.subn(rb'\[G_FPS_CAP:\d+\]',b'[G_FPS_CAP:%d]'%frame_cap,original)
        assert n==1
        try:
            prefs.write_bytes(adjusted)
            run(args.trial,args.limit)
        finally:
            prefs.write_bytes(original)
    else:
        run(args.trial,args.limit)
    if generated:
        assert initial==hashes(path)==hashes(generated)
        print('Verified unchanged world:',len(initial),'files')
    if args.game=='build' and args.local:
        verify_overlay(W/'screens'/args.trial)
    if args.finish:
        verify_finished(W/'screens'/args.trial)
