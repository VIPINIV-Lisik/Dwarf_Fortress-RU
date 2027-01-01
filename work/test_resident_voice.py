"""The Overview quote may wrap before the translation hook sees a sentence."""

import re
import sys

from common import BUILD, W, dec, enc, rows
from evidence import Evidence
from test_grammar import lua_init


def simple(text):
    return ' '.join(text.split())


def short_thoughts(lua, handlers):
    # The game sometimes supplies no emotion or no reason. Preserve the
    # available facts. Never guess a missing object or a missing feeling.
    for gender,subject in [('He','Он'),('She','Она'),('It','Оно')]:
        for first,emotion,last,expected in [
            ('','grieves','when caught in the rain.', 'горюет, попав под дождь.'),
            ('','panics','when caught in the rain.', 'паникует, попав под дождь.'),
            ('','rages','when caught in the rain.', 'приходит в ярость, попав под дождь.'),
            ('','','when caught in the rain.', {'He':'попал','She':'попала','It':'попало'}[gender]+' под дождь.'),
            ('','','when starving.', 'голодает.'),
            ('is','angry','.', 'сердится.'),
            ('is','frustrated','.', {'He':'раздосадован.','She':'раздосадована.','It':'раздосадовано.'}[gender]),
            ('feels','anxious','.', 'тревожится.'),
            ('feels','happy','.', {'He':'счастлив.','She':'счастлива.','It':'счастливо.'}[gender]),
            ('feels','happy','after eating .', {'He':'счастлив','She':'счастлива','It':'счастливо'}[gender]+' после еды.'),
            ('','dances','when caught in the rain.',None),
            ('is','angry','when caught in the rain.',None),
            ('feels','happy','after eating fruit.',None),
        ]:
            lead=(gender+' '+first).rstrip()+' '
            raw='[C:7:0:1]'+lead+('[C:6:0:1]'+emotion+' ' if emotion else ' ')+'[C:7:0:1]'+last
            text=lead+emotion+' '+last
            col=b'G'*len(lead)+b'F'*len(emotion)+b'G'*(len(last)+1)
            item=lua.table_from({b'text':enc(text),b'color':col})
            changed=handlers[b'sheet_process'](b'thought',enc(raw),lua.table_from([item]),53)
            if expected is None:
                assert changed is None,raw
                continue
            assert changed and dec(changed[1][b'text'])==subject+' '+expected,raw
            color=changed[1][b'color']
            assert len(color)==len(changed[1][b'text']) and (b'F' in color)==bool(emotion)
            assert item[b'text']==enc(text)
    print('Short thoughts: 30 translations, 9 guarded cases')


def same_frame(lua, handlers):
    """DF can rebuild a line between the logic tick and drawing the unit sheet."""
    refresh=handlers[b'sheet_thought_refresh']
    assert refresh, 'Missing same-frame thought refresh'
    checked=0
    for w,h in [(160,66),(192,67)]:
        for overview in (True,False):
            x,y=(w-97,47) if overview else (w-96,20)
            for original,visible,expected in [
                ('She  [C:7:0:1]when caught in the rain.','She when caught in the rain.','Она попала под дождь.'),
                ('He  [C:7:0:1]when caught in the rain.','He when caught in the rain.','Он попал под дождь.'),
                ('It  [C:7:0:1]when starving.','It when starving.','Оно голодает.'),
                ('She  [C:7:0:1]when starving.','She when caught in the rain.',None),
                ('He  [C:7:0:1]when caught in the rain.','He when caught in the rain. More',None),
                ('He  [C:7:0:1]when caught in the rain.','Он попал под дождь.',None),
                ('He [C:6:0:1]panics [C:7:0:1]when caught in the rain.','She panics when caught in the rain.',None),
            ]:
                raw=enc('[C:7:0:1]'+original)
                v=lua.eval(b'function(s) return {open=true,viewing_unid={[0]=2,1},raw_thought_str={[0]={value=s},1}} end')(raw)
                row=bytearray(b' '*w)
                row[x-1]=ord('#')
                row[x+54]=ord('!')
                row[x:x+len(visible)]=enc(visible)
                def text(col,i,n):
                    assert i==y and x<=col<=col+n<=x+54
                    return bytes(row[col:col+n])
                def paint(col,i,old,new):
                    assert expected and col==x and i==y and old==enc(visible) and new==enc(expected)
                    row[col:col+len(old)]=new.ljust(len(old))
                for _ in range(2):
                    refresh(v,w,h,text,paint,overview)
                    assert dec(row[x:x+54]).rstrip()==(expected or visible), (visible,expected)
                    assert row[x-1]==ord('#') and row[x+54]==ord('!')
                checked+=1
    print('Same-frame thought checks',checked)


