"""Repeatable local integration checks. No GUI or live Steam session is required."""

import argparse
import subprocess
import sys
from pathlib import Path

from fixtures import fixture

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pack import GAME, HERE, sha


def test(game,quick,previous=None,output_dir=None,keep_fixtures=False):
    game=game.resolve(strict=True)
    if isinstance(previous,Path):
        previous=[previous]
    archives=[path.resolve(strict=True) for path in previous or ()]
    if not all(path.is_file() for path in archives):
        raise SystemExit('Expected a previous ru.zip')
    if sha((game/'Dwarf Fortress.exe').read_bytes())!=GAME:
        raise SystemExit('Expected Dwarf Fortress 53.18 for Windows x64, Steam build 27449225')
    output_args=['--output-dir',output_dir.resolve()] if output_dir else []
    subprocess.run([sys.executable,HERE/'build.py','--preview',*output_args],check=True,cwd=HERE)
    cases = {
        'legacy': 'ui install uninstall' if quick else 'ui update resilience crash recover install repair crash-delete recover uninstall',
        'clean': 'install uninstall' if quick else 'install uninstall install external',
    }
    for mode, operations in cases.items():
        with fixture(mode, game, keep=keep_fixtures) as lab:
            for path in archives:
                print('Upgrade from',path,flush=True)
                lab.run('upgrade', path)
            for op in operations.split():
                lab.run(op)
    print('Checks passed.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('game',type=Path)
    p.add_argument('--quick',action='store_true')
    p.add_argument('--keep-fixtures',action='store_true',help='Retain successful Lab installations for inspection')
    p.add_argument('--output-dir',type=Path,help='Build the launcher in a separate directory for testing')
    p.add_argument('--previous',type=Path,action='append',help='Test an earlier ru.zip, upgrade and rollback. Repeat for multiple versions.')
    a=p.parse_args()
    test(a.game,a.quick,a.previous,a.output_dir,a.keep_fixtures)
