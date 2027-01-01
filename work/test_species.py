"""Replay all three sources of creature introductions in the two native panels."""

import re
import sys

from common import BUILD, W, dec, enc, read
from test_adventure_text import initial, run_panel


def sections(path,english=False):
    data=path.read_bytes().decode('cp437') if english else read(path)
    out={}
    for chunk in data.split('[CREATURE:')[1:]:
        kind=chunk.split(']',1)[0]
        for j,s in enumerate(re.findall(r'\[DESCRIPTION:([^\]]+)\]',chunk)):
            out[kind,j]=' '.join(s.split())
    return out


def catalogue():
    english={}
    entries=0
    for target in sorted((BUILD/'data/vanilla').glob('*/objects/creature*.txt')):
        source=W/'staging/english'/target.relative_to(BUILD)
        original=sections(source,True)
        translated=sections(target)
        assert original.keys()==translated.keys(),source
        entries+=len(original)
        for key,text in original.items():
            assert english.setdefault(text,translated[key])==translated[key],key
    assert (entries,len(english))==(964,947)
    return english


def check():
    lua,g,h,_=initial()
    mapping={dec(k):dec(v) for k,v in g[b'd'][b'species_intro'].items()}
    short={dec(k):dec(v) for k,v in g[b'd'][b'species_brief'].items()}
    english=catalogue()
    assert {k:v for k,v in mapping.items() if k.isascii()}==english
    revised={}
    for src in ('field_species.tsv','legacy_species.tsv'):
        for row in (W/'edits'/src).read_text('utf8').splitlines():
            old,new=row.split('\t')
            if old!=new:
                revised[old]=new
    update = dict(line.split('\t') for line in (W/'edits/release120_species.tsv').read_text('utf8').splitlines())
    assert len(revised)==168 and len(update)==142 and not revised.keys() & update.keys()
    revised={**{k:update.get(v,v) for k,v in revised.items()},**update}
    assert {k:v for k,v in mapping.items() if not k.isascii()}==revised
    assert len(revised)==310 and len(short)==7
    # DF vector slots are zero-based. Reuse the real log handler and the
    # same wrapping as entry.lua. The second paragraph is independent.
    display=lua.eval(br"""function(fn,wrap,text)
        local panel={text={{value=text},{value=''},{value='...'}}}
        local row={main_text_box=panel}
        local vec=setmetatable({[0]=row},{__len=function() return 1 end})
        local screen=setmetatable({bestiary_entry=vec},{__index=function(t,k)
            if k:find('^scroll_') then return 0 end
            return {}
        end})
        local count=0
        local function setbox(box,v,width)
            count=count+1
            assert(width==51)
            box.text={}
            for _,line in ipairs(wrap(v,width)) do box.text[#box.text+1]={value=line} end
        end
        fn(screen,setbox)
        local lines={}
        for _,w in ipairs(panel.text) do lines[#lines+1]=w.value end
        return table.concat(lines,'\n'),count
    end""")
    def journal(s):
        value,count=display(h[b'log'],g[b'wrap'],enc(s))
        first,tail=dec(value).split('\n\n')
        assert tail=='...',(s,tail)
        return first,count
    for src,dst in mapping.items():
        assert not re.search(r'[a-zA-Z\[\]{}]',dst)
        for width in (51,53):
            shown,_=run_panel(lua,h,'unit_health',src,[(src,71)],width)
            assert shown==dst,(width,src,shown,dst)
        first,n=journal(src)
        assert n==1 and first.replace('\n',' ')==short.get(dst,dst),(src,first)
        lines=first.split('\n')
        assert len(lines)<=3 and max(map(len,lines))<=51,(src,first)
        assert journal(first)[0]==first,(src,first)
    for long,brief in short.items():
        assert long!=brief
        first,n=journal(long)
        assert n==1 and first.replace('\n',' ')==brief
    sample=next(iter(english))
    for custom in ('«'+sample+'»',sample+' Он зовётся Серебро.',sample+' Extra.'):
        assert journal(custom)[0]==custom
    print(len(english),'English descriptions,',len(revised),'older Russian variants,',
          len(short),'bestiary summaries,',2*len(mapping),'unit layouts OK')


def cards(tag):
    from evidence import Evidence
    test=Evidence(tag)
    lines=read(BUILD/'df-ru/phrases.txt').split('\n')
    pairs=[s.split('\t')[2:] for s in lines if s.startswith('D\tspecies_intro\t')]
    summary=dict(s.split('\t')[2:] for s in lines if s.startswith('D\tspecies_brief\t'))
    assert len(pairs)==1257 and len(summary)==7
    if tag in ('playSpeciesP14','playSpeciesWideP14','liveSpecies2F','liveSpecies2Q'):
        # Historical screens used the original ordering and earlier wording.
        original={v:k for k,v in (line.split('\t') for line in
                  (W/'edits/release120_species.tsv').read_text('utf8').splitlines())}
        assert len(original)==142 and set(original.values())=={k for k,_ in pairs[:142]}
        pairs=[(k,original.get(v,v)) for k,v in pairs[142:]]
        summary=dict(line.split('\t') for line in (W/'edits/bestiary_short.tsv').read_text('utf8').splitlines())
        assert len(pairs)==1115 and len(summary)==7
    sizes=set()
    for pos in range(0,len(pairs),12):
        w,h,rows=test.snap(f'specimen{pos}')
        sizes.add((w,h))
        for j,(original,full) in enumerate(pairs[pos:pos+12]):
            y=3+5*j
            body=[s[:54].strip() for s in rows[y:y+3]]
            value=' '.join(s for s in body if s)
            test.expect(value==summary.get(full,full),'displayed',pos+j,value,full)
            test.expect(max(map(len,body))<=51,'too long',pos+j,body)
            test.stats['English' if original.isascii() else 'Russian']+=1
    assert len(sizes)==1 and test.result('species')
    return sizes.pop()


if __name__=='__main__':
    check()
    if sys.argv[1:]:
        assert {cards(tag) for tag in sys.argv[1:]}=={(160,66),(192,67)}
