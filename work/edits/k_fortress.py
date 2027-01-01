def apply(t):
    # Fortress settings are commands. A single wording in both states also
    # keeps mouse hints and the actual switch consistent.
    def label(key,value):
        if not (key in t.data['dictionary'] or key in t.data['exe_dict']):
            raise ValueError(key)
        t.term(key,value,'existing')
    t.term('Dyed','Окрашенные')
    t.term('Lye','Щёлок')
    # The vanilla MEAT_CATEGORY explicitly specifies PANCREAS. Its English
    # culinary name 'sweetbread' cannot be translated word for word.
    path='data/vanilla/vanilla_materials/objects/material_template_default.txt'
    raw=t.text(path)
    assert '[MEAT_CATEGORY:PANCREAS]' in raw and raw.count('[MEAT_NAME:NONE:сладкое мясо:сладкое мясо]')==1
    t.updatefile(path,raw.replace('[MEAT_NAME:NONE:сладкое мясо:сладкое мясо]',
                      '[MEAT_NAME:NONE:поджелудочная железа:поджелудочные железы]'))
    for r in t.tables['agree']:
        if r[:2]==['M','сладкое мясо']:
            for i,v in enumerate(['поджелудочная железа','поджелудочная железа','поджелудочной железы','f'],1):
                t.change(r,i,v,'agree/M','sweetbread')
        elif r[:2]==['N','сладкое мясо']:
            t.change(r,1,'поджелудочная железа','agree/N','sweetbread')
            t.change(r,2,'f','agree/N','sweetbread')
    for r in t.tables['phrases']:
        if r[:2]==['C','сладкое мясо']:
            for i,v in enumerate(['поджелудочная железа','поджелудочной железы','поджелудочной железе','поджелудочную железу','поджелудочной железой','поджелудочной железе'],1):
                t.change(r,i,v,'C','sweetbread')
    t.terms_tsv('fortress.tsv', layer='existing')
    for en,ru in {'animals':'животных','wood':'древесину','food':'еду','minerals':'камень и руду','bodies':'тела погибших','furniture':'мебель'}.items():
        label('Workers gather '+en,'Переносить '+ru+' на склад')
        label('Workers ignore '+en,'Не переносить '+ru+' на склад')
    for en,ru in {'refuse':'мусор','outdoor refuse':'мусор снаружи','outdoor vermin remains':'останки мелких животных снаружи'}.items():
        label('Workers gather '+en,'Собирать '+ru)
        label('Workers ignore '+en,'Не собирать '+ru)
    for en,ru in {'hair and wool':'волосы и шерсть','skins':'шкуры','other objects':'прочие предметы','skulls':'черепа','corpses':'трупы','shells':'панцири и раковины','bones':'кости'}.items():
        label('Workers save '+en,'Сохранять '+ru)
        label('Workers dump '+en,'Выбрасывать '+ru)
    for en,ru in {'your death items':'вещи павших жителей','other death items':'вещи погибших чужаков','used ammunition':'использованные боеприпасы','toppled building items':'обломки построек','cages from sprung traps':'клетки из сработавших ловушек','your dead':'тела погибших жителей','other non-hunted dead':'чужие тела, кроме охотничьей добычи'}.items():
        other = en == 'other non-hunted dead'
        label('Claim '+('other dead' if other else en),('Брать ' if other else 'Разрешить забирать ')+ru)
        label('Forbid '+en,('Не брать ' if other else 'Запретить забирать ')+ru)
        # Only 48 cells remain to the right of the switch.
        if other:
            siege = 'В осаду не брать чужие тела, кроме добытой дичи'
        elif en=='cages from sprung traps':
            siege = 'В осаду не брать '+ru
        else:
            siege = 'При осаде не брать '+ru
        assert len(siege)<=48, siege
        label('Forbid '+en+' during sieges',siege)
    for en,ru in {'floor/wall cleaning':'уборку полов и стен','trap cleaning':'чистку ловушек','trap rearming':'перезарядку ловушек'}.items():
        label('Allow '+en,'Разрешить '+ru)
        label('Forbid '+en,'Запретить '+ru)
        label('Forbid '+en+' during sieges','При осаде запрещать '+ru)

