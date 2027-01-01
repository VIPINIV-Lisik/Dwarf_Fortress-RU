"""Local EN-US → RU-RU OmegaT project. No network services or user preferences.

The reference TM is advisory. Only the small, reviewed list is pretranslated
automatically. Never replace the translator's project_save.tmx or glossary.txt.
"""

import argparse
import collections
import json
import os
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from common import BUILD, OUT, W, enc, rows, to_tsv, write
from edits.z_short_help import HELP_FRAGMENT_ROWS

PROJECT = OUT/'OmegaT-DF-RU'
TERMS = W/'edits/legend_terms.tsv'
SETTINGS = W/'staging/omegat-config'
SOURCE, TARGET = 'EN-US', 'RU-RU'
CONFIG = """<?xml version="1.0" encoding="UTF-8"?>
<omegat>
  <project version="1.0">
    <source_dir>__DEFAULT__</source_dir>
    <target_dir>__DEFAULT__</target_dir>
    <tm_dir>__DEFAULT__</tm_dir>
    <glossary_dir>__DEFAULT__</glossary_dir>
    <glossary_file>__DEFAULT__</glossary_file>
    <dictionary_dir>__DEFAULT__</dictionary_dir>
    <export_tm_dir>__DEFAULT__</export_tm_dir>
    <export_tm_levels>omegat,level1,level2</export_tm_levels>
    <source_lang>EN-US</source_lang>
    <target_lang>RU-RU</target_lang>
    <source_tok>org.omegat.tokenizer.LuceneEnglishTokenizer</source_tok>
    <target_tok>org.omegat.tokenizer.LuceneRussianTokenizer</target_tok>
    <sentence_seg>false</sentence_seg>
    <support_default_translations>true</support_default_translations>
    <remove_tags>false</remove_tags>
  </project>
</omegat>
"""


def pairs():
    seen = set()
    for row in TERMS.read_text('utf-8-sig').splitlines():
        section, en, ru = row.split('\t')
        if en in seen or not re.fullmatch('[a-z]+', section) or not en.strip():
            raise ValueError(f'Invalid or duplicate segment: {row}')
        validate(en, ru)
        validate_shape(section,en,ru)
        seen.add(en)
        yield section, en, ru


def validate_shape(section,en,ru):
    """Keep translated verbs and any trailing text in their original UI slots."""
    if section=='origin' and '{1}' in en:
        verb=r'провела' if '(she)' in en else r'пров[её]л'
        if re.fullmatch(r'В \{1\}-м году \{2\} из \{3\} '+verb+r' .+ над \{4\} в \{5\}\.',ru):
            return
        raise ValueError(f'Check the creator, home, subject and site of the experiments: {en} -> {ru}')
    if section=='lineage' and not (re.fullmatch(r'an? [a-z]+ of \{1\}',en) and
                                  re.fullmatch(r'[а-яё -]+ \{1\}',ru)):
        raise ValueError(f'The creator follows the species label: {en} {ru}')
    if section=='construction':
        if en=='{1} constructed {2} in {3}.':
            if re.fullmatch(r'\{1\} .+ \{2\} в \{3\}\.',ru):
                return
            raise ValueError(f'Check builder, building and site: {en} -> {ru}')
        suffix=r' в \{4\}' if '{4}' in en else ''
        if re.fullmatch(r'Община \{1\} .+ \{2\} .+ \{3\}'+suffix+r'\.',ru):
            return
        raise ValueError(f'Check community, civilisation, building and site: {en} -> {ru}')
    if section in ('journey','abduction','death'):
        subject='Она' if en.startswith('She ') else 'Он'
        if section=='death' and en.startswith('It '):
            subject='Оно'
        suffix=r' \{1\} из \{2\}' if section=='abduction' else ''
        if section=='death' and '{1}' in en:
            suffix=r' \{1\} .+'
        if re.fullmatch(subject+r' .+'+suffix+r'\.',ru):
            return
        raise ValueError(f'Check subject, action and origin: {en} -> {ru}')
    if section=='duel':
        suffix=r'\.'
        if ' fought with {1}.' in en:
            suffix=r'\. .+\.'
        elif any(' '+word+' ' in en for word in ('surprised','cornered','subdued','retreat')):
            suffix=r' .+\.'
        subject='Она' if en.startswith('She ') else 'Он'
        if re.fullmatch(subject+r' .+ \{1\}'+suffix,ru):
            return
        raise ValueError(f'Check combatant, opponent and result: {en} -> {ru}')
    if section=='bond' and not re.fullmatch(r'\{1\} .+ \{2\} .+\.',ru):
        raise ValueError(f'Check two names and the description after them: {en} -> {ru}')
    if section!='report':
        return
    for source,target in [('He ','Он '),('She ','Она '),('It ','Оно ')]:
        if en.startswith(source) and en.endswith(' {1}.') and ru.startswith(target) and ru.endswith(' {1}.'):
            action=en[len(source):-5]
            if (action.endswith('operating out of') or action in ('ruled from','stopped ruling from','moved out of')) and not ru.endswith(' из {1}.'):
                break
            if action in ('started working at','stopped working at','took up residence in','made a journey to',
                          'returned to','began hunting great beasts in') and not ru.endswith(' в {1}.'):
                break
            if len(ru)>len(target)+5:
                return
    raise ValueError(f'Check subject, action and final link: {en} -> {ru}')


