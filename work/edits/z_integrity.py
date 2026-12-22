from common import *
def apply(t):
    from edits.h_names import editor
    editor(t)
    for r in t.tables['phrases']+t.tprep:
        if r[0]!='T':continue
        key=r[1]
        if key.startswith(('In {T@when} of {Y}, ','In {Y}, ')) and key.count('{Y}')>1:
            assert '{Z' not in key
            t.change(r,1,key.replace('{Y}','{Z}',1),'T/input',key)
            t.change(r,2,r[2].replace('{Y}','{Z}',1),'T/output',key)
