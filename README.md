# KotMir Checker

Десктопный чекер ПК игрока Minecraft (PySide6) в лаймовой теме, RU / EN без перезапуска.
Разработал **kotmir** — https://kotmir.tech/

Только чтение: ничего не удаляет, не обходит UAC/антивирус, не читает токены/пароли/cookies, не отправляет данные в сеть.

## Запуск
```
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python main.py
```
Нужен Python 3.10+. `psutil`, `yara-python`, `rarfile`, `py7zr` — необязательны; без них приложение работает (JSON-правила, ZIP/JAR).
Часть источников (Prefetch, USBSTOR) на Windows нужны права администратора — без них они помечаются как недоступные в «Утилиты → журнал ошибок».

## Структура
- `core/` — настройки, модели, i18n, движок правил, движок сканирования, отчёты, история
- `scanners/` — minecraft, archives, browsers, processes (+системные проверки), events (таймлайн), accounts
- `ui/` — тема, виджеты, главное окно, вкладки
- `locales/ru.json`, `locales/en.json` — все тексты интерфейса и отчётов
- `rules/default_rules.json`, `rules/yara/*.yar` — встроенные правила

## Профили проверки
Быстрая (mods, Downloads, браузеры, процессы, события) · Полная (+versions, Desktop/Documents, глубокий разбор JAR) · Выбранная папка.

## Как добавить свои правила
Положите `*.json` в папку правил пользователя (кнопка «Папка правил» на вкладке YARA) или в `rules/`. Пример: `examples/user_rules.example.json`.
Поля: `id`, `name`, `risk` (INFO/LOW/MEDIUM/HIGH), `targets` (filename, path, entry, text, cmdline, process, url, name, sha256), `mode` (substr/regex/endswith/sha256), `patterns`, `desc` {ru,en}.
Хеши известных читов: правило `known-hashes` (mode `sha256`) — добавьте SHA-256 в `patterns`.
`.yar/.yara` — положите туда же (нужен `yara-python`); в `meta` можно задать `risk`, `description_ru`, `description_en`.
Кнопка «Перезагрузить» применяет изменения; вкл/выкл правил — чекбокс слева.

## Как добавить перевод
Скопируйте `locales/en.json` в `locales/<код>.json`, переведите значения, добавьте код в `SUPPORTED` (`core/i18n.py`) и кнопку языка в `ui/main_window.py`. Ключи должны совпадать во всех файлах.

## Белый список
Имена сравниваются по границам слова. Совпадение HIGH по имени из белого списка лишь понижается до MEDIUM (читы часто переименовывают в «sodium.jar»); полностью подавляет только точный SHA-256 файла.

## Ограничения
Результат — подсказка для ручной проверки, а не доказательство. «Moved File» определяется эвристически (Windows), RAR/7z читаются только при установленных библиотеках.

## Сборка exe (Windows)
Локально: `build.bat` → `dist\KotMirChecker.exe` (`build.bat admin` → `KotMirChecker-admin.exe`, запрашивает права администратора через обычный UAC-запрос — нужно для Prefetch и истории USB).
Без своего ПК: залейте проект в GitHub → Actions → «Build Windows exe» → Run workflow → скачайте артефакт `KotMirChecker`.
Версии `rarfile` требуют установленного `unrar`; `yara-python` и `py7zr` попадают в exe автоматически, если установлены при сборке.
