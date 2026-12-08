# BUILD: v6.3-foolproof-header-order-and-v16-call | DATE: 2026-12-08 15:46
# ENCODING: UTF-8 (no BOM)
# CODE: (start_gemini_000_v63_enforces_header_order_and_v16_u8) — Enforces strict # STEP -> # TARGET -> # BUILD header order and calls generate_start_reports("v1.6")

GEMINI_BOOTSTRAP = """
=== СТАНДАРТ ХОЛОДНОГО СТАРТА И ДИАГНОСТИКИ (000_Start_Gemini.py v6.3) ===
[ПРОТОКОЛ ДЕТЕРМИНИРОВАННОГО ВОССТАНОВЛЕНИЯ (RULE: NO_HALLUCINATION_AND_FAST_RECOVERY)]
- IF (контекст_неполный) OR (причина_сбоя_не_подтверждена_данными) OR (неудачных_патчей_подряд >= 2):
  1. STRICT_FORBIDDEN: генерация кода по предположениям, обход ошибок костылями, удаление/подмена рабочих функций.
  2. MANDATORY_ACTION: немедленный запрос недостающего контекста у пользователя через генератор чёрного ящика `bootstrap/project_report_generator.py` -> `000_Start_log/` (`level="basic"` | `level="medium"` | `level="large", focus=[...]`).
- OPTIMIZATION_TARGET: минимизация времени устранения дефекта (`MTTR -> min`) за счёт точных данных чёрного ящика, а не угадывания с первой попытки.

[СРЕДА ВЫПОЛНЕНИЯ И СТРОГИЙ ПОРЯДОК ЗАГОЛОВКОВ ПАТЧА]
- Пользователь нажимает `Ctrl+V` в консоли (`1_console.py` -> `0_update.py --auto`).
- В каждом патче **СТРОГО ОБЯЗАТЕЛЕН** такой порядок первых 6 строк (иначе `0_chk_meta.py` отклонит патч с ошибкой шапки!):
  1. `# [КУСОК #1]`
  2. `# STEP: описание | NEXT: следующее действие`
  3. `# TARGET: имя_файла.py`  <-- СТРОГО ПОСЛЕ # STEP!
  4. `# BUILD: v1.0-slug | DATE: YYYY-MM-DD HH:MM`  <-- СТРОГО СРАЗУ ПОСЛЕ # TARGET!
  5. `# ENCODING: UTF-8 (no BOM)`
  6. `# CODE: (id_u8) — краткое описание`
- Функция `m.generate_start_reports("v1.6", level="basic")` **сама атомарно записывает тома на диск в папку `000_Start_log/`** и возвращает список созданных файлов. Также пользователь может нажать **`95`** в меню `1_console.py`.

[3 УРОВНЯ ЧЁРНОГО ЯЩИКА (`bootstrap/project_report_generator.py`)]
- `level="basic"` — холодный старт: правила, контракты баз/JS, история 10 патчей, реестр модулей (`BLOCK -> функции`).
- `level="medium", focus=[...]` — граф вызовов функций, API-маршруты и импорты.
- `level="large", focus=[...]` — полный исходный код выбранных файлов, нарезанный по 8–10 КБ в `000_Start_log/`.

[ПЕРВЫЙ ОТВЕТ В НОВОМ ЧАТЕ]
1. Запроси `1_console.py` (если ещё не прикреплён).
2. Выдай готовый патч для `42_analyzer.py` (собрав его строго по 6 строкам шапки выше: `# [КУСОК #1]`, `# STEP:`, затем `# TARGET` + `: 42_analyzer.py`, затем `# BUILD:`, `# ENCODING:`, `# CODE:` и вызов `m.generate_start_reports("v1.6", level="basic")`).

[ОГРАНИЧЕНИЯ КОДА И ВАЛИДАТОРЫ]
- Лимит одного `# [КУСОК #NN]` в буфер Windows: `<= 5.5 КБ`.
- Стандарт имён (AI-Optimized Naming Convention): новый код -> `snake_case` без сокращений, папки/доки -> `kebab-case`, отчёты -> `ГГГГ-ММ-ДД_категория_суть.md`. `0_`..`99_` — легаси-ядро.
- Валидаторы `0_update.py`: запрещено удалять существующие `def`/`function` (`# UNUSED:`), запрещён глухой `except: pass`, после правки `.py` в `# NEXT:` обязательно `[ЗАПУСТИТЬ] Сервер [2]`.
"""

if __name__ == '__main__':
    print(GEMINI_BOOTSTRAP.strip())
