"""English and mixed Adventure labels, actions, winter terrain and item cards."""

import re
import sys

from common import BUILD, W, dec, enc, load_terms, read, rows
from test_adventure_text import initial

JOURNAL = {
    'It is snowing outside.':'Снаружи идёт снег.',
    'You pick up a snowball, a snow-covered glove, and the iron helm.':
        'Вы подбираете снежок, заснеженную перчатку и железный шлем.',
    'You drop the dagger in the snow.':'Вы бросаете кинжал в снег.',
    'A snow storm has come.':'Началась метель.',
    'You take the iron flask and put it into your backpack.':'Вы берёте железную флягу и кладёте её в рюкзак.',
    'It has stopped snowing.':'Снег прекратился.',
}

CARDS = {
    'This is a snow-covered leather glove.': 'Это заснеженная кожаная перчатка.',
    'This is a snow-covered iron sword (right hand).': 'Это заснеженный железный меч (в правой руке).',
    'This is a snow-covered leather backpack containing a copper axe and a leather quiver.':
        'Это заснеженный кожаный рюкзак с медным топором и кожаным колчаном.',
    'This is a pair of steel gauntlets.': 'Это пара стальных латных рукавиц.',
    'This is a pair of leather high boots.': 'Это пара кожаных сапог.',
    'This is a pair of wool socks.': 'Это пара шерстяных носков.',
    'This is a steel battle axe with a wood handle.': 'Это стальной боевой топор с деревянной рукоятью.',
    'This is a snow-covered flint small rock.': 'Это заснеженный кремнёвый камешек.',
    'This is a handful of snow.': 'Это горсть снега.',
    'This is a bucket of snow.': 'Это ведро со снегом.',
    'This is a piece of ice.': 'Это кусок льда.',
    'This is a snow-covered iron helm. It is covered in snow and ice.':
        'Это заснеженный железный шлем. На поверхности снег и лёд.',
    'This is an iron sword and a wooden shield.': 'Это железный меч и деревянный щит.',
    'These are leather boots and iron gauntlets.': 'Это кожаные сапоги и железные латные рукавицы.',
    'This is a stack of 5 iron bolts.': 'Железные болты. В стопке 5 шт.',
    'This is a silver ring. It is decorated with gold and silver.':
        'Это серебряное кольцо. Предмет украшен золотом и серебром.',
    'This is a steel dagger. It is made of iron, copper, and steel.':
        'Это стальной кинжал. Сделано из железа, меди и стали.',
    'This is an iron flask containing water. It is covered with a dusting of snow and a coating of ice.':
        'Это железная фляга с водой. На поверхности налёт снега и слой льда.',
}


