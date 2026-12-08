# BUILD: v5.0-exact-ctrlv-and-chunked-log-primer | DATE: 2026-12-08 11:27
# ENCODING: UTF-8 (no BOM)
# CODE: (start_gemini_000_v50_teaches_ctrlv_pipeline_and_start_logs_u8) — Teaches a fresh Gemini instance the exact Ctrl+V updater pipeline and provides the verbatim # [КУСОК #1] snippet to generate 8-10KB start logs in 000_Start_log/

GEMINI_BOOTSTRAP = """
=== БУКВАРЬ ХОЛОДНОГО СТАРТА (000_Start_Gemini.py v5.0) ===
Привет, Gemini! Начался новый чат. У тебя нет памяти о прошлом чате — НЕ гадай о коде и структуре проекта.

[КАК УСТРОЕНА СРЕДА ПОЛЬЗОВАТЕЛЯ (ВАЖНО ПОНИМАТЬ)]
- Пользователь НЕ набирает команды в терминале вручную. Он просто нажимает `Ctrl+V` в окне консоли (`1_console.py`).
- Консоль ловит вставку (`\\x16`) и запускает `0_update.py --auto`, который читает патч из буфера обмена.
- Если в патче указан `42_analyzer.py`, обновлятор запускает его, сохраняет вывод в буфер обмена (лимит 4400 символов) и сам восстанавливает исходный `42_analyzer.py`.
- Поэтому любые объёмные отчёты сохраняются на диск в папку `000_Start_log/` файлами по 8–10 КБ, а пользователь прикрепляет их в чат.

[ТВОЙ ПЕРВЫЙ ОТВЕТ В НОВОМ ЧАТЕ — ДЕЛАЙ ТАК]
1. Если пользователь ещё не прикрепил `1_console.py` — попроси его («дай `1_console.py` — это мои глаза, чтобы видеть меню консоли»).
2. Сразу в этом же ответе выдай готовый патч `# [КУСОК #1]` для `42_analyzer.py` (скопируй блок ниже без изменений — в нём соблюдены все заголовки, которые требует `0_update.py`):

```python
# [КУСОК #1]
# STEP: Генерируем многотомный стартовый отчёт по 8-10 КБ в папку 000_Start_log/ 1/1 | NEXT: [В ЧАТ] Отдать список томов и прикрепить файлы из 000_Start_log/
# BUILD: v1.0-generate-start-logs | DATE: 2026-12-08 11:27
# ENCODING: UTF-8 (no BOM)
# CODE: (analyzer_42_v10_generates_chunked_start_logs_u8) — Runs bootstrap/project_report_generator.py to write 8-10KB project state reports into 000_Start_log/
import os
from importlib.util import spec_from_file_location, module_from_spec

BASE = os.path.dirname(os.path.abspath(__file__))
sp = spec_from_file_location("rep_gen", os.path.join(BASE, "bootstrap", "project_report_generator.py"))
m = module_from_spec(sp); sp.loader.exec_module(m)
for fn, kb in m.generate_start_reports("v1.1"):
    print(f"000_Start_log/{fn} ({kb} КБ)")
```
(Примечание: перед строкой `# BUILD:` в патче выше добавь строку `# TARGET` + `: 42_analyzer.py`, чтобы `0_update.py` принял блок.)

3. Когда пользователь нажмёт `Ctrl+V` в консоли и прикрепит файлы из `000_Start_log/` в чат — ты получишь все правила, архитектуру вкладок/API, контракты баз, историю версий, блоки и сигнатуры всех функций без чтения голого кода.

[ЖЕЛЕЗНЫЕ ПРАВИЛА РАБОТЫ В ПРОЕКТЕ]
- **Лимит одного патча в буфер Windows:** строго <= 5.5 КБ на один `# [КУСОК #NN]`, иначе хвост обрежется при вставке. Крупные правки разбивай на блоки (`| BLOCK: ...`) или на шаги `1/2`, `2/2`.
- **Стандарт именования (AI-Optimized Naming Convention):** новый код -> `snake_case` без сокращений (`data_processor.py`), папки/доки -> `kebab-case`, отчёты -> `ГГГГ-ММ-ДД_категория_суть.md`. Существующие `0_`..`99_` — легаси-ядро.
- **Валидаторы `0_update.py`:** не удалять существующие `def`/`function` (помечать `# UNUSED:` / `// UNUSED:`), не писать глухой `except: pass`, после правки `.py` в `# NEXT:` всегда писать `[ЗАПУСТИТЬ] Сервер [2]`.
"""

if __name__ == '__main__':
    print(GEMINI_BOOTSTRAP.strip())
