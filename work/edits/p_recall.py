import re

from common import W


def apply(t):
    for domain,filename in (('recall','recalled'),('memory','feelings')):
        raw=(W/'edits/memory'/(filename+'.tsv')).read_text('utf8').splitlines()
        entries=dict(line.split('\t',1) for line in raw)
        assert len(entries)==len(raw)
        for key,text in entries.items():
            assert key.strip() and text==text.strip() and text
            assert sorted(re.findall(r'\{([XYZ])[:}]',key))==sorted(re.findall(r'\{([XYZ])[:}]',text)),key
            t.domain(domain,key,text)
        t.meta[domain]=len(entries)
    for season,ru in (('Spring','Весна'),('Summer','Лето'),('Autumn','Осень'),('Fall','Осень'),('Winter','Зима')):
        t.pattern(season+' {Y}',ru+' {Y} года')
    for en,ru,kind in (
        ('is','','is'),('was','{был|была|было} ','is'),
        ('is in','','in'),('was in','{был|была|было} ','in'),
        ('feels','чувствует ','feels'),('felt','{чувствовал|чувствовала|чувствовало} ','feels')):
        t.pattern('{P} '+en+' [C:*]{E@emo_'+kind+'} [C:*]remembering [C:*]{W@recall}.',
                  '{P} '+ru+'[C:*]{E} [C:*]при воспоминании [C:*]{W}.')
    t.pattern('{E@memory} [C:*]remembering [C:*]{W@recall}.',
              '{E} [C:*]при воспоминании [C:*]{W}.')
    for form,ru in [("doesn't",'чувствует'),("didn't",'{чувствовал|чувствовала|чувствовало}')]:
        t.pattern('{P} '+form+' feel [C:*]anything [C:*]remembering [C:*]{W@recall}.',
                  '{P} [C:*]ничего не '+ru+' [C:*]при воспоминании [C:*]{W}.')
