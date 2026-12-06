# BUILD: v3.1-help-steam-4tabs-and-modal-info | DATE: 2026-12-06 11:22
# ENCODING: UTF-8 (no BOM)
# CODE: (doc_99help_v31_updates_console_guide_for_steam_and_4_tabs_u8) — Updates 99_help.py console guide for 4 tabs, Steam integration, modal Info, and column sorting
import sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')

def show_help():
    print("\n============================================================")
    print("           КАК ПОЛЬЗОВАТЬСЯ ПРОГРАММОЙ — ПРОСТАЯ ПАМЯТКА      ")
    print("============================================================")
    print("\n[2] Открыть каталог в браузере (4 вкладки):")
    print("    • Сортировка: ветки игр, теги, оценки Steam, сортировка по")
    print("      клику на Размер/Сиды/Скачано, кнопки Σ и модал Info.")
    print("    • В шапке: индикатор HP Steam и кнопки Обн.: Синие/Красные/Зелёные.")
    print("    • База XML: индексация *.xml.xz в SQLite и поиск по архиву.")
    print("    • Ветки / Тест: живая база по разделам и песочница проверки.")
    print("\n[3] Собрать свежие сиды и новинки с форума:")
    print("    Откройте страницу раздела в браузере и нажмите Ctrl+A -> Ctrl+C.")
    print("    Программа сама сохранит её и покажет, какие страницы остались.")
    print("    Для выхода и автосборки базы нажмите ПРОБЕЛ.")
    print("\n[6] Где лежат все базы и файлы?")
    print("    В папке local_data/ — она скрыта от GitHub, ваши данные в безопасности.")
    print("\n[9] Подготовка папки для GitHub:")
    print("    Убирает временные файлы в local_data/private/, оставляя чистый код.")

if __name__ == '__main__':
    show_help()
    input("\nНажмите Enter, чтобы вернуться в меню...")
