from common import *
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
    for section,ru in [
        ('adventure','приключения'),('general variables','общих параметров'),('artifacts','артефактов'),('nemeses','исторических личностей'),
        ('cultural identities','культур'),('agreements','договоров'),('army controllers','командования армиями'),('army tracking info','перемещений армий'),
        ('dance forms','танцев'),('scales','музыкальных гамм'),('poetic forms','поэтических форм'),('musical forms','музыкальных форм'),
        ('belief systems','верований'),('image sets','изображений'),('rhythms','ритмов'),('occupations','занятий'),
        ('plot info','сведений о заговорах'),('world','мира'),('divination sets','способов гадания'),('announcements','оповещений'),
        ('events','событий'),('mandates','указов'),('effects','эффектов'),('entities','организаций'),('coins','монет'),
        ('squads','отрядов'),('work quotas','норм выработки'),('plot events','хода заговоров'),('interaction instances','взаимодействий'),
        ('written content','письменных трудов'),('formations','построений'),('activities','занятий'),('vehicles','транспорта'),
        ('armies','армий'),('incidents','происшествий'),('crimes','преступлений'),('random objects','случайных объектов'),
        ('jobs','заданий'),('schedules','расписаний'),('items','предметов'),('units','существ'),('machines','машин'),
        ('flow guides','направлений потоков'),('projectiles','снарядов'),('buildings','построек')]:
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
    t.lines("""
SDL initialization failure|Не удалось запустить SDL
SDL initialization failure, trying windowed mode|Не удалось запустить SDL. Пробуем оконный режим.
Warning Modal|Предупреждение
Crashed before main menu. Yikes!|Сбой при запуске игры, до появления главного меню.
Error 1|Ошибка 1
Error 2|Ошибка 2
""",'ui')

