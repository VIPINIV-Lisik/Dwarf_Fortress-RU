"""Repeated game progress messages, including paired save and load phases."""
from common import load_terms


def apply(t):
    # All six actions take a genitive noun. Use only native keys.
    actions = (
        ('Saving', 'Сохранение'), ('Loading', 'Загрузка'),
        ('Sorting', 'Сортировка'), ('Processing', 'Обработка'),
        ('Generating', 'Создание'), ('Finalizing', 'Завершаем создание'),
    )
    for name, genitive in load_terms('world-progress.tsv').items():
        found = False
        for verb, label in actions:
            key = f'{verb} {name}...'
            if key in t.data['exe_dict']:
                t.term(key, f'{label} {genitive}...', 'existing')
                found = True
        if not found:
            raise ValueError(f'No progress message for {name!r}')

    t.exe_rows("""
3469 Неорганические материалы...
3509 Организации...
3513 Схемы строения тела...
13119 Исправление ошибки — выгруженный предмет всё ещё в игре:
Исправлена запись Nemesis с ID
, ID существа
13124 Сброшена ошибочная отметка о лежащем в клетке существе
Восстановление данных об отряде для существа №
Сброшена ошибочная отметка о занятой существом клетке
""")
