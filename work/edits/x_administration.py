"""Player-facing jobs, administrators and the fortress justice panel."""
from common import load_terms


def apply(t):
    def edit(key, label):
        assert key in t.data['exe_dict'] or key in t.data['dictionary'], key
        t.term(key, label, 'existing')

    # A work detail is a group of workers, independent of the citizen's
    # profession. The character sheet and the workshop use both cases.
    for key, label in (
        ('Will do available tasks anywhere', 'Работает везде, где есть доступные задания'),
        ('Will only do assigned tasks', 'Выполняет только порученные задания'),
    ):
        edit(key, label)
        edit(key.lower(), label.lower())
    for key, label in load_terms('administration.tsv').items():
        edit(key, label)

    prefix = 'Your bookkeeper has done enough work to attain '
    start = 'Счетовод составил опись '
    edit(prefix, start)
    for word in ('low', 'medium', 'high', 'highest'):
        level = word+' precision'
        edit(prefix+level+'.', start+t.value(level, 'exe_dict')+'.')
    office = 'Your bookkeeper needs to work in an office to improve precision'
    for end in ('', '.'):
        edit(office+end, 'Для более точного учёта счетоводу нужен кабинет'+end)

    # These are labels in the list of key bindings, not the actual keys.
    for key, label in load_terms('unit-keys.tsv').items():
        edit('Unit '+key, 'Существа — '+label)
