import sys

from common import W
from history_rows import glob_pages, page_file
from leg_corpus import verify
from test_grammar import lua_init


def page_renderer(L):
    return L.eval(rb'''function(source,fn)
    local box={word={},link={},current_width=153}
    local out={}
    local highest=-1
    local h=true
    for line in (source..'\n'):gmatch('(.-)\n') do
        if h then h=false out[#out+1]=line
        else
            local x,y,n,b,i,k,typ,idx,str=line:match('^(.-)\t(.-)\t(.-)\t(.-)\t(.-)\t(.-)\t(.-)\t(.-)\t(.*)$')
            if str then
                local link=tonumber(k)
                if link>=0 then
                    if link>highest then highest=link end
                    box.link[link]={type=tonumber(typ),id=tonumber(idx)}
                end
                local flags={NEW_LINE=n=='1',BLANK_LINE=b=='1',INDENT=i=='1'}
                box.word[#box.word+1]={str=str,flags=flags,link_index=link,raw=line:sub(1,#line-#str)}
            end
        end
    end
    for i=0,highest+1 do if not box.link[i] then box.link[i]={type=-1} end end
    fn(box,nil,nil,nil,out[1])
    for i,w in ipairs(box.word) do out[#out+1]=w.raw..w.str end
    return table.concat(out,'\n')
    end''')

def check(trial,plain=None):
    L,m,g,t=lua_init()
    process=page_renderer(L)
    for f in glob_pages(W/'screens'/trial):
        z=W/'screens'/('offline_'+trial)/f.name
        z.parent.mkdir(exist_ok=True,parents=True)
        z.write_bytes(process(page_file(f).read_bytes().replace(b'\r',b''),t[b'translate']))
    verify('offline_'+trial,plain or trial)
if __name__=='__main__':
    check(*sys.argv[1:])

