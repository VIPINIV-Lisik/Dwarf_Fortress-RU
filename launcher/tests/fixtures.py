"""Own a single Lab.exe installation from creation through successful teardown."""
from contextlib import contextmanager
import os
from pathlib import Path
import shutil
import stat
import subprocess
from uuid import uuid4

HERE = Path(__file__).resolve().parents[1]
OUTPUT = HERE / 'test-output'


class Fixture:
    def __init__(self, mode, game):
        if mode not in ('clean', 'legacy', 'smoke'):
            raise ValueError(mode)
        suffix = str(uuid4().int)[:9] if mode == 'smoke' else uuid4().hex[:8]
        self.tag = mode + suffix
        self.path = OUTPUT / self.tag
        self.game = game

    def run(self, operation, archive=None):
        cmd = [HERE / 'bin/Lab.exe', operation, self.tag, archive or self.game]
        result = subprocess.run(cmd, cwd=HERE, timeout=420 if archive else 240)
        expected = 82 if operation in ('crash', 'crash-delete') else 0
        if result.returncode != expected:
            raise RuntimeError(f'{operation}: got {result.returncode}, expected {expected}')

    def _remove(self):
        # Refuse redirected paths even if the test application created them.
        if self.path.parent != OUTPUT or self.path.resolve(strict=True) != self.path:
            raise RuntimeError(f'Unexpected test directory: {self.path}')
        def fail(error):
            raise error
        for root, dirs, names in os.walk(self.path, onerror=fail):
            for name in dirs + names:
                entry = Path(root) / name
                if getattr(entry.lstat(), 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                    raise RuntimeError(f'Unexpected link in fixture: {entry}')
        marker = self.path / 'steamapps/common/Dwarf Fortress/save/region777/world.sav'
        if marker.read_bytes() != b'Fixture only, do not overwrite. save/region777/world.sav':
            raise RuntimeError(f'Invalid Lab marker: {marker}')
        shutil.rmtree(self.path)


@contextmanager
def fixture(mode, game, *, keep=False):
    lab = Fixture(mode, game)
    if OUTPUT.resolve() != OUTPUT:
        raise RuntimeError(f'Redirected Lab output: {OUTPUT}')
    lab.path.mkdir(parents=True, exist_ok=False)
    print('Fixture', lab.tag, flush=True)
    try:
        lab.run('prepare' if mode == 'legacy' else 'prepare-clean')
        yield lab
        if not keep:
            lab._remove()
    finally:
        if lab.path.exists():
            print('Retained fixture', lab.path, flush=True)
