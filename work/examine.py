import re
import sys

from common import BASE, BUILD, DF, REP, rows, write


def pe_strings():
    b=(DF/'Dwarf Fortress.exe').read_bytes()
    # Read-only vocabulary inventory of nul-terminated English literals.
    return list(dict.fromkeys(m.group().decode('ascii') for m in re.finditer(rb'(?<=\x00)[ -~]{2,}(?=\x00)',b)))
def words(root=BASE):
    return ({r[0] for k in ['dictionary','exe_dict'] for r in rows(k,root)}|{r[2] for r in rows('wrap',root)}|{r[1] for r in rows('phrases',root) if r[0]=='T'}|{r[2] for r in rows('phrases',root) if r[0]=='D'}|{r[1] for r in rows('exe_sites',root)+rows('jobitems',root)}|{r[1] for r in rows('dates',root)})
def inventory(root=BASE):
    alltxt=pe_strings()
    d=words(root)
    trimmed={k.strip() for k in d}
    miss=[s for s in alltxt if re.search('[a-z]{2}',s) and s.strip() not in trimmed]
    actual=[s for s in miss if not re.search(r'[\/\\@_$%]',s)]
    print(len(alltxt),'all; not listed:',len(miss),' plain:',len(actual),' multi:',sum(' ' in s.strip() for s in actual))
    print('headings',[(s,s in d) for s in alltxt if re.search(r'\bAges\b| List$|Civilized World|Populations|Une?numbered|Parent Civ|master List|the night|This version of DF|See the SDL|Created By| d[.] |[ (]b[.][?]?$',s)][:40])
    pfx='base' if root==BASE else 'new'
    write(REP/(pfx+'-review.txt'),'\n'.join(f'{i}\t{line}' for i,line in enumerate(actual,1)))
    write(REP/(pfx+'-extra.txt'),'\n'.join(f'{i}\t{line}' for i,line in enumerate([s for s in miss if re.search(r'[\/\\@_$%]',s)],1)))
    write(REP/(pfx+'-casing.txt'),'\n'.join(f'{i}\t{line}' for i,line in enumerate([s for s in alltxt if s.strip() not in trimmed and re.fullmatch(r'[A-Z][A-Z ,.!?\'-]{3,}',s)],1)))
    write(REP/(pfx+'-spaces.txt'),'\n'.join(f'{i}\t{line}' for i,line in enumerate([s for s in alltxt if s not in d and s.strip() in trimmed and re.search(r'[a-z]{2}',s)],1)))
    write(REP/(pfx+'-raw.txt'),'\n'.join(s for s in alltxt if re.search('[A-Za-z]',s) and s not in d))
if __name__=='__main__':
    inventory(BUILD if 'new' in sys.argv else BASE)
