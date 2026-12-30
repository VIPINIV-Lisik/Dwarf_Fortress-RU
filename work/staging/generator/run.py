"""Temporary read-only DFHack diagnostics on an isolated SDL dummy test instance only."""
from pathlib import Path
import sys
import time
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from common import *
import screens

def main(n,world,limit,menu=None,*,subjects=False):
    assert 1<=n<=100 and 90<=limit<=1400
    generated=menu and world!=0
    assert (world in (0,24002,24001,24150) if menu else world in (20701,20816,20832,20833,91))
    assert HERE==W/'staging/generator'
    trial=f'tryGenAccess{n}'
    target=W/'screens'/trial
    assert not target.exists(),target
    if generated:
        assert re.fullmatch('[a-zA-Z0-9]+',menu)
        source=W/'staging/world-check'/menu
        meta=json.loads((source/'qa/generation.json').read_text('utf8'))
        assert meta['world']==world and 'exported' in meta['times']
        saved=source/f'save/region{world}'
        assert (saved/'world.dat').stat().st_size==meta['world_size']>0
        qa=W/('leanqa_world_'+menu)
    else:
        saved=screens.menu_save(menu) if menu else None
        qa=W/(f'leanqa_menu_{menu}_ru_inspect' if menu else f'leanqa{world}')
    screens.QA=qa
    assert qa.resolve()==qa
    if (generated or subjects) and (qa/'qa/status.txt').exists():
        assert read(qa/'qa/status.txt').strip().endswith('test finished'),'QA bench is busy'
    if qa.is_dir() and (qa/'Dwarf Fortress.exe').exists():
        assert (qa/'prefs/portable.txt').is_file()
    # The disposable runtime and copied worlds may have been cleaned up.
    screens.prep('build',world,True,True,saved)
    assert (qa/'prefs/portable.txt').is_file()
    if saved:assert digest(qa/'save'/saved.name/'world.dat')==digest(saved/'world.dat')
    def savedata():return {s.relative_to(qa).as_posix():digest(s) for region in (qa/'save').glob('region*') for s in region.rglob('*') if s.is_file() and s.name != 'events-dfhack.log'}
    before=savedata()
    assert before and any(s.endswith(('world.dat','world.sav')) for s in before)
    script=30 if generated or subjects else n
    plan=(HERE/f'plan{script}.txt').read_text('ascii').strip()+'\n'
    assert plan.endswith('quit\n') and 'inspector ' in plan
    assert not any(re.search('save|export',r.lower()) for r in plan.splitlines())
    init=qa/'prefs/init.txt'
    old=init.read_bytes()
    source=qa/'hack/scripts/ru-screen-test.lua'
    base=source.read_bytes()
    insert=b"""    elseif op=='inspector' then
      assert(os.getenv('SDL_VIDEODRIVER')=='dummy' and os.getenv('SDL_AUDIODRIVER')=='dummy')
      local inspect=assert(loadfile('qa/test-generator-read.lua'))()
      inspect(t[2],t[3],report_file)
      log('inspected '..t[2]..' '..(t[3] or '-'))
"""
    marker=b"    elseif op=='quit' then"
    assert base.count(marker)==1
    try:
        write(init,re.sub(r'\[WINDOWEDY:\d+\]','[WINDOWEDY:800]',re.sub(r'\[WINDOWEDX:\d+\]','[WINDOWEDX:1280]',old.decode('ascii'))))
        source.write_bytes(base.replace(marker,insert+marker))
        probe=qa/'qa/test-generator-read.lua'
        probe.write_bytes(enc((HERE/'inspect.lua').read_text('utf8')))
        screens.start_wall=time.time()-.1
        write(qa/'qa/plan.txt',plan)
        screens.run(trial,limit)
        assert before==savedata(),'Unexpected test save change'
        print('Test world save hashes unchanged:',len(before))
        savejson(target/'audit.json',{'world':menu or world,'unchanged_test_save_files':len(before),'scope':'save/region*/ excluding events-dfhack.log','probe':digest(probe),'build':digest(BUILD/'df-ru/phrases.txt')})
        write(target/'source.lua',(HERE/'inspect.lua').read_text('utf8'))
        status=read(target/'status.txt')
        errors=[s for s in read(target/'stderr.log').split('\n') if re.search('ru-local:|ru-view:|stack traceback:',s)]
        assert status.strip().endswith('test finished') and 'ERROR' not in status and 'timed out' not in status and not errors,(status[-275:],errors[:2])
        assert json.loads((target/'summary.json').read_text('utf8'))['rc']==666
        print('QA completed',trial)
    finally:
        source.write_bytes(base)
        init.write_bytes(old)
if __name__=='__main__':
    options=sys.argv[4:]
    main(*map(int,sys.argv[1:4]),*(s for s in options if s!='--subjects'),subjects='--subjects' in options)
