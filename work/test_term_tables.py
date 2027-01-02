"""Verify the editable rows against the actual game tables, including report slots."""
from pathlib import Path
from tempfile import TemporaryDirectory

from common import BUILD, load_terms, read, report_terms, rows, term_rows


def check_input():
    with TemporaryDirectory() as folder:
        path = Path(folder) / 'sample.tsv'
        line = '{X} brings {A}.\tПредмет «{A}» у {X:gen}.\n'
        path.write_text(line, encoding='utf-8-sig')
        assert report_terms(path) == {'{X} brings {A}.': 'Предмет «{A}» у {X:gen}.'}
        path.write_text(' a  \t слово \n a\t \n', encoding='utf-8')
        assert load_terms(path) == {' a  ': ' слово ', ' a': ' '}
        for bad in (line, 'a\tb\tc\n', 'a\t\n', '{X}\tбез имени\n',
                    '{X}\t{Y}\n', '{X}\t{X} и {X}\n', '{X}\t{X:abc}\n',
                    '{X}\t{X:gen\n', 'oops}\tтекст\n'):
            path.write_text(line + bad, encoding='utf-8')
            try:
                report_terms(path)
            except ValueError as exc:
                assert 'sample.tsv:2:' in str(exc), exc
            else:
                raise AssertionError(bad)
        line = 'Make cheese\t@term fortress-jobs.tsv\n'
        path.write_text(line, encoding='utf-8')
        assert load_terms(path)['Make cheese'] == load_terms('fortress-jobs.tsv')['Make cheese']
        # A reference cannot trim its key, escape terms/ or be another reference.
        for bad in ('Make cheese \t@term fortress-jobs.tsv', 'x\t@term ../x.tsv',
                    'x\t@term missing.tsv', 'You lie on the ground.\t@term adventure-reports.tsv'):
            path.write_text(line + bad + '\n', encoding='utf-8')
            try:
                load_terms(path)
            except ValueError as exc:
                assert 'sample.tsv:2:' in str(exc), exc
            else:
                raise AssertionError(bad)
        path.write_text('a\tb\tc\td\nx\ty\t\tz\n', encoding='utf-8')
        try:
            list(term_rows(path, 4))
        except ValueError as exc:
            assert 'sample.tsv:2:' in str(exc), exc
        else:
            raise AssertionError('missing inflected form')


def check_captions(native, ui):
    # Prefixes are added by the game or the builder. A bare "Dig" in these
    # tables can map to a different word in the job list and the shortcuts.
    prefixes = {
        'unit-keys': ('Unit ', 'Существа — '),
        'designation-keys': ('Designate, ', 'Разметка — '),
        'fortress-keys': ('Main: ', 'Крепость — '),
        'building-keys': ('Hotkey: Building, ', 'Строительство — '),
        'emotion-absence': ('Acknowledge lack of ', 'Признать, что '),
    }
    names = (
        'placement-help', 'placement', 'migrants', 'furniture', 'levers', 'access',
        'work-orders', 'administration', 'options', 'macro-keys', 'skill-hints',
        'caravans', 'designations', 'designation-tools', 'justice-recruitment',
        'justice-meetings', 'justice-panel', 'justice-evidence', 'justice-plots',
        'justice-interrogations', 'squad', 'squad-reasons', 'zone-names', 'zones',
        'world-map', 'winter-terms', 'emotion-replies', 'activity-goals', *prefixes,
    )
    count = 0
    for name in names:
        for key, value in load_terms(name+'.tsv').items():
            if name in prefixes:
                source, label = prefixes[name]
                key, value = source+key, label+value
            elif name == 'zone-names':
                key, value = 'Unnamed '+key, value+' без названия'
            elif name == 'squad-reasons':
                key, value = ' ('+key+')', ' ('+value+')'
            elif name == 'caravans' or name.startswith('justice-'):
                value = key[:len(key)-len(key.lstrip())]+value+key[len(key.rstrip()):]
            if name in ('winter-terms', 'emotion-replies', 'emotion-absence'):
                actual = ui.get(key)
            else:
                actual = native.get(key, ui.get(key))
            assert actual == value, (name, key, actual, value)
            count += 1
    return count


def check_forms(phrases, ui):
    cases = {r[1]: r[1:] for r in phrases if r[0] == 'C'}
    templates = {r[1]: r[2] for r in phrases if r[0] == 'T'}
    count = 0
    for forms in term_rows('winter-cases.tsv', 6):
        assert cases.get(forms[0]) == forms, forms
        count += 1
    for key, value in load_terms('nearby-remarks.tsv').items():
        assert templates.get(key) == value, key
        count += 1
    for who, obj, partner, attack in term_rows('relative-remarks.tsv', 4):
        assert obj.casefold() in templates[f'My {who} was expelled.'].casefold(), who
        assert partner in templates[f'I am together with my {who}.'], who
        assert partner in templates[f'I am reunited with my {who}.'], who
        assert attack in templates[f'I was attacked by my own dead {who}.'], who
        count += 1
    for emotion, _, normal, strong, struggle in term_rows('emotion-forms.tsv', 5):
        assert ui['Verbally struggle against '+emotion].endswith(normal), emotion
        if emotion != 'rage':
            assert ui['Verbally struggle against great '+emotion].endswith(strong), emotion
        if emotion not in ('pessimism', 'doubt'):
            assert ui['Fail the struggle against great '+emotion].endswith(struggle), emotion
        count += 1
    return count


def check_built():
    phrases = rows('phrases', BUILD)
    ui = dict(rows('dictionary', BUILD))
    jobs = {r[2]: r[3] for r in phrases if r[:2] == ['D', 'job']}
    native = dict(rows('exe_dict', BUILD))
    for name in ('performance-actions.tsv', 'combat-effects.tsv'):
        values = {k.strip(): v.strip() for k, v in native.items()}
        ordinary = {k.strip(): v.strip() for k, v in ui.items()}
        for key, value in load_terms(name).items():
            assert value in (values.get(key), ordinary.get(key)), (name, key, value)
    assert ui['The force pulls the '] == 'Удар резко оттягивает '
    reports = dict(s.split('\t') for s in read(BUILD/'df-ru/adaptation/reports.tsv').splitlines())
    used = set()
    for name in ('fortress-jobs.tsv', 'workshop-jobs.tsv'):
        terms = load_terms(name)
        assert not used.intersection(terms), name
        used.update(terms)
        for key, value in terms.items():
            assert jobs.get(key) == value, (name, key, jobs.get(key), value)
    notices = load_terms('fortress-notices.tsv')
    for key, value in notices.items():
        assert native.get(key) == value, (key, native.get(key), value)
    seen = set()
    for name in ('announcements.tsv', 'citizen-reports.tsv', 'fortress-events.tsv'):
        for key, value in report_terms(name).items():
            assert key not in seen, (name, key)
            seen.add(key)
            assert reports.get(key) == value, (name, key, reports.get(key), value)
            if name != 'fortress-events.tsv' and key.startswith('{X} '):
                assert reports['The '+key] == value, (name, key)
    count = len(used) + len(notices) + len(seen)
    for name in ('adventure-reports.tsv', 'winter-reports.tsv'):
        for key, value in load_terms(name).items():
            assert reports.get(key) == ui.get(key) == value, (name, key, value)
            count += 1
    count += check_captions(native, ui) + check_forms(phrases, ui)
    print(count, 'TSV rows verified against the package, including',
          len(used), 'jobs and', len(seen), 'report templates')


if __name__ == '__main__':
    check_input()
    check_built()
