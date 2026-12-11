# BUILD: v1.0-sys-modules-architecture-catalog | DATE: 2026-12-11 17:54
# ENCODING: UTF-8 (no BOM)
# CODE: (sys_modules_catalog_v10_architecture_map_u8) — Defines structured Russian descriptions, domain roles, and key function maps for all sys-modules/* files and writes sys-modules/README.md

import os

DOMAIN_DOCS = {
    'parser': 'Ядро новой меты разбора названий, выделения чистых веток игр, исключения неигровых разделов и слияния баз.',
    'bridge': 'Серверный мост данных: SQLite-поиск по категориям, обогащение карточек, парсер BB-кодов и рендер страницы Info (/slide).',
    'console': 'Интерфейс главной консоли: отрисовка меню, статусы свежести баз, защищённый ввод команд и управление сервером.',
    'steam': 'Управление лимитом запросов Steam API (HP) и синхронизация кнопки Старт/Пауза без мерцания интерфейса.',
    'updater': 'Защита конвейера обновлений от обрезки хвостов буфера (# END_CHUNK) и точная диагностика синтаксиса.',
}

SYS_MODULES_ROLES = {
    'sys-modules/modules_catalog.py': 'Каталог доменов и карта функций всех модулей папки sys-modules/ с автогенерацией sys-modules/README.md',
    'sys-modules/parser/game_core.py': 'Новое ядро выделения ветки игры: очистка префиксов, статусов, изданий, хвостов, двуязычных имён (Eng / Рус) и определение сборников',
    'sys-modules/parser/raw_branches.py': 'Тонкий прокси-маршрутизатор, направляющий extract_raw_branch() в новое ядро sys-modules/parser/game_core.py',
    'sys-modules/parser/hybrid_merger.py': 'Объединение games_info.json и database.json, слияние сидов/хешей по точному и базовому ключу, отсев исключённых категорий',
    'sys-modules/parser/clean_builder.py': 'Чистый read-only парсер текстовых страниц local_data/textData в database.json без удаления файлов и побочных эффектов',
    'sys-modules/parser/info_builder.py': 'Потоковый сборщик базы games_info.json из архивов local_data/xml/archives/**/*.xml.xz с пропуском удалённых раздач',
    'sys-modules/bridge/bridge_core.py': 'Базовые хелперы моста: пути к SQLite/архивам, нормализация ключей и сборка обогащённого payload для /api/data',
    'sys-modules/bridge/bridge_search.py': 'Дерево категорий и полнотекстовый поиск по модульным базам SQLite для вкладки Поиск (/api/cats, /api/search)',
    'sys-modules/bridge/bridge_slide.py': 'Парсер постеров, скриншотов, спойлеров и метаданных из .xml.xz и рендер HTML-карточки раздачи (/slide)',
    'sys-modules/console/1_console_1.py': 'Утилиты консоли: контроль единственного окна, цвета статуса свежести баз, журнал обновлений и остановка сервера',
    'sys-modules/console/1_console_2.py': 'Главный цикл консоли (main_loop), подменю служебных утилит (service_menu) и маршрутизация команд 0..9',
    'sys-modules/console/input_guard.py': 'Защищённый ввод команд консоли: фильтрация нецифровых залипаний клавиш, очистка Win32 буфера и перехват Ctrl+V',
    'sys-modules/steam/hp_toggle.py': 'Состояние паузы фонового воркера Steam (hp_paused.json) и JS-плагин плавной пилюли HP в веб-оболочке',
    'sys-modules/updater/tail_guard.py': 'Проверка маркера завершения # END_CHUNK и вывод обрезанных строк при SyntaxError во время обновления',
}

def write_sys_modules_readme(base_dir, manifest_files):
    lines = [
        '# Карта архитектуры `sys-modules/`\n',
        'Модульная папка проекта, куда вынесена основная бизнес-логика (корневые `0_`..`99_` оставлены как тонкие роутеры и легаси).\n',
    ]
    by_dom = {}
    for rel, info in sorted(manifest_files.items()):
        if not rel.startswith('sys-modules/'):
            continue
        parts = rel.split('/')
        dom = parts[1] if len(parts) > 2 else 'root'
        by_dom.setdefault(dom, []).append((rel, info))

    for dom, entries in by_dom.items():
        if dom in DOMAIN_DOCS:
            lines.append(f"\n## Домен `{dom}/`\n{DOMAIN_DOCS[dom]}\n")
        else:
            lines.append("\n## Корневой каталог `sys-modules/`\n")
        for rel, info in entries:
            role = SYS_MODULES_ROLES.get(rel) or info.get('role') or 'Модуль подсистемы'
            funcs = ', '.join(f"`{fn}()`" for fn in (info.get('functions') or [])) or '—'
            lines.append(f"- **`{rel}`** — {role}\n  - Функции: {funcs}")

    out_fp = os.path.join(base_dir, 'sys-modules', 'README.md')
    tmp_fp = out_fp + '.tmp'
    with open(tmp_fp, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')
    os.replace(tmp_fp, out_fp)
    return out_fp
