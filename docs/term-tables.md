# Где менять переводы в TSV

Все таблицы из этого указателя лежат в `work/edits/terms`. На экранах игры одна и та же английская строка может означать разные вещи. Например, у `Dig` в команде разметки перевод «копать», а в списке клавиш крепости — «раскопки».

В полной рабочей копии начните с `python -B work/ctx.py find "Make cheese" --path fortress-jobs.tsv`. В архиве для пересборки откройте нужную таблицу по ссылке ниже. Сохраняйте файл в UTF-8 без заголовка. Разделитель — одна табуляция. Сохраняйте регистр, кавычки, пробелы по краям и порядок строк. В редакторе таблиц отключите автоматическую обработку кавычек, чисел и формул. Кавычка в начале фразы бывает частью игрового текста.

## Как выбрать источник

В обычной таблице слева стоит ключ, справа — перевод. Меняйте только перевод. Если вместо него стоит `@term inventory.tsv`, откройте [inventory.tsv](../work/edits/terms/inventory.tsv) и найдите **тот же ключ**. Например, строка `You have nothing left to fire.` берёт оттуда текст для инвентаря и журнала. Сборщик сохраняет порядок строк и проверяет точное совпадение ключей с пробелами. Допустима одна ссылка на таблицу из той же папки. В её правой колонке должен быть текст.

Если в строке есть `{X}`, `{A}` или `{B}`, это подстановки игры. В сообщениях их можно переставлять и склонять. Например, в шаблоне `Предмет «{A}» у {X:gen}` имя стоит в родительном падеже. Суффиксы `:gen`, `:dat`, `:acc`, `:ins`, `:pre` обозначают родительный, дательный, винительный, творительный и предложный падежи. Не меняйте число и имена подстановок. Отдельные пометы в ключах реплик, например `{X@skill}`, помогают игре распознать тип значения.

## Крепость

| Что видно в игре | Таблицы | Особенности |
| --- | --- | --- |
| Задания и отмена работ | [fortress-jobs.tsv](../work/edits/terms/fortress-jobs.tsv), [workshop-jobs.tsv](../work/edits/terms/workshop-jobs.tsv) | Первая таблица обновляет существующие задания, вторая добавляет новые в мастерские. Дублировать ключи нельзя. |
| Содержимое сохранений и ошибки загрузки | [save-types.tsv](../work/edits/terms/save-types.tsv), [load-errors.tsv](../work/edits/terms/load-errors.tsv) | Сохраняйте пробел перед именем файла. Ключ `autosave ` формирует путь на диске и должен оставаться в исходном виде в `exe_dict`. |
| Предпочтения персонажей и события на местности | [preference-labels.tsv](../work/edits/terms/preference-labels.tsv), [terrain-reports.tsv](../work/edits/terms/terrain-reports.tsv) | В первой таблице встречаются части предложений с пробелами по краям. |
| Действия жителей и перемещение | [activity-goals.tsv](../work/edits/terms/activity-goals.tsv) | Сохраняйте английские названия действий. Их положение в словаре игры проверяет сборщик. |
| Прибытие гостей, угрозы, просьбы и другие уведомления | [fortress-notices.tsv](../work/edits/terms/fortress-notices.tsv), [fortress-events.tsv](../work/edits/terms/fortress-events.tsv) | В первой таблице встречаются части одной фразы. Во второй лежат целые сообщения с подстановками. |
| Общий журнал и события жителей | [announcements.tsv](../work/edits/terms/announcements.tsv), [citizen-reports.tsv](../work/edits/terms/citizen-reports.tsv) | Для строк, начинающихся с `{X} `, сборщик сам создаёт вариант с артиклем `The`. |
| Приход переселенцев, караваны и торговля | [migrants.tsv](../work/edits/terms/migrants.tsv), [caravans.tsv](../work/edits/terms/caravans.tsv) | Для переселенцев предел составляет 80 знаков. У торговцев пробелы по краям перевода восстанавливаются по ключу. |
| Заказы и управление | [work-orders.tsv](../work/edits/terms/work-orders.tsv), [administration.tsv](../work/edits/terms/administration.tsv) | Сверяйте начало и продолжение подсказки вместе. Например, `Amount of ` заканчивается пробелом. |
| Размещение построек | [placement-help.tsv](../work/edits/terms/placement-help.tsv), [placement.tsv](../work/edits/terms/placement.tsv), [furniture.tsv](../work/edits/terms/furniture.tsv), [levers.tsv](../work/edits/terms/levers.tsv), [access.tsv](../work/edits/terms/access.tsv) | Для инструкций в первой таблице доступно 42 знакоместа. Короткая кнопка рычага и название задания могут различаться. |
| Зоны и помещения | [zones.tsv](../work/edits/terms/zones.tsv), [zone-names.tsv](../work/edits/terms/zone-names.tsv) | К названиям из второй таблицы сборщик добавляет «без названия». |
| Отряды, снаряжение и приказы | [squad.tsv](../work/edits/terms/squad.tsv), [squad-reasons.tsv](../work/edits/terms/squad-reasons.tsv) | Для причин отмены приказов скобки и разделительный пробел добавляются при сборке. |
| Карта мира, связи и миссии | [world-map.tsv](../work/edits/terms/world-map.tsv), [missions.tsv](../work/edits/terms/missions.tsv) | Отдельные фрагменты стоят перед именем или названием поселения. |
| Разметка и планы | [designation-tools.tsv](../work/edits/terms/designation-tools.tsv), [designations.tsv](../work/edits/terms/designations.tsv) | Для инструмента сборщик также создаёт подпись с «План — ». |
| Клавиши в меню управления | [designation-keys.tsv](../work/edits/terms/designation-keys.tsv), [fortress-keys.tsv](../work/edits/terms/fortress-keys.tsv), [unit-keys.tsv](../work/edits/terms/unit-keys.tsv), [building-keys.tsv](../work/edits/terms/building-keys.tsv) | Ищите часть ключа после `Designate, `, `Main: `, `Unit ` или `Hotkey: Building, `. Торговый пост берётся из [structures.tsv](../work/edits/terms/structures.tsv). |
| Правосудие и допросы | [justice-panel.tsv](../work/edits/terms/justice-panel.tsv), [justice-plots.tsv](../work/edits/terms/justice-plots.tsv), [justice-evidence.tsv](../work/edits/terms/justice-evidence.tsv), [justice-interrogations.tsv](../work/edits/terms/justice-interrogations.tsv) | У ключей сохраняйте исходные пробелы. В переводе отступы по краям добавляет сборщик. |
| Встречи и вербовка агентов | [justice-meetings.tsv](../work/edits/terms/justice-meetings.tsv), [justice-recruitment.tsv](../work/edits/terms/justice-recruitment.tsv) | Эти же формулировки используются в «Легендах». |