def checks(g,f):
    from edits.y_winter import tiles
    dictionary=dict(rows('dictionary',BUILD))
    def run(method,source,*args):
        x=g[method.encode()](enc(source),*args)
        if isinstance(x,tuple):
            x=x[0]
        return dec(x) if x else None
    events={
        'You pick up the iron sword and the copper shield.':'Вы подбираете железный меч и медный щит.',
        'You pick up the iron sword и the copper shield.':'Вы подбираете железный меч и медный щит.',
        'You drop the iron helm, the iron gauntlet and the iron spear.':
            'Вы бросаете на землю железный шлем, железную латную рукавицу и железное копьё.',
        'You put your copper axe and your iron pick into your leather backpack.':
            'Вы кладёте свой медный топор и свою железную кирку в кожаный рюкзак.',
        'You put the iron sword or the wooden shield in the backpack.':
            'Вы кладёте железный меч или деревянный щит в рюкзак.',
        'You pick up the iron sword as well as a steel dagger.':
            'Вы подбираете железный меч, а также стальной кинжал.',
        'You pick up both a leather glove and a steel axe.':'Вы подбираете и кожаную перчатку, и стальной топор.',
        'You see either a snowball or a stone.':'Вы видите либо снежок, либо камень.',
        'You see him and her.':'Вы видите его и её.',
        'You talk to me and her.':'Вы говорите со мной и с ней.',
        'You talk to her and him.':'Вы говорите с ней и с ним.',
        'You pick up +iron arrows+ [5] and *steel bolts* [10].':
            'Вы подбираете +железные стрелы+ [5] и *стальные болты* [10].',
        'You pick up your +snow-covered iron arrow+ [4] and your *copper shield*.':
            'Вы подбираете свою +заснеженную железную стрелу+ [4] и свой *медный щит*.',
        'You put on your wool socks and your leather boots.':
            'Вы надеваете свои шерстяные носки и свои кожаные сапоги.',
        'You drop the iron helm and then pick up a steel axe.':
            'Вы бросаете на землю железный шлем, а затем подбираете стальной топор.',
        'You drop the iron helm, but she picks up the iron sword.':
            'Вы бросаете на землю железный шлем, но она подбирает железный меч.',
        'You move north and then you jump.':'Вы движетесь на север, а затем прыгаете.',
        'You pick up the iron sword and put it into your backpack.':'Вы подбираете железный меч и кладёте в рюкзак.',
        'You take the iron flask and give it to her.':'Вы берёте железную флягу и отдаёте ей.',
        'She picks up a snowball and throws it at you.':'Она подбирает снежок и бросает его в вас.',
        'You pick up a snowball and throw it at him.':'Вы подбираете снежок и бросаете в него.',
        'You pick up a handful of snow.':'Вы подбираете горсть снега.',
        'You pick up a snowball from the ground.':'Вы подбираете снежок с земли.',
        'You fill your wooden bucket with snow and ice.':'Вы наполняете своё деревянное ведро снегом и льдом.',
        'You take the iron flask from the snow.':'Вы берёте железную флягу из снега.',
        'You pick up the iron glove in the snow.':'Вы подбираете железную перчатку в снегу.',
        'You pick up a pair of sheep wool socks.':'Вы подбираете пару носков из шерсти овцы.',
        'You see the snow-covered grass.':'Вы видите заснеженную траву.',
    }
    weather = load_terms('winter-reports.tsv')
    events.update((key,value) for key,value in JOURNAL.items() if key not in weather)
    for source,expected in {**events,**weather}.items():
        if source in weather:
            assert dictionary[source]==expected
            assert f('embedded_speech',source,False)==expected
        for got in [f('announcement',source,False),run('translate_report',source)]:
            assert got==expected,(source,expected,got)
    for text,expected in {
        'Your right hand is covered in snow and ice.':'Ваша правая кисть покрыта снегом и льдом.',
        'His left hand is covered with a layer of snow.':'Его левая кисть покрыта слоем снега.',
    }.items():
        assert f('wound_text',text,False)==f('announcement',text,False)==expected
    variants=0
    for en,mixed,body,gender in tiles():
        name=('Заснеженный','Заснеженная','Заснеженное','Заснеженные')[gender]+' '+body
        for key in dict.fromkeys(('Snow-covered '+en,'Snow-covered '+mixed,
                                  'Заснеженный '+mixed,'Под снегом — '+mixed)):
            assert dictionary[key]==name,(key,name)
            assert run('supply_text',key)==name.lower(),(key,name)
            assert f('near_action',key,64)==name,(key,name)
            variants+=1
    for source,expected in {
        'Get a handful of snow':'Подобрать горсть снега',
        'Pick up a pile of snow':'Подобрать кучу снега',
        'Get a snow-covered glove':'Подобрать заснеженную перчатку',
        'Get the leather glove and the iron spear':'Подобрать кожаную перчатку и железное копьё',
        'Get snowball (North)':'Подобрать снежок (Север)',
        'Move to the snow-covered grass':'Перейти к заснеженной траве',
        'Переход к Заснеженный Густой Трава':'Перейти к заснеженной густой траве',
    }.items():
        assert f('near_action',source,70)==expected,(source,expected)
    for text,expected in {
        'Заснеженный кожа перчатка':'заснеженная кожаная перчатка',
        'snow-covered oak tree':'заснеженный дуб',
        'snow-covered granite wall':'заснеженная гранитная стена',
        'snow-covered iron arrows [5]':'заснеженные железные стрелы [5]',
        'snow-covered wooden bucket':'заснеженное деревянное ведро',
        'snow-covered leather scabbard':'заснеженные кожаные ножны',
        'iron flask containing water':'железная фляга с водой',
        'large, serrated iron disc':'большой зубчатый железный диск',
        'fine copper dagger':'медный кинжал тонкой работы',
        'sharp flint':'острый кремень','branch of oak':'ветка дуба',
        'bundle of firewood':'вязанка дров','bone carving':'костяная резная фигурка',
        'steel sword and a copper axe':'стальной меч и медный топор',
        'some snow':'снег','Snow слой':'слой снега','lump of ice':'кусок льда',
        'a handful of fresh snow':'горсть свежего снега',
    }.items():
        assert run('supply_text',text)==expected,(text,expected)
    for source in ['UnknownMod and an iron dagger','a steel sword and Mod_42','"Snow and Ice"',
                   'steel sword and then unknown','snow-covered ModRelic','Snow and Storm']:
        assert not run('gear_phrase',source,4),source
        assert not f('inventory_report','You pick up '+source+'.',False),source
    assert f('item_desc','This is a masterful iron dagger created by Urist and Domas.').endswith('Urist and Domas.')
    assert f('item_desc','It is covered with a dusting of snow.')=='На поверхности налёт снега.'
    print(len(events),'actions,',len(weather),'winter messages,',variants,'terrain labels')


