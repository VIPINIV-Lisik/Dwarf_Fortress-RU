from common import *
import subprocess, time, socket, argparse
QA=W/'uitest'
def folder(world):
    return W/('uitest'+(str(world) if world!=20701 else ''))
def prep(game,world,local,lean=False):
    assert QA.resolve().is_relative_to(W)
    if not QA.exists():
        def skip(d,files):
            return [n for n in files if n in ('temp','save','user','df-ru','gamelog.txt','errorlog.txt') or n.startswith('region')]
        shutil.copytree(TEST,QA,ignore=skip)
    z=W/'dfhack-test.zip'
    assert digest(z)=='8197508be6d953d569d46a4b67edc468d2f68b8858315136dcf9a4312b20a113'
    if not (QA/'hack/dfhooks_dfhack.dll').exists():
        with zipfile.ZipFile(z) as archive:
            for i in archive.infolist():
                if lean:
                    from runtime import runtime_file
                    if not runtime_file(i.filename):continue
                assert (QA/i.filename).resolve().is_relative_to(QA)
                archive.extract(i,QA)
    if world==91:
        path=W/'QAone/DF-RU-53.18/Game/save/region1'
        assert (path/'world.sav').is_file(),path
        if not (QA/'save'/path.name).exists():shutil.copytree(path, QA/'save'/path.name)
    elif world:
        path=TEST/'save'/('region'+str(world))
        if not path.is_dir():path=W/'test-test/save'/path.name
        assert (path/'world.dat').is_file(),path
        if not (QA/'save'/path.name).exists():shutil.copytree(path, QA/'save'/path.name)
    root=BUILD if game=='build' else BASE
    if game!='vanilla':
        for p in root.rglob('*'):
            if not p.is_file():continue
            r=p.relative_to(root)
            if r.parts[0] not in ('df-ru','data','dfhooks_dfru.dll') or p.suffix=='.log':continue
            dst=QA/r
            dst.parent.mkdir(exist_ok=True,parents=True)
            if not dst.exists() or digest(p)!=digest(dst):shutil.copyfile(p,dst)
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
def run(trial,limit):
    assert QA.resolve().is_relative_to(W) and (QA/'prefs/portable.txt').is_file()
    assert digest(QA/'Dwarf Fortress.exe')==GAMEHASH and (QA/'prefs/init.txt').read_bytes().find(b'[SOUND:NO]')>=0
    assert digest(QA/'dfhooks.dll')=='82740287f72c772d0d5a907bb2bc6c46baee50689a78ecc1dff21c231c169d19'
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
        try: rc=proc.wait(timeout=limit)
        except subprocess.TimeoutExpired:
            proc.terminate();proc.wait(timeout=12);rc='probe-timeout'
    summary=dict(trial=trial,rc=rc,elapsed=round(time.monotonic()-start,2))
    print(summary)
    for p in (QA/'qa').glob('*.txt'):
        if p.stat().st_mtime>start_wall or p.name=='plan.txt':shutil.copyfile(p,out/p.name)
    for n in ['stdout.log','stderr.log','errorlog.txt','gamelog.txt','df-ru/hook.log']:
        p=QA/n
        if p.exists():shutil.copyfile(p,out/p.name)
    print((QA/'qa/status.txt').read_text('utf8', errors='replace')[-660:])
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
    a.add_argument('--trial',required=True)
    a.add_argument('--plan',default='snap menu')
    a.add_argument('--file',default='')
    a.add_argument('--limit',type=int,default=400)
    args=a.parse_args()
    QA=folder(args.world)
    if args.lean:QA=W/('leanqa'+str(args.world))
    if args.fresh:
        assert args.lean and not args.world and re.fullmatch('[A-Za-z0-9]+',args.trial)
        QA=W/('leanqa_empty_'+args.trial)
        assert not QA.exists()
    start_wall=time.time()-0.1
    prep(args.game,args.world,args.local,args.lean)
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
    if args.file:
        assert args.file.isalnum()
        args.plan=(W/'testplans'/(args.file+'.txt')).read_text('ascii')
    write(QA/'qa/plan.txt',args.plan.replace(';','\n')+'\n')
    run(args.trial,args.limit)
