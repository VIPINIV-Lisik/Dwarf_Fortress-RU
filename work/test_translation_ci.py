"""Checks that can run in a clean source checkout without the game or any saved world."""
from common import ROOT, W
from check_translation import check, flags, inspect
from localize import game_scripts


def syntax():
    # Also works in a source archive without .git. Do not recurse into local
    # game copies, captures or third-party tools.
    from lupa.lua53 import LuaRuntime

    folders = [W, W/'edits', W/'adaptation', W/'staging/generator',
               ROOT/'generator', ROOT/'launcher', ROOT/'launcher/tests']
    files = [p for folder in folders for p in folder.iterdir() if p.suffix in ('.py', '.lua')]
    lua = LuaRuntime(encoding=None)
    parse = lua.eval(b'function(s,path) assert(load(s,path,"t")) end')
    for path in files:
        if path.suffix == '.py':
            compile(path.read_bytes(), str(path), 'exec')
        elif path.parent != W/'adaptation':
            parse(path.read_bytes(), path.name.encode())
    scripts = game_scripts()
    if not scripts:
        raise ValueError('No Lua modules')
    print(f'{len(files)} source files, including {len(scripts)} game modules')


def regressions():
    for key in ('autosave ', 'autosave 1', 'autosave 2', 'autosave 3'):
        errors = []
        inspect('dictionary', [[key, 'автосохранение']], set(), set(), errors)
        assert not errors, errors
        inspect('exe_dict', [[key, 'автосохранение']], set(), set(), errors)
        assert len(errors) == 1 and 'save directory' in errors[0], key
    for key, value, issue in (
        ('acts with little determination', 'действует решительно', 'negation'),
        ('not available', 'доступно', 'negation'),
        ('without fuel', 'с топливом', 'negation'),
        ('Never watches', 'Следит', 'negation'),
        ('I cannot fly.', 'Я летаю.', 'negation'),
        ('No access', 'Доступ разрешён', 'negation'),
        ('Nobody is here.', 'Здесь кто-то есть.', 'negation'),
        ('There is nothing here.', 'Здесь что-то есть.', 'negation'),
        ('Rarely hesitates.', 'Часто колеблется.', 'negation'),
        ('Move up', 'Подняться  выше', 'spaces'),
        ('[C:2:0:1]Unit[C:7:0:0]', 'Житель[C:7:0:0]', 'tags'),
        ('{X} and {Y}', '{X} и {X}', 'arguments'),
        ('{X}', '{X', 'braces'),
        ('lives here', 'живет здесь', 'yo'),
    ):
        assert issue in list(flags(key, value)), (key, issue)
    for key, value in (('cannot', 'не может'), ('do not stop', 'не останавливайтесь'),
                       ('a little gold', 'мало золота'), ('without water', 'без воды'),
                       ('{N@num} lines', 'Строк — {N}'), ('with {X}', 'с {X:ins}'),
                       ('Wheel', 'У колеса'), (' name ', ' имя  '),
                       ('Check [SOUND:NO]', 'Проверьте [SOUND:NO]'),
                       ('No charge attack', 'Натиск невозможен')):
        assert not list(flags(key, value)), key
    errors, used = [], set()
    allowed = {('negation', 'Not greedy', 'Бескорыстие')}
    inspect('sample', [['Not greedy', 'Бескорыстие']], allowed, used, errors)
    assert not errors and used == allowed
    inspect('sample', [['Not greedy', 'Жадность']], allowed, used, errors)
    assert len(errors) == 1 and 'negation' in errors[0]
    errors.clear()
    inspect('sample', [['key', 'раз'], ['key', 'два']], set(), set(), errors)
    assert len(errors) == 1 and 'duplicate key' in errors[0]


if __name__ == '__main__':
    regressions()
    check()
    syntax()
