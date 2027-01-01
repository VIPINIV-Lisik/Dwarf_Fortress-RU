import collections
import re

from common import BASE, REP, load_terms, to_tsv, write


def valid_label(text):
    return re.fullmatch('[а-яё][а-яё ()«»—-]{0,80}', text) is not None


def apply(t):
    # Reuse the player's vanilla & Russian data tables as a lookup for words
    # embedded in log messages. These are display strings, never object ids.
    from_tag={
        'NAME':(0,1),'ALL_NAMES':(0,1),'NAME_PLURAL':(0,),'PROFESSION_NAME':(1,2),
        'NAME_MALE':(0,1),'NAME_FEMALE':(0,1),'SPOUSE_MALE':(0,1),'SPOUSE_FEMALE':(0,1),
        'CASTE_NAME':(0,1),'BABYNAME':(0,1),'CHILDNAME':(0,1),'GENERAL_BABY_NAME':(0,1),'GENERAL_CHILD_NAME':(0,1),
        'GROWTH_NAME':(0,1),'BP':(1,2),'TISSUE_NAME':(0,1),'TLCM_NOUN':(0,),'TSU_NOUN':(0,),
        'INDIVIDUAL_NAME':(0,1),'STATE_NAME':(1,),'STATE_NAME_ADJ':(1,),'IS_GEM':(0,1),'LAND_NAME':(0,1),
        'STONE_NAME':(0,1),'BLOCK_NAME':(0,1),'SYN_NAME':(0,),'MEAT_NAME':(0,1),
    }
    names={}
    def add(a,b,overwrite=False):
        a,b=a.strip().lower(),b.strip().lower()
        if (re.fullmatch(r"[a-z][a-z '/()-]{1,54}",a) and valid_label(b) and a!=b):
            if overwrite or a not in names:
                names[a]=b
    for p in t.tables['dictionary']+t.tables['exe_dict']:
        if p[0].strip()!=p[0] or len(p[0].split())>5:
            continue
        # Stealth profiles describe a stance, not an object in a log message.
        if p[0].endswith(' Non-Prone Profile'):
            continue
        add(p[0],p[1])
    for r in t.tables['phrases']+t.dprep:
        if r[:2]==['D','office']:
            add(r[2],r[3],True)
    tags=re.compile(r'\[([A-Z_0-9]+):([^\]\n]*)\]')
    def collect(data):
        groups=collections.defaultdict(list)
        for k,r in tags.findall(data):
            if k in from_tag:
                groups[k].append(r.split(':'))
        return groups
    skips=[]
    for group in ('descriptors','entities','reactions','buildings','bodies','plants','materials','creatures_extinct','creatures','items'):
        for p in sorted((t.original/f'data/vanilla/vanilla_{group}/objects').glob('*.txt')):
            key=p.relative_to(t.original).as_posix()
            if not (BASE/key).is_file() and key not in t.extra:
                continue
            a,b=collect(p.read_bytes().decode('cp437')),collect(t.text(key))
            for tag,group_in in a.items():
                group_ru=b[tag]
                if len(group_in)!=len(group_ru):
                    skips.append((p.name,tag,len(group_in),len(group_ru)))
                    continue
                for en,ru in zip(group_in,group_ru):
                    for i in from_tag[tag]:
                        if len(en)<=i or len(ru)<=i:
                            continue
                        if i>0 and i>from_tag[tag][0] and en[i]==en[i-1]:
                            continue
                        if en[i]==ru[i] or 'none'==en[i]:
                            continue
                        add(en[i],ru[i],True)
    for r in t.tables['agree']:
        if r[0]=='N' and len(r)>3 and r[3]:
            add(r[1],r[3],True)
    for r in t.tables['jobitems']:
        if r[0]=='N':
            add(r[1],r[3] if r[5]=='1' else r[2],True)
    # Pin log terms independently of UI wording, including labels that
    # used to be picked up from intermediate dictionary edits.
    for number,(en,ru) in enumerate(load_terms('log-glossary.tsv').items(),1):
        add(en,ru,True)
        if names.get(en)!=ru:
            raise ValueError(f'log-glossary.tsv:{number}: invalid log entry {en!r} -> {ru!r}')
    t.extra['df-ru/adaptation/names-en.tsv']=to_tsv(sorted(names.items()))
    t.meta['report_things']=len(names)
    write(REP/'raw-unpaired.tsv',to_tsv(skips))

