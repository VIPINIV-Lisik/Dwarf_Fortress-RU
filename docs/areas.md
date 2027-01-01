# Где искать правки DF-RU

Пути к модулям относительны к `work/`. У каждого раздела есть короткое имя для `python -B work/ctx.py brief ИМЯ "задача"`. Последнее поле строки указывает подходящий фильтр проверок.

## ui — меню, настройки, подсказки
edits/terms/interface.tsv, edits/terms/interface-ui.tsv, edits/terms/options.tsv, edits/terms/macro-keys.tsv, edits/b_wrap.py, adaptation/help.lua · docs/options.md · test options

## fort — крепость, мастерские, должности
edits/terms/fortress-jobs.tsv, edits/terms/workshop-jobs.tsv, edits/terms/fortress-notices.tsv, edits/terms/roster.tsv, edits/y_workshops.py, adaptation/ru-view.lua, adaptation/roster.lua · docs/fortress-ui.md, docs/term-tables.md · test workshop, test fort_life

## tsv — таблицы перевода, ключи и подстановки
edits/terms, common.py, edits/l_language.py, edits/i_announcements.py, check_translation.py, ../qa/reviewed.tsv · docs/term-tables.md · test translation_ci, test term_tables

## adv — приключения, журнал, бестиарий
edits/terms/journal.tsv, edits/terms/field-messages.tsv, edits/terms/adventure-reports.tsv, edits/terms/skill-hints.tsv, adaptation/log.lua, adaptation/bestiary.lua · docs/adventure-ui.md · test field_messages, test adv_ui_hints

## legends — хроники, книги, реликвии
edits/f_legends.py, edits/legend_terms.tsv, edits/terms/legend-past.tsv, edits/t_english.py, adaptation/legends.lua, adaptation/legend_past.lua, adaptation/chapters.lua, adaptation/manuscripts.lua · docs/legends-artifacts.md · test legend_events, test legend_tense, test legend_actors

## combat — боевые сообщения
edits/c_combat.py, adaptation/combat.lua, adaptation/reports.lua, adaptation/wayfarer.lua · docs/adventure-combat.md · test 114_combat

## lua — проверка Lua после редактирования перевода
adaptation/grammar.lua, adaptation/manuscripts.lua, adaptation/ru-view.lua, adaptation/log.lua, adaptation/combat.lua, test_lua_wording.py · docs/translation.md · test lua_wording

## names — имена, склонение, согласование
edits/h_names.py, edits/j_cases.py, edits/_glossary.py, edits/legend_terms.tsv, edits/terms/office-cases.tsv, edits/terms/structures.tsv, adaptation/grammar.lua, adaptation/subjects.lua, export_glossary.py · docs/translation.md · test nameforms, test glossary, test legend_grammar_audit

## people — личность, мысли, потребности
edits/zz_character_ui.py, edits/terms/personality-ui.tsv, adaptation/character.lua, adaptation/sheets.lua · docs/fortress-life.md · test merge_people

## items — предметы, материалы, существа
edits/y_natural_items.py, edits/terms/item-ui.tsv, adaptation/items.lua, adaptation/inventory.lua · docs/adventure-items.md · test coin_cards

## arts — музыка, поэзия, описания произведений
edits/g_stage.py, edits/terms/performances.tsv, edits/terms/music-forms.tsv, edits/terms/poetic-forms.tsv, edits/terms/verse-lines.tsv, adaptation/chapters.lua, adaptation/story.lua, music_lex.py · docs/translation.md · test test_arts, test music, test book

## build — сборка и установщик
../launcher/rebuild.py, common.py, originals.py, localize.py, ../launcher/pack.py, ../launcher/src/Package.cs · docs/build.md · test rebuild · проверка содержимого в launcher/tests/check_payload.py

## repo — документация, лицензии и GitHub
../README.md, ../CONTRIBUTING.md, ../LICENSE.md, AUTHORS.txt, ../.github/ISSUE_TEMPLATE, ../.github/workflows/translation.yml, test_repository.py · docs/install.md, docs/development.md, docs/build.md · test repository, test translation_ci

## python — импорты и проверка исходников
test_imports.py, common.py, localize.py, legend_fixture.py, ../ruff.toml · docs/build.md · test imports
