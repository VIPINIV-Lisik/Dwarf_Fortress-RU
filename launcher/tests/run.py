"""Repeatable local integration checks. No GUI or live Steam session is required."""
import argparse, subprocess, sys
from pathlib import Path
from uuid import uuid4
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
from pack import GAME,sha

def test(game,quick,previous=None,output_dir=None):
    game=game.resolve(strict=True)
    if isinstance(previous,Path):previous=[previous]
    archives=[path.resolve(strict=True) for path in previous or ()]
    if not all(path.is_file() for path in archives):
        raise SystemExit('Expected a previous ru.zip')
    if sha((game/'Dwarf Fortress.exe').read_bytes())!=GAME:
        raise SystemExit('Expected Dwarf Fortress 53.18 for Windows x64, Steam build 27449225')
    output_args=['--output-dir',output_dir.resolve()] if output_dir else []
    subprocess.run([sys.executable,HERE/'build.py','--preview',*output_args],check=True,cwd=HERE)
    lab=HERE/'bin/Lab.exe'
    output=HERE/'test-output'
    for mode,cases in [('legacy','prepare ui update resilience crash recover install repair crash-delete recover uninstall'),
                       ('clean','prepare-clean install uninstall install external')]:
        caseid=mode+uuid4().hex[:8]
        print('Fixture',caseid,flush=True)
        for op in cases.split():
            if quick and op not in ('prepare','ui','prepare-clean','install','uninstall'):continue
            p=subprocess.run([lab,op,caseid,game],cwd=HERE,timeout=240)
            expected=82 if op.startswith('crash') else 0
            if p.returncode!=expected:
                raise SystemExit(f'{op}: got {p.returncode}, expected {expected}')
            if op in ('prepare','prepare-clean'):
                for path in archives:
                    print('Upgrade from',path,flush=True)
                    subprocess.run([lab,'upgrade',caseid,path],cwd=HERE,timeout=420,check=True)
            if quick and op=='uninstall':break
    print('Checks passed. Local fixtures remain under',output)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('game',type=Path)
    p.add_argument('--quick',action='store_true')
    p.add_argument('--output-dir',type=Path,help='Build the launcher in a separate directory for testing')
    p.add_argument('--previous',type=Path,action='append',help='Test an earlier ru.zip, upgrade and rollback. Repeat for multiple versions.')
    a=p.parse_args()
    test(a.game,a.quick,a.previous,a.output_dir)