## Настройки, приключения и разговоры

| Что видно в игре | Таблицы | Особенности |
| --- | --- | --- |
| Настройки и клавиши | [options.tsv](../work/edits/terms/options.tsv), [macro-keys.tsv](../work/edits/terms/macro-keys.tsv) | Между частями подсказки может появиться назначенная игроком клавиша. |
| Создание персонажа | [skill-hints.tsv](../work/edits/terms/skill-hints.tsv) | Сверяйте смысл подсказок к навыкам и характеристикам в узкой и широкой панелях. |
| Удары и их последствия | [combat-effects.tsv](../work/edits/terms/combat-effects.tsv) | Сохраняйте пробелы по краям фраз, к которым игра присоединяет часть тела или предмет. |
| Стихи, музыка и выступления | [performance-actions.tsv](../work/edits/terms/performance-actions.tsv) | Один и тот же английский ключ может занимать несколько позиций в словаре. |
| Действия героя | [adventure-reports.tsv](../work/edits/terms/adventure-reports.tsv) | Одна запись обновляет сообщение на экране и в журнале. |
| Зима и снег | [winter-reports.tsv](../work/edits/terms/winter-reports.tsv), [winter-terms.tsv](../work/edits/terms/winter-terms.tsv), [winter-cases.tsv](../work/edits/terms/winter-cases.tsv) | Сообщения используются также в репликах. В третьей таблице шесть падежных форм в порядке И, Р, Д, В, Т, П. |
| Реплики окружающих | [nearby-remarks.tsv](../work/edits/terms/nearby-remarks.tsv), [relative-remarks.tsv](../work/edits/terms/relative-remarks.tsv) | Во второй таблице четыре поля. После английского ключа укажите кого изгнали, с кем встретились и кто напал. Предлог «с» или «со» добавляется при сборке. |
| Чувства в разговоре | [emotion-replies.tsv](../work/edits/terms/emotion-replies.tsv), [emotion-absence.tsv](../work/edits/terms/emotion-absence.tsv), [emotion-forms.tsv](../work/edits/terms/emotion-forms.tsv) | Во второй таблице нужен текст после «Признать, что». В третьей пять полей в порядке ключ, родительный падеж, обычное чувство, сильное чувство, оборот с предлогом «с». |

## Проверка правок

Из корня подготовленной рабочей копии выполните `python -B work/localize.py` и затем `python -B work/ctx.py test 327 --run`. Для архива исходников доступен прямой запуск `python -B work/test_term_tables.py` после локальной сборки. Тест сравнивает содержимое таблиц с готовым переводом и проверяет повреждённые строки, ссылки и подстановки. Если изменили только TSV, перед проверкой всё равно нужна свежая сборка в `work/build`.

В полной рабочей копии дополнительно проверьте нужный экран. Для крепости подходят №88 и №97, для журнала №91, для реплик №135, для подсказок №69 и №70, для зимы №301 и для настроек №196. Эти сценарии используют архивные записи из `work/screens`. Инструкция по получению языкового пакета и установщика находится в [описании сборки](build.md).
