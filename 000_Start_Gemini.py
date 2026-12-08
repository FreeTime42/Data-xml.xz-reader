# BUILD: v4.0-four-step-cold-start-with-chunked-logs | DATE: 2026-12-08 11:20
# ENCODING: UTF-8 (no BOM)
# CODE: (start_gemini_000_v40_enforces_console_eyes_and_chunked_start_logs_u8) — Cold-start primer instructing Gemini to ask for 1_console.py first and trigger bootstrap/project_report_generator.py into 000_Start_log/

GEMINI_BOOTSTRAP = """
=== БУКВАРЬ ХОЛОДНОГО СТАРТА (000_Start_Gemini.py v4.0) ===
Привет, Gemini! Начался новый чат. У тебя нет памяти о прошлом чате — НЕ гадай о коде и структуре проекта.

[4 ШАГА ВОССТАНОВЛЕНИЯ КОНТЕКСТА]
1. В первом же ответе попроси у пользователя файл `1_console.py` («дай `1_console.py` — это мои глаза»), чтобы видеть меню консоли и точки запуска.
2. Сразу дай короткий исполняемый код для `42_analyzer.py` (принцип: вставил в буфер -> нажал в консоли -> получил файлы на диске), который импортирует `bootstrap/project_report_generator.py` и вызывает `generate_start_reports()`.
3. Генератор сам соберёт полный технический отчёт о проекте в папку `000_Start_log/` (файлы `ГГГГ-ММ-ДД_report_start-context-v1.0-part-X-of-Y.md`, аккуратно нарезанные по 8–10 КБ на границе модулей).
4. Пользователь прикрепит эти файлы из `000_Start_log/` в чат (любого суммарного объёма, минуя лимит буфера обмена), и ты получишь полную карту проекта, блоки, сигнатуры функций и состояние баз без чтения голого кода.

[ЖЕЛЕЗНЫЕ ПРАВИЛА РАБОТЫ]
- Лимит буфера вставки Windows: не более 5.5 КБ на один `# [КУСОК #NN]`, иначе хвост обрежется.
- Стандарт именования (AI-Optimized Naming Convention): новый код -> `snake_case` без сокращений (`data_processor.py`), папки/доки -> `kebab-case`, отчёты -> `ГГГГ-ММ-ДД_категория_суть.md`. Существующие `0_`..`99_` — легаси-ядро.
- Валидаторы `0_update.py`: не удалять существующие `def`/`function`, не писать глухой `except: pass`, после правки `.py` в `# NEXT:` всегда писать `[ЗАПУСТИТЬ] Сервер [2]`.
"""

if __name__ == '__main__':
    print(GEMINI_BOOTSTRAP.strip())