def paired_names(f):
    # Expectations are independent of the generated case and agreement tables.
    # Exercise the two directions of partial translation on the same line.
    metals=[('iron','железо','железн'),('copper','медь','медн'),
            ('steel','сталь','стальн'),('bronze','бронза','бронзов')]
    nouns=[('sword','меч','меч',0),('helm','шлем','шлем',0),
           ('axe','топор','топор',0),('shield','щит','щит',0),
           ('dagger','кинжал','кинжал',0),('pick','кирка','кирку',1),
           ('flask','фляга','флягу',1),('arrow','стрела','стрелу',1),
           ('spear','копьё','копьё',2),('arrows','стрелы','стрелы',3),
           ('bolts','болты','болты',3),('greaves','поножи','поножи',3)]
    pronoun=('свой','свою','своё','свои')
    ending=('ый','ую','ое','ые')
    samples=[]
    for metal,ru,stem in metals:
        for item,nom,acc,g in nouns:
            tail=' [7]' if item in ('arrows','bolts') else ''
            metal_end='ой' if metal=='steel' and g==0 else ending[g]
            expected='заснеженн'+ending[g]+' '+stem+metal_end+' '+acc
            samples.append((metal+' '+item,ru+' '+nom,expected,pronoun[g],tail))
    count=0
    for i,(en,_,one,p1,n) in enumerate(samples):
        for j,(_,native,two,p2,m) in enumerate(samples):
            if i==j:
                continue
            link,ru=((' and ',' и '),(' or ',' или '),(' и ',' и '),(' as well as ',', а также '))[(i+j)%4]
            source='You pick up your +snow-covered '+en+'+'+n+link+'your *Заснеженный '+native+'*'+m+'.'
            target='Вы подбираете '+p1+' +'+one+'+'+n+ru+p2+' *'+two+'*'+m+'.'
            actual=f('announcement',source,False)
            assert actual==target,(source,target,actual)
            count+=1
    print(count,'paired item actions with different materials, genders, quality marks and counts')


def screens(folder,g,f):
    from screens import verify_finished,verify_overlay
    from test_coin_cards import visible,wrap
    verify_finished(folder)
    verify_overlay(folder)
    # Real unmodified ground actions, before replaying descriptions.
    journal=read(folder/'log.txt')
    assert 'dungeonmode/Announcements' in journal.splitlines()[0]
    messages=[row.split('\t') for row in read(folder/'messages.txt').splitlines() if row]
    shield=None
    for tag in ('drop','take'):
        source,rendered=next(row[4:] for row in messages if row[0]==tag and row[1]=='1')
        assert rendered==f('announcement',source,False)
        assert rendered in journal and rendered in read(folder/(tag+'.txt'))
        if tag=='drop':
            assert source.startswith('You drop the ') and rendered.startswith('Вы бросаете на землю ')
            shield=rendered[len('Вы бросаете на землю '):-1]
            assert shield and not re.search('[a-zA-Z]',shield) and shield in read(folder/'pack.txt')
        else:
            assert source.startswith('You pick up the ') and rendered.endswith(' рукой '+shield+'.')
    if 'samples winter113 ' in read(folder/'plan.txt'):
        # Compare actual DF parent text, translated preview and final pixels.
        lines=[r.split('\t') for r in read(folder/'winterLog.txt').splitlines() if r]
        pairs=[(row[4],row[5]) for row in lines if row[:2]==['journal','2'] and row[4] in JOURNAL]
        assert pairs==list(JOURNAL.items()),pairs
        expected=list(JOURNAL.values())
        assert [line.strip() for line in journal.splitlines() if line.strip() in expected]==expected
        assert all(source not in journal for source in JOURNAL)
        print(folder.name,len(pairs),'injected journal entries verified on screen')
    records=[row.split('\t') for row in read(folder/'coinproof.txt').splitlines() if row]
    original=records[0][2]
    assert [r[0] for r in records]==['original',*[str(i+1) for i in range(len(CARDS))],'0']
    assert [r[2] for r in records]==[original,*CARDS,original]
    outside=None
    for tag,width,source,lines in records:
        assert width=='54'
        expected=f('item_desc',original) if tag in ('original','0') else CARDS[source]
        rows=wrap(g,expected)
        assert lines.split('|')[:len(rows)]==rows and not any(lines.split('|')[len(rows):]),(tag,lines,rows)
        cols,other=visible(folder,'initialMint' if tag=='original' else 'mint'+tag,rows)
        if outside is None:
            outside=other
        assert outside==other,(tag,other)
    before,after=[r.split('\t') for r in read(folder/'cardmemory.txt').splitlines()]
    assert before[1]==after[1] and before[3]==after[3]==original
    assert after[4].replace('|',' ').strip()==f('item_desc',original)
    assert 'dungeonmode/Inventory' in read(folder/'afterWinter.txt').splitlines()[0]
    print(folder.name,cols,'columns, verified',len(CARDS),'sample cards and restored backpack')
    return cols


if __name__=='__main__':
    lua,g,h,f=initial()
    checks(g,f)
    paired_names(f)
    for source,expected in CARDS.items():
        got=f('item_desc',source)
        assert got==expected,(source,expected,got)
    widths=[screens(W/'screens'/name,g,f) for name in sys.argv[1:]]
    if len(widths)>1:
        assert len(set(widths))==len(widths)
    print(len(CARDS),'card descriptions')
