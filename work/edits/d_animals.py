import re

from common import INPUTS


def apply(t):
    # Six separate cases for each in-game singular and plural. The two
    # numbers are separate keys in the DF-RU inflection system.
    path=INPUTS/'animal-cases.tsv'
    records = (line.split('\t') for line in path.read_text('utf8').splitlines())
    forms = {row[0]: row[1:] for row in records}
    ph=t.tables['phrases']
    prev={r[1] for r in ph if r[0]=='C'}
    for r in ph:
        if r[0]=='C' and r[1] in forms:
            for j,word in enumerate(forms[r[1]]):
                t.change(r,2+j,word,'C',r[1])
        if r[:2]==['W','n'] and r[2] in forms and r[2]==r[3]:
            for j,word in enumerate(forms[r[2]]):
                t.change(r,4+j,word,'W',r[2])
    i=next(i for i,r in enumerate(ph) if r[0]=='C')
    extra=[]
    for a in sorted(set(forms)-prev):
        extra.append(['C',a,*forms[a]])
        t.changes.append((t.mark,'C',a,'',' '.join(forms[a])))
    ph[i:i]=extra
    for r in t.tables['agree']:
        if r[0]=='C' and r[1] in forms:
            t.change(r,2,forms[r[1]][0],'agree/creature',r[1])
    t.meta['creature_forms']=len(forms)
    prefix='data/vanilla/vanilla_creatures/objects/'
    path=prefix+'creature_large_ocean.txt'
    t.updatefile(path,t.text(path).replace('черопёр','чернопёр'))
    path=prefix+'creature_birds_new.txt'
    birds=t.text(path).split('[CREATURE:')
    for j in range(1,len(birds)):
        if 'RAVEN' not in birds[j].split(']')[0]:
            continue
        birds[j]=re.sub(r'\[([A-Z_]*NAME):([^:\]]+):([^\]]+)\]',lambda m:'['+m[1]+':'+(m[2]+':'+m[3]).replace('гигантского ворона','гигантского чёрного ворона').replace('детёныш ворона','детёныш чёрного ворона').replace('детёныши ворона','детёныши чёрного ворона').replace('вороны','чёрные вороны').replace('ворон:','чёрный ворон:').replace('ворон]', 'чёрный ворон]')+']',birds[j])
        birds[j]=re.sub(r'(:| |-)(ворон)\]',r'\1чёрный ворон]',birds[j])
    t.updatefile(path,'[CREATURE:'.join(birds))
    path=prefix+'creature_insects.txt'
    t.updatefile(path,t.text(path).replace('данаида монарх','данаида-монарх').replace('данаиды монарх','данаиды-монархи'))
    for src,dst in [
        ('древесина {X} wood','древесину {X}'), ('шипастый шары','шипастые шары'), ('шипастый шарs','шипастые шары'),
        ('{X} пергамент','пергамент из шкуры {X:gen}'), ('{X} кость','кость {X:gen}'),
        ('{X} зуб','зуб {X:gen}'), ('{X} копыто','копыто {X:gen}'), ('{X} рог','рог {X:gen}'),
    ]:
        t.domain('pref',src,dst)
    t.pattern('When possible, {p} prefers to consume {L@food*}.','В еде и питье {p} предпочитает {L}.')
    t.pattern('{P} absolutely detests {L@pref*}.','{P} терпеть не может {L}.')
    t.pattern('{N} likes {L@pref*}.','{N} любит {L}.')

