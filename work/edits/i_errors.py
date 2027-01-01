from common import load_terms


def apply(t):
    # Steam Workshop and save diagnostics. Keep raw file keys, paths and
    # diagnostic names in the game's logs unchanged.
    failures={
        'not logged on':'войдите в Steam','timeout':'время ожидания истекло',
        'banned':'публикация заблокирована','insufficient privilege':'недостаточно прав',
        'limit exceeded':'превышено ограничение','access denied':'доступ запрещён',
        'invalid param':'неверный параметр','invalid parameter':'неверный параметр',
        'service unavailable':'служба недоступна','service read only':'служба доступна только для чтения',
        'duplicate name':'это имя уже занято','duplicate request':'такой запрос уже отправлен',
        'file not found':'файл не найден','general failure':'неизвестная ошибка','locking failed':'файл занят',
    }
    for action,term in [('creation','создать'),('submission','опубликовать')]:
        k='Item '+action+' failed'
        v='Не удалось '+term+' материал в Мастерской'
        for info,r in failures.items():
            t.term(k+': '+info+'.',v+' Steam. '+r[0].upper()+r[1:]+'.','both')
        t.term(k+'. (code ',v+' Steam (код ','both')
    # Use the same genitive as in the corresponding progress message.
    progress=load_terms('world-progress.tsv')
    def saved(section):
        return section,progress[section]
    for section,ru in [
        ('adventure','приключения'),('general variables','общих параметров'),('artifacts','артефактов'),('nemeses','записей Nemesis'),
        saved('cultural identities'),saved('agreements'),('army controllers','командования армиями'),('army tracking info','перемещений армий'),
        ('dance forms','танцев'),('scales','музыкальных гамм'),('poetic forms','поэтических форм'),('musical forms','музыкальных форм'),
        saved('belief systems'),saved('image sets'),('rhythms','ритмов'),saved('occupations'),
        ('plot info','сведений о заговорах'),('world','мира'),saved('divination sets'),saved('announcements'),
        ('events','событий'),saved('mandates'),('effects','эффектов'),saved('entities'),('coins','монет'),
        ('squads','отрядов'),saved('work quotas'),('plot events','хода заговоров'),('interaction instances','взаимодействий'),
        saved('written content'),saved('formations'),saved('activities'),('vehicles','транспорта'),
        ('armies','армий'),saved('incidents'),('crimes','преступлений'),('random objects','случайных объектов'),
        ('jobs','заданий'),('schedules','расписаний'),saved('items'),('units','существ'),saved('machines'),
        saved('flow guides'),('projectiles','снарядов'),saved('buildings')]:
        t.term('Crash while saving '+section,'Сбой при сохранении '+ru,'ui')
    for key,v in [('closing files','закрытие файлов'),('offloading units','выгрузка существ'),('creating directories','создание папок'),('allocating space','выделение места'),('offloading art','выгрузка изображений'),('setting up the save game','подготовка файлов')]:
        t.term('Crash while saving ('+key+')','Сбой при сохранении ('+v+')','ui')
    for part,ru in [('materials','материалов'),('plants','растений'),('environment','окружающей среды'),('items','предметов'),
        ('buildings','построек'),('creatures','существ'),('bodies','строения тел'),('extinct creatures','вымерших существ'),
        ('entities','организаций'),('interactions','взаимодействий'),('reactions','производственных операций'),('world map','карты мира'),
        ('music','музыки'),('interface','интерфейса'),('procedural objects','создаваемых игрой объектов'),('languages','языков'),
        ('text','текстов'),('descriptors','описаний')]:
        t.term('Failed to find vanilla '+part+' header.','Не найден заголовок основных данных '+ru+'.','ui')
        if part in ('plants','descriptors','buildings','items','creatures','interactions','extinct creatures'):
            t.term('Failed to find vanilla '+part+' graphics header.','Не найден заголовок графических данных '+ru+'.','ui')
    t.terms_tsv('errors.tsv', layer='ui')
    t.terms_tsv('definition-errors.tsv', layer='existing')