def validate(en, ru):
    enc(en)
    enc(ru)
    if not ru.strip() or ru.strip() != ru or re.search('[a-zA-Z\\t\\r\\n]', ru):
        raise ValueError(f'Expected a Russian translation: {en!r} -> {ru!r}')
    for token in (r'\d+', r'\{[^}]*\}', r'\[[^]]*\]'):
        # Grammar slots refer to different jobs and cases. Reversing {1}
        # and {2} would invert the meaning of a career change.
        if re.findall(token, en) != re.findall(token, ru):
            raise ValueError(f'Lost placeholder or number: {en} -> {ru}')
    if re.search(r'[{}\[\]]',re.sub(r'\{\d+\}|\[[^]]+\]','',ru)):
        raise ValueError(f'Unpaired or unknown placeholder: {en} -> {ru}')


def tmx(path, entries):
    root = ET.Element('tmx', version='1.4')
    ET.SubElement(root, 'header', {'o-tmf':'plain'}, creationtool='DF-RU', creationtoolversion='1',
                  segtype='paragraph', adminlang='en', srclang=SOURCE, datatype='plaintext')
    body = ET.SubElement(root, 'body')
    for en, ru in entries:
        tu = ET.SubElement(body, 'tu')
        for language, value in [(SOURCE, en), (TARGET, ru)]:
            tuv = ET.SubElement(tu, 'tuv', {'xml:lang': language})
            ET.SubElement(tuv, 'seg').text = value
    path.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(path, encoding='utf-8', xml_declaration=True)


def reference():
    # Omit ambiguous homonyms, DF markup, format tokens and fragments with
    # surrounding spaces. They are unsafe defaults in a segment-based editor.
    by_name = collections.defaultdict(set)
    for table in ('dictionary', 'exe_dict'):
        for number, (en, ru, *_) in enumerate(rows(table, BUILD)):
            # After wrapping, matching screen rows often contain different
            # portions of a sentence. Keep the corresponding whole tip only.
            if table == 'dictionary' and number in HELP_FRAGMENT_ROWS:
                continue
            if (en.strip() != en or ru.strip() != ru or not en.isascii()
                    or not re.search('[A-Za-z]', en) or not re.search('[А-Яа-яЁё]', ru)
                    or re.search(r'[{}\[\]<>%\x00-\x1f]', en+ru) or re.search('[A-Za-z]', ru)):
                continue
            by_name[en].add(ru)
    return {k:next(iter(v)) for k,v in sorted(by_name.items()) if len(v)==1}


def glossary_entries(data, memory):
    """Use the same unambiguous defaults for OmegaT and the context index."""
    excluded = {en for _, en, _ in data}
    glossary = {en:ru for en,ru in memory.items()
                if en not in excluded and re.fullmatch(r"[a-z][a-z' -]{2,43}",en) and len(en.split())<=3
                and re.fullmatch('[а-яё][а-яё -]+',ru)}
    glossary.update({en:ru for group,en,ru in data if group not in ('event','beast','career') and '{' not in en})
    return glossary


