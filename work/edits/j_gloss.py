from common import *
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
        if (re.fullmatch(r"[a-z][a-z '/()-]{1,54}",a) and re.fullmatch('[а-яё][а-яё ()«»—-]{0,80}',b) and a!=b):
            if overwrite or a not in names:names[a]=b
    for p in t.tables['dictionary']+t.tables['exe_dict']:
        if p[0].strip()!=p[0] or len(p[0].split())>5:continue
        add(p[0],p[1])
    for r in t.tables['phrases']+t.dprep:
        if r[:2]==['D','office']:add(r[2],r[3],True)
    tags=re.compile(r'\[([A-Z_0-9]+):([^\]\n]*)\]')
    def collect(data):
        groups=collections.defaultdict(list)
        for k,r in tags.findall(data):
            if k in from_tag:groups[k].append(r.split(':'))
        return groups
    skips=[]
    for group in ('descriptors','entities','reactions','buildings','bodies','plants','materials','creatures_extinct','creatures','items'):
        for p in sorted((t.original/f'data/vanilla/vanilla_{group}/objects').glob('*.txt')):
            key=p.relative_to(t.original).as_posix()
            if not (BASE/key).is_file() and key not in t.extra:continue
            a,b=collect(p.read_bytes().decode('cp437')),collect(t.text(key))
            for tag,group_in in a.items():
                group_ru=b[tag]
                if len(group_in)!=len(group_ru):skips.append((p.name,tag,len(group_in),len(group_ru)));continue
                for en,ru in zip(group_in,group_ru):
                    for i in from_tag[tag]:
                        if len(en)<=i or len(ru)<=i:continue
                        if i>0 and i>from_tag[tag][0] and en[i]==en[i-1]:continue
                        if en[i]==ru[i] or 'none'==en[i]:continue
                        add(en[i],ru[i],True)
    for r in t.tables['agree']:
        if r[0]=='N' and len(r)>3 and r[3]:add(r[1],r[3],True)
    for r in t.tables['jobitems']:
        if r[0]=='N':add(r[1],r[3] if r[5]=='1' else r[2],True)
    for s in """
dwarf|дварф
dwarves|дварфы
human|человек
humans|люди
elf|эльф
elves|эльфы
goblin|гоблин
goblins|гоблины
kobold|кобольд
kobolds|кобольды
dog|собака
cat|кошка
rat|крыса
man|мужчина
woman|женщина
child|ребёнок
dwarven child|ребёнок-дварф
dwarven baby|младенец-дварф
stray dog|бродячая собака
stray cat|бродячая кошка
giant cave spider|гигантский пещерный паук
building material|строительный материал
magma-safe rock|магмоупорный камень
fire-safe rock|огнеупорный камень
unrotten cookable solid item|свежий твёрдый продукт
empty food storage item|пустая ёмкость для еды
empty food storage container|пустая ёмкость для еды
empty liquid container|пустая ёмкость для жидкости
empty container|пустая ёмкость
unfinished item|незаконченное изделие
log|бревно
logs|брёвна
wood log|бревно
wood logs|брёвна
rock|камень
rocks|камни
wood|древесина
iron|железо
silver|серебро
slade|слейд
metal ore|металлическая руда
ore|руда
gold ore|золотая руда
iron ore|железная руда
silver ore|серебряная руда
copper ore|медная руда
usable boulder|пригодный валун
non-economic hard rock|твёрдый камень без особого применения
non-economic rock|камень без особого применения
non-economic stone|камень без особого применения
non-economic hard stone|твёрдый камень без особого применения
blank slab|плита без надписи
unengraved slab|плита без надписи
stunned|оглушение
interrupted|работа прервана
no path|нет пути
combat|бой
metal bars|металлические слитки
cloth|ткань
water|вода
filth|грязь
mud|грязь
blood|кровь
fire|огонь
dragonfire|драконье пламя
fertilizer|удобрение
sand|песок
dye|краситель
coal|уголь
fuel|топливо
picks|кирки
pick|кирка
bag|мешок
bags|мешки
bucket|ведро
buckets|вёдра
barrel|бочка
barrels|бочки
stone crafts|поделки из камня
wooden crafts|деревянные поделки
wood crafts|деревянные поделки
bone crafts|костяные поделки
meal|блюдо
cave fish|пещерная рыба
mushroom|гриб
leather|кожа
armor|доспехи
knight|рыцарь
knights|рыцари
tame dog|ручная собака
war dog|боевой пёс
hunting dog|охотничья собака
mechanism|механизм
stone block|каменный блок
stone blocks|каменные блоки
rock block|каменный блок
rock blocks|каменные блоки
one-handed sword|одноручный меч
two-handed sword|двуручный меч
cast|гипсовая повязка
tanned hide|дублёная шкура
bone bolts|костяные болты
crossbow bolts|арбалетные болты
raw fish|сырая рыба
raw green glass|сырое зелёное стекло
raw clear glass|сырое прозрачное стекло
raw crystal glass|сырой хрусталь
bone|кость
bones|кости
animal|животное
pony|пони
ponies|пони
axe|топор
dead dwarf|погибший дварф
unconscious dwarf|дварф без сознания
unconscious dwarves|дварфы без сознания
left lower arm|левое предплечье
right lower arm|правое предплечье
left upper arm|левое плечо
right upper arm|правое плечо
left lower leg|левая голень
right lower leg|правая голень
left upper leg|левое бедро
right upper leg|правое бедро
upper body|верхняя часть тела
lower body|нижняя часть тела
left hand|левая кисть
right hand|правая кисть
left foot|левая стопа
right foot|правая стопа
craftsdwarf|ремесленник
fisherdwarf|рыбак
resident|житель
siege operator|оператор осадных орудий
""".strip().splitlines():
        a,b=s.split('|')
        add(a,b,True)
    t.extra['df-ru/adaptation/names-en.tsv']=to_tsv(sorted(names.items()))
    t.meta['report_things']=len(names)
    write(REP/'raw-unpaired.tsv',to_tsv(skips))