def colored_frames(lua,handlers):
    """The new word's length may differ. Sample the old colour before overwriting it."""
    refresh=handlers[b'sheet_thought_refresh']
    n=0
    for original,actor in [('He','Он'),('She','Она'),('It','Оно')]:
        for feeling,want in [('panics','паникует,'),('rages','приходит в ярость,'),('grieves','горюет,')]:
            for w,h in [(160,66),(192,67)]:
                for overview in (True,False):
                    x,y=(w-97,47) if overview else (w-96,20)
                    raw=enc('[C:7:0:1]'+original+' [C:6:0:1]'+feeling+' [C:7:0:1]when caught in the rain.')
                    v=lua.eval(b'function(s) return {open=true,viewing_unid={[0]=2,1},raw_thought_str={[0]={value=s},1}} end')(raw)
                    line=original+' '+feeling+' when caught in the rain.'
                    expected=actor+' '+want+' попав под дождь.'
                    row=bytearray(enc(line).ljust(54))
                    ink=bytearray(b'G'*54)
                    first=len(original)+1
                    ink[first:first+len(feeling)]=b'F'*len(feeling)
                    def text(col,i,length):
                        assert i==y and 0<=col-x<=col-x+length<=54
                        return bytes(row[col-x:col-x+length])
                    def paint(col,i,old,new,style=None,sy=None):
                        assert text(col,i,len(old))==old
                        assert sy is None or sy==y
                        if old==new:
                            return
                        size=max(len(old),len(new))
                        assert col-x+size<=54
                        source=ink[(col if style is None else style)-x]
                        row[col-x:col-x+size]=new.ljust(size)
                        ink[col-x:col-x+size]=bytes([source])*size
                    for _ in range(2):
                        refresh(v,w,h,text,paint,overview)
                        assert dec(bytes(row)).rstrip()==expected,(line,dec(bytes(row)))
                        assert bytes(ink)==(b'G'*len(actor)+b'F'*(len(want)+1)).ljust(54,b'G'),(expected,ink)
                    n+=1
    print('Coloured frame checks',n)


def offline():
    lua, _, _, handlers = lua_init()
    short_thoughts(lua,handlers)
    same_frame(lua,handlers)
    colored_frames(lua,handlers)
    wrap = handlers[b'sheet_quote']
    assert wrap, 'whole-quote handler missing'
    for text, expected in (
        ("I've been out in the sunshine again after a long time away.  Это раздражает.",
         "Впервые за долгое время я на солнце. Это раздражает."),
        ('I was out in the rain.  Это раздражает.', 'Меня застал дождь. Это раздражает.'),
        ('It was raining on me.  I talked to my friend.', 'На меня лил дождь. Мы с другом поговорили.'),
        ('Ужас!  I talked to my friend.', 'Ужас! Мы с другом поговорили.'),
    ):
        result = wrap(enc('"' + text + '"'), 2)
        assert result and ' '.join(dec(v) for v in result.values()) == '"' + expected + '"', text
    for raw, n in (
        ('"Unknown English fragment.  I talked to my friend."', 2),
        ('"Чувствую привязанность."', 2),
        ('"I talked to my friend.  Это [C:0:1:0]моя мысль."', 2),
        ('"I talked to my friend.  Это {X}."', 2),
        ('I talked to my friend.', 2),
        ('"I talked to my friend.  ' + 'Слишком длинная фраза. '*4 + '"', 1),
    ):
        assert wrap(enc(raw), n) is None, raw
    # Compare against the final built rules, including late editorial changes.
    terms = {}
    for r in rows('phrases', BUILD):
        if r[0] == 'T':
            terms.setdefault(r[1], r[2])
    count = 0
    for path in (W/'edits/voice').glob('*.tsv'):
        for line in path.read_text('utf8').splitlines():
            text = line.split('\t')[0]
            if not re.fullmatch(r"[A-Z][^{}[\]\t]+[.!?]", text):
                continue
            result = wrap(enc('"' + text + '"'), 3)
            assert result, text
            lines = [dec(v) for v in result.values()]
            assert max(map(len, lines)) <= 53 and len(lines) <= 3, text
            assert simple(' '.join(lines)) == '"' + simple(terms[text]) + '"', (text, lines)
            count += 1
    assert count >= 850
    print('Overview quote templates', count)


def live(tag):
    t = Evidence(tag)
    ok, stats = t.expect, t.stats
    for row in t.table('mindLog'):
        key, kind = row[:2]
        if kind=='T' and row[2]=='0' and key.startswith(('Face','Now')):
            actual=simple(row[4].replace('|',' '))
            ok(not re.search('[a-zA-Z{}]',actual), 'mixed thought', key, actual)
            ok(len(row[4].replace('|',''))*2==len(row[5].replace('|','')), 'colour', key)
            w,_,page=t.snap(key)
            section=page[47:53] if key.startswith('Face') else page[20:26]
            shown=simple(' '.join(s[w-97:w-36] for s in section))
            ok(actual in shown, 'thought missing on screen',key,actual,shown)
            stats['thoughts']+=1
        if kind != 'P' or not key.startswith('Face'):
            continue
        w, _, page = t.snap(key)
        raw, rendered = row[6:8]
        quote = simple(' '.join(s[w-97:w-36] for s in page[45:47]))
        ok(not re.search(r'[a-zA-Z{}|]', quote), 'mixed quote', key, quote)
        if raw.startswith('"') and raw.endswith('"') and raw != '""':
            ok(quote.startswith('"') and quote.endswith('"'), 'truncated quote', key, quote)
        if 'sunshine again after a long time away' in raw:
            ok('Впервые за долгое время я на солнце.' in quote, 'sunlight', key, quote)
            stats['sunlight'] += 1
        if 'I have fallen for ' in raw:
            name = raw.split('I have fallen for ', 1)[1].split('.', 1)[0]
            ok(name in quote, 'partner name', key, name, quote)
            stats['names'] += 1
        if '|' in rendered:
            stats['multiple lines'] += 1
        stats['quotes'] += 1
    ok(stats['quotes'] >= 7, 'missing captures')
    return t.result('resident-voice')


if __name__ == '__main__':
    passed = [live(tag) for tag in sys.argv[1:]]
    offline()
    if not all(passed):
        sys.exit(1)
