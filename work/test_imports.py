"""Import checks and translation modules without applying edits or running scenarios."""
from importlib import import_module
from pathlib import Path


WORK = Path(__file__).resolve().parent


def check():
    tests = [p for p in sorted(WORK.glob('test_*.py')) if p.name != Path(__file__).name]
    edits = sorted((WORK / 'edits').glob('*.py'))
    for path in tests + edits:
        name = '.'.join(path.relative_to(WORK).with_suffix('').parts)
        module = import_module(name)
        if Path(module.__file__).resolve() != path:
            raise ImportError(f'{name} resolved outside {WORK}')
        if path.parent == WORK / 'edits' and not path.name.startswith('_'):
            if not callable(getattr(module, 'apply', None)):
                raise TypeError(f'{name} has no apply()')
    print(f'Loaded {len(tests)} test modules and {len(edits)} translation modules')


if __name__ == '__main__':
    check()
