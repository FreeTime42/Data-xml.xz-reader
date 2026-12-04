# -*- coding: utf-8 -*-
# TARGET: 99_help.py
# BUILD: v2.9-friendly-human-docs | DATE: 2026-12-04 22:35 | ENCODING: UTF-8 (no BOM)
# CODE: (doc_99help_v29_rewrites_help_in_simple_friendly_language_u8) — Updates console help to match the friendly, plain-language README.md

def show_help():
    print("\n============================================================")
    print("           КАК ПОЛЬЗОВАТЬСЯ ПРОГРАММОЙ — ПРОСТАЯ ПАМЯТКА      ")
    print("============================================================")
    print("\n[2] Открыть каталог в браузере:")
    print("    Здесь живут две вкладки: ваши собранные ветки игр и поиск")
    print("    по большому архиву *.xml.xz с карточками Info и картинками.")
    print("\n[3] Собрать свежие сиды и новинки с форума:")
    print("    Откройте страницу раздела в браузере и нажмите Ctrl+A -> Ctrl+C.")
    print("    Программа сама сохранит её и покажет, какие страницы остались.")
    print("    Для выхода и автосборки базы нажмите ПРОБЕЛ.")
    print("\n[6] Где лежат все базы и файлы?")
    print("    В папке local_data/ — она скрыта от GitHub, ваши данные в безопасности.")
    print("\n[9] Подготовка папки для GitHub:")
    print("    Убирает старые папки и случайные файлы в local_data/private/,")
    print("    оставляя в корне только чистый код и инструкцию README.md.")

if __name__ == '__main__':
    show_help()
    input("\nНажмите Enter, чтобы вернуться в меню...")