def prepare(data):
    for directory in ('source', 'target', 'omegat', 'dictionary', 'glossary', 'tm/auto'):
        (PROJECT/directory).mkdir(exist_ok=True, parents=True)
    config = PROJECT/'omegat.project'
    if not config.exists():
        write(config, CONFIG)
    sections = collections.defaultdict(list)
    for group, en, ru in data:
        sections[group].append(en)
    for group, lines in sections.items():
        write(PROJECT/'source'/f'dfru-{group}.txt', '\n\n'.join(lines)+'\n')
    reviewed = {en:ru for _,en,ru in data}
    memory = reference()
    for k in reviewed:
        memory.pop(k, None)
    tmx(PROJECT/'tm/DF-RU-reference.tmx', memory.items())
    tmx(PROJECT/'tm/auto/DF-RU-reviewed.tmx', reviewed.items())
    glossary = glossary_entries(data, memory)
    write(PROJECT/'glossary/DF-RU.txt',to_tsv(sorted(glossary.items())))
    print('Reference TM:',len(memory),'glossary:',len(glossary),'active:',len(data),flush=True)


def check_stats(stats,data):
    pair=stats['project']
    if (pair['source-language'].upper(),pair['target-language'].upper())!=(SOURCE,TARGET):
        raise ValueError('Unexpected OmegaT project languages')
    expected=collections.Counter(f'dfru-{group}.txt' for group,_,_ in data)
    files={row['filename']:row for row in stats['files']}
    for name,total in expected.items():
        row=files.get(name)
        if not row or row['total']['segments']!=total or row['remaining']['segments']:
            raise ValueError(f'Incomplete OmegaT segmentation or translation: {name}')


def compile_project(home, data, apply=False):
    SETTINGS.mkdir(parents=True,exist_ok=True)
    profile=SETTINGS/'profile'
    profile.mkdir(exist_ok=True)
    env=dict(os.environ,APPDATA=str(profile),LOCALAPPDATA=str(profile))
    java = home/'jre/bin/java.exe'
    jar = home/'OmegaT.jar'
    if not java.is_file() or not jar.is_file():
        raise FileNotFoundError('Specify the local OmegaT directory with --home')
    args = [java,'-Xmx768m','-Djava.awt.headless=true','-Dfile.encoding=UTF-8','-Duser.home='+str(profile),
            '-Duser.language=en','-jar',jar,'--config-dir='+str(SETTINGS),
            '--mode=console-translate','--tag-validation=abort',PROJECT]
    with (SETTINGS/'compile.log').open('wb') as log:
        run=subprocess.run(args,cwd=SETTINGS,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=180)
    detail=(SETTINGS/'compile.log').read_text('utf8',errors='replace')
    if run.returncode:
        raise ValueError(f"OmegaT exited with {run.returncode}. See {SETTINGS/'compile.log'}\n{detail[-500:]}")
    if 'LOG_DATAENGINE_COMPILE_END' not in detail or 'LOG_DATAENGINE_CLOSE' not in detail:
        raise ValueError('OmegaT did not finish writing the target files')
    stats=json.loads((PROJECT/'omegat/project_stats.json').read_text('utf-8-sig'))
    check_stats(stats,data)
    result = {}
    for group in dict.fromkeys(r[0] for r in data):
        filename = f'dfru-{group}.txt'
        sources = [en for g,en,_ in data if g==group]
        def lines(d):
            return [s for s in (PROJECT/d/filename).read_text('utf-8-sig').splitlines() if s]
        if lines('source') != sources:
            raise ValueError(f'The list of segments has changed: {filename}')
        for en, ru in zip(sources,lines('target'),strict=True):
            validate(en, ru)
            validate_shape(group,en,ru)
            result[en] = ru
    changed = [(en,ru,result[en]) for _,en,ru in data if result[en]!=ru]
    print('Compiled and checked:',len(result),'changed:',len(changed))
    for row in changed[:15]:
        print(*row,sep=' | ')
    if apply and changed:
        temp=TERMS.with_suffix('.tsv.tmp')
        write(temp, to_tsv((g,en,result[en]) for g,en,_ in data))
        temp.replace(TERMS)
    elif changed:
        raise SystemExit('Review OmegaT changes before importing them using --apply.')


def default_home():
    default=Path(os.environ.get('LOCALAPPDATA',''))/'Programs/OmegaT'
    if not default.is_dir():
        default=Path.home()/'AppData/Local/Programs/OmegaT'
    return default


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--home',type=Path,default=default_home())
    parser.add_argument('--apply',action='store_true',help='Import checked translations into the game dictionary')
    options=parser.parse_args()
    data=list(pairs())
    prepare(data)
    compile_project(options.home.resolve(),data,options.apply)
