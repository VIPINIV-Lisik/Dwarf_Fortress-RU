"""Options in the main menu and during play. Only change display strings."""
import re


def apply(t):
    # The stock settings templates document the units and threshold semantics.
    # Traffic weights count steps per tile. The store-distance offsets apply to
    # a matching container, not the distance to the stockpile as a whole.
    captions = {
        'Display all errorlogs on screen': 'Показывать на экране все сообщения об ошибках',
        'Scale interface to fit grid height/width': 'Подбирать масштаб интерфейса по размеру сетки',
        ' Desired grid width for scaling (default = 170)': ' Ширина сетки в клетках (по умолчанию 170)',
        ' Desired grid height for scaling (default = 64)': ' Высота сетки в клетках (по умолчанию 64)',
        ' Interface scaling percentage if not fitting width': ' Масштаб при отключённой подгонке под сетку, %',
        'Initial window width (if windowed)': 'Ширина окна при запуске',
        'Initial window height (if windowed)': 'Высота окна при запуске',
        'Window is resizable (takes effect on restart)': 'Разрешить менять размер окна после перезапуска',
        'Maximum interface percentage (not counting minimap/elevation)': 'Макс. ширина интерфейса без мини-карты и шкалы высот, %',
        'Graphical FPS cap (default 50)': 'Предел кадров в секунду (по умолчанию 50)',
        'Use Classic ASCII glyphs': 'Использовать символы ASCII из классической версии',
        'Nearest-neighbor': 'По ближайшему пикселю',
        'Lanczos': 'Фильтр Ланцоша',
        'Autosave the game after embark': 'Сохранять игру сразу после высадки',
        'Announcements show oldest first': 'Показывать старые сообщения первыми',
        'Confirmation window for all embarks': 'Всегда просить подтвердить выбор места высадки',
        'Prepare carefully embark confirmation': 'Подтверждать высадку после подбора отряда и снаряжения',
        'Enable caveins': 'Разрешить обвалы',
        'Enable artifact moods': 'Странные настроения и создание артефактов',
        'Enable testing arena (on next title)': 'Показывать арену при возврате в главное меню',
        'Walking spreads spatter': 'Разносить следы грязи и брызг при ходьбе',
        'Walking spreads spatter (adv mode)': 'Разносить следы грязи и брызг при ходьбе (приключения)',
        'Keyboard cursor enabled': 'Управлять курсором с клавиатуры',
        'Log world generation map rejects': 'Записывать причины отбраковки карт при создании мира',
        'Default embark width': 'Начальная ширина участка высадки',
        'Default embark height': 'Начальная высота участка высадки',
        'Default high traffic path cost': 'Шагов за клетку на предпочтительном пути',
        'Default normal traffic path cost': 'Шагов за клетку на обычном пути',
        'Default low traffic path cost': 'Шагов за клетку на нежелательном пути',
        'Default restricted traffic path cost': 'Шагов за клетку на пути с ограниченным движением',
        'Storage path decrease (# of contained item cap)': 'Сколько вещей учитывать при оценке пути до тары',
        'Storage path decrease (seed bag combine)': 'На сколько клеток считать мешок с теми же семенами ближе',
        'Storage path decrease (bin combine)': 'На сколько клеток считать ларь с такими же вещами ближе',
        'Storage path decrease (bucket combine)': 'На сколько клеток считать ведро с тем же содержимым ближе',
        'Storage path decrease (barrel combine)': 'На сколько клеток считать бочку с тем же содержимым ближе',
        'Population cap': 'Предел численности населения',
        'Strict population cap (includes births)': 'Строгий предел населения с учётом рождаемости',
        'Baby+child cap (percentage of total)': 'Предел числа детей и младенцев, % от числа взрослых',
        'Baby+child cap': 'Предел числа детей и младенцев',
        'Visitor cap': 'Максимальное число посетителей',
        'Cull dead units at': 'Порог числа существ для удаления записей об умерших',
        'Seed cap (per species)': 'Максимальный запас семян каждого вида',
        'Total seed cap': 'Общий предел запаса семян',
        'Engravings start obscured': 'Скрывать изображения на новых гравюрах',
        'Show improvement quality in item names': 'Отмечать качество отделки в названиях предметов',
        'Show numeric liquid levels': 'Показывать глубину жидкости цифрами',
        'Show up/down arrows on ramps at current elevation': 'Показывать стрелки на пандусах текущего уровня',
        'Number of lower elevation layers to show': 'Сколько уровней показывать ниже текущего',
        'Show all historical events in engravings etc.': 'Показывать полную историю сцен на гравюрах и вещах',
        'Nickname position (fort mode)': 'Как показывать прозвища в крепости',
        'Nickname position (adv mode)': 'Как показывать прозвища в приключениях',
        'Nickname position (legends mode)': 'Как показывать прозвища в «Легендах»',
        'Replace first': 'Вместо имени',
        'Centralize': 'Между именем и фамилией',
        'Replace all': 'Только прозвище',
        'Grazing coefficient (higher = less grass)': 'Коэффициент выпаса (чем выше, тем меньше нужно травы)',
        'Show frames-per-second': 'Показывать частоту кадров',
        'Game frames-per-second cap (default 100)': 'Предел тактов игры в секунду (по умолчанию 100)',
        'Key hold milliseconds before repeat': 'Задержка до первого повтора клавиши, мс',
        'Milliseconds for each key repeat': 'Интервал между повторами клавиши, мс',
        'Number of key repeats before accelerating': 'Число повторов до ускорения',
        'Maximum key repeat acceleration multiplier': 'Во сколько раз можно ускорить повтор клавиши',
        'Milliseconds interface shutdown after recenter': 'Задержка ввода после перемещения камеры к цели, мс',
        'Maximum embark dimension': 'Максимальная длина стороны участка высадки',
        'Display worn clothing dyes (fort mode)': 'Цвет одежды вместо цвета профессии (крепость)',
        'Display worn clothing dyes (adv mode)': 'Цвет одежды вместо цвета профессии (приключения)',
        'Classic varied ground tiles': 'Разные символы для почвы в классическом режиме',
        'Show rectangle dimensions': 'Показывать размеры выделенной области',
        'Compressed saves (recommended!)': 'Сжимать файлы сохранений (рекомендуется)',
        'Average Seconds Between Tracks/Interludes (Fortress): ': 'Средняя пауза между композициями (крепость), с: ',
        'Audio has been manually disabled.': 'Звук отключён в настройках игры.',
    }
    for axis,ru in (('Horizontal','по горизонтали'),('Vertical','по вертикали')):
        for suffix,domain in (('',''),(' (fast)','быстрой '),(' (world)',''),(' (world, fast)','быстрой ')):
            where='карты мира ' if 'world' in suffix else ''
            captions[f'{axis} keyboard scroll tiles{suffix}']=f'Шаг {domain}прокрутки {where}{ru}, клеток'
    # Existing fragments keep the user's actual key name between them.
    captions.update({
        ' to save a macro to a file.': ' для сохранения макроса в файл.',
        ' to load a macro.': ' для загрузки макроса.',
        ' to record/stop recording a macro.': ' для начала или остановки записи макроса.',
        ' to play back a recorded macro.': ' для воспроизведения записанного макроса.',
        'Secondary Select': 'Дополнительный выбор',
        'Select all': 'Выделить всё',
        'Leave screen': 'Вернуться на предыдущий экран',
        'Toggle Fullscreen': 'Включить или выключить полноэкранный режим',
        'Increase FPS limit': 'Повысить предел скорости игры',
        'Decrease FPS limit': 'Снизить предел скорости игры',
        'Change tab or highlight selection': 'Сменить вкладку или выделение',
        'Change tab or highlight selection, secondary': 'Сменить вкладку или выделение (доп.)',
        'Mouse-context scrollbar up': 'Прокрутить область под курсором вверх',
        'Mouse-context scrollbar down': 'Прокрутить область под курсором вниз',
        'Mouse-context scrollbar page up': 'Область под курсором на страницу вверх',
        'Mouse-context scrollbar page down': 'Область под курсором на страницу вниз',
        'Macro, Record': 'Начать или остановить запись макроса',
        'Macro, Play': 'Воспроизвести макрос',
        'Macro, Save': 'Сохранить макрос',
        'Macro, Load': 'Загрузить макрос',
        'Command repeat prefix-key': 'Задать число повторов следующей команды',
        'String: Backspace': 'Стереть предыдущий символ',
    })
    for src,dst in captions.items():
        assert src in t.data['exe_dict'] or src in t.data['dictionary'],src
        t.term(src,dst,'existing')
    directions={'up':'вверх','down':'вниз','left':'влево','right':'вправо'}
    for key in sorted(set(t.data['dictionary'])|set(t.data['exe_dict'])):
        m=re.fullmatch(r'(Adventure: )?[Mm]ove view/cursor (up|down|left|right)( \(z\))?(?:, (fast|aux))?',key)
        if m:
            prefix,direction,level,pace=m.groups()
            move=directions[direction]
            if level:move='на уровень '+('выше' if direction=='up' else 'ниже')
            label=('Приключения — ' if prefix else '')+'Камера или курсор '+move
            if pace:label+=', быстро' if pace=='fast' else ' (доп.)'
            t.term(key,label,'existing')
        m=re.fullmatch(r'String: Character (0[3-9]\d|1[0-2]\d)',key)
        if m and 32<=int(m[1])<=126:
            char=chr(int(m[1]))
            label='Пробел' if char==' ' else 'Ввести «'+char+'»'
            t.term(key,f'{label} (код {m[1]})','existing')
        m=re.fullmatch(r'Custom: (.*?)(Up|Down|Left|Right)',key)
        if m and 'Pg' not in key:
            t.term(key,'Сочетание: '+m[1]+directions[m[2].lower()],'existing')
    # Never translate a free-standing number or a preposition as a key.
    for mod in ('','Shift+','Ctrl+','Alt+','Shift+Ctrl+','Shift+Alt+','Ctrl+Alt+'):
        t.term(mod+'Page Up',mod+'PgUp','ui')
        t.term(mod+'Page Down',mod+'PgDn','ui')
    for mod in ('Shift','Ctrl','Alt','Shift+Ctrl','Shift+Alt','Ctrl+Alt'):
        for en,ru in directions.items():
            t.term(mod+'+'+en.title(),mod+'+'+ru,'ui')
        for d in ('up','down'):
            t.term(mod+'+Mwheel '+d,mod+'+колесо '+directions[d],'ui')
        for n in range(10):
            t.term(mod+'+Numpad '+str(n),mod+'+цифр. '+str(n),'ui')
