"""Fortress Mode. Keep the native labels and the announcement history in sync."""
import re
from common import load_terms, report_terms, to_tsv
from edits._glossary import BUILDINGS, STRUCTURES


# Gender and complete building names are local to the construction slot.
# A bare "bars" elsewhere usually means ingots rather than installed bars.
def buildings(t):
    from case_vocab import phrase
    from edits.y_botany import write_cases
    existing = {r[1] for r in t.tables['phrases'] if r[0] == 'C'}
    forms = {}
    for keys, gender, value, action in STRUCTURES:
        for key in keys:
            t.domain('fort_'+gender, key, value)
        t.domain('fort_work', value, action)
        if value not in existing:
            number = 'plur' if gender == 'p' else 'sing'
            if value.startswith('мастерская '):
                tail = value[len('мастерская'):]
                forms[value] = [word+tail for word in phrase('мастерская', num=number, anim='inan')]
            else:
                forms[value] = phrase(value, num=number, anim='inan')
            assert forms[value] and len(forms[value]) == 6, value
    write_cases(t, forms)
    t.meta['fortress_structures'] = len(BUILDINGS)


def apply(t):
    buildings(t)
    jobs = {r[2] for r in t.tables['phrases']+t.dprep if r[:2] == ['D', 'job']}
    for number, (key, value) in enumerate(load_terms('workshop-jobs.tsv').items(), 1):
        if key in jobs:
            raise ValueError(f'workshop-jobs.tsv:{number}: job already defined {key!r}')
        t.domain('job', key, value)
        t.term(key, value, 'ui', replace=False)
    rows = t.tables['exe_dict']
    # Use exact keys, including the spaces around visitor and caravan fragments.
    for key, value in load_terms('fortress-notices.tsv').items():
        if key not in t.data['exe_dict']:
            raise ValueError(f'fortress-notices.tsv: unknown native key {key!r}')
        t.term(key, value, 'existing')

    # The English backup vocabulary predates the native path descriptions.
    # Only use this table in a job slot. "Prayer", "Guard" and "Chop" can
    # be nouns in the other views, and "animal" is a material qualifier.
    activities = 0
    for i in range(12273, 12498):
        if i in (12306, 12309, 12311, 12312, 12465, 12466):
            continue
        key, value = rows[i]
        t.domain('fort_activity', key.lower(), 'Обрабатывать камень' if key == 'Detail' else value)
        activities += 1
    t.meta['fortress_activities'] = activities

    path = 'df-ru/adaptation/reports.tsv'
    reports = dict(row.split('\t') for row in t.extra[path].splitlines())
    before = len(reports)
    # The report list and its zoom popup can receive an untranslated copy.
    # Include only whole sentences. Never substitute arbitrary name fragments.
    for first, last in [(831, 832), (842, 847), (14504, 14512), (20426, 20488),
                        (23616, 23626), (23992, 23998)]:
        for key, value in rows[first:last+1]:
            if key[0].isupper() and key.endswith(('.', '!', '?')) and not re.search('[a-zA-Z{}]', value):
                reports.setdefault(' '.join(key.split()), ' '.join(value.split()))
    t.meta['fortress_sentences'] = len(reports)-before
    before = len(reports)
    # X is the subject. A and B may be items, offices, places or organizations.
    for number, (key, value) in enumerate(report_terms('fortress-events.tsv').items(), 1):
        if key in reports:
            raise ValueError(f'fortress-events.tsv:{number}: report already defined {key!r}')
        reports[key] = value
    t.meta['fortress_templates'] = len(reports)-before
    t.extra[path] = to_tsv(reports.items())
