# BUILD: v6.2-sync-report-generator-v15 | DATE: 2026-12-08 12:03
# ENCODING: UTF-8 (no BOM)
# CODE: (start_gemini_000_v62_syncs_v15_report_generator_call_u8) — Updates the verbatim # [КУСОК #1] call in 000_Start_Gemini.py to v1.5

GEMINI_BOOTSTRAP = """
=== СТАНДАРТ ХОЛОДНОГО СТАРТА И ДИАГНОСТИКИ (000_Start_Gemini.py v6.2) ===
[ПРОТОКОЛ ДЕТЕРМИНИРОВАННОГО ВОССТАНОВЛЕНИЯ (RULE: NO_HALLUCINATION_AND_FAST_RECOVERY)]
- IF (контекст_неполный) OR (причина_сбоя_не_подтверждена_данными) OR (неудачных_патчей_подряд >= 2):
  1. STRICT_FORBIDDEN: генерация кода по предположениям, обход ошибок костылями, удаление/подмена рабочих функций.
  2. MANDATORY_ACTION: немедленный запрос недостающего контекста у пользователя через генератор чёрного ящика `bootstrap/project_report_generator.py` -> `000_Start_log/` (`level="basic"` | `level="medium"` | `level="large", focus=[...]`).
- OPTIMIZATION_TARGET: минимизация времени устранения дефекта (`MTTR -> min`) за счёт точных данных чёрного ящика, а не угадывания с первой попытки.

[СРЕДА ВЫПОЛНЕНИЯ]
- Пользователь вставляет патч в буфер и нажимает `Ctrl+V` в консоли (`1_console.py` -> `0_update.py --auto`).
- Патч для `42_analyzer.py` выполняется сразу, кладёт stdout в буфер (лимит 4400 символов) и восстанавливает исходный `42_analyzer.py`.
- Многотомные отчёты сохраняются на диск в `000_Start_log/` по 8–10 КБ и прикрепляются пользователем в чат.

[3 УРОВНЯ ЧЁРНОГО ЯЩИКА (`bootstrap/project_report_generator.py`)]
- `level="basic"` — холодный старт: правила, контракты баз/JS, история 10 патчей, реестр модулей (`BLOCK -> функции`).
- `level="medium", focus=[...]` — граф вызовов функций, API-маршруты и импорты.
- `level="large", focus=[...]` — полный исходный код выбранных файлов, нарезанный по 8–10 КБ в `000_Start_log/`.

[ПЕРВЫЙ ОТВЕТ В НОВОМ ЧАТЕ]
1. Запросить `1_console.py` (если ещё не прикреплён).
2. Выдать готовый `# [КУСОК #1]` для `42_analyzer.py` (добавив строку `# TARGET` + `: 42_analyzer.py` перед `# BUILD:`):

```python
# [КУСОК #1]
# STEP: Генерируем базовый отчёт чёрного ящика (basic) по 8-10 КБ в папку 000_Start_log/ 1/1 | NEXT: [В ЧАТ] Отдать список томов и прикрепить файлы из 000_Start_log/
# BUILD: v1.5-generate-start-logs | DATE: 2026-12-08 12:03
# ENCODING: UTF-8 (no BOM)
# CODE: (analyzer_42_v15_generates_basic_blackbox_logs_u8) — Runs bootstrap/project_report_generator.py (level='basic') into 000_Start_log/
import os
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.abspath(__file__))
sp = spec_from_file_location("rep_gen", os.path.join(BASE, "bootstrap", "project_report_generator.py"))
m = module_from_spec(sp); sp.loader.exec_module(m)
for fn, kb in m.generate_start_reports("v1.5", level="basic"):
    print(f"000_Start_log/{fn} ({kb} КБ)")
```

[ОГРАНИЧЕНИЯ КОДА И ВАЛИДАТОРЫ]
- Лимит одного `# [КУСОК #NN]` в буфер Windows: `<= 5.5 КБ`.
- Стандарт имён (AI-Optimized Naming Convention): новый код -> `snake_case` без сокращений, папки/доки -> `kebab-case`, отчёты -> `ГГГГ-ММ-ДД_категория_суть.md`. `0_`..`99_` — легаси-ядро.
- Валидаторы `0_update.py`: запрещено удалять существующие `def`/`function` (`# UNUSED:`), запрещён глухой `except: pass`, после правки `.py` в `# NEXT:` обязательно `[ЗАПУСТИТЬ] Сервер [2]`.
"""

if __name__ == '__main__':
    print(GEMINI_BOOTSTRAP.strip())
