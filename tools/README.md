# DoctorNeonPrototype — Справочник инструментов разработки (`tools/`)

В данном каталоге собраны вспомогательные утилиты, скрипты автоматизации и линтеры для проекта **The Brightest Neon: Semitone Resonance**.

---

## 📋 Оглавление

1. [Скрипт статистики и линтер сценария (`script_stats_linter.py`)](#1-script_stats_linterpy)
2. [Конвертер диалогов в текстовый формат (`rpy-to-text-converter.py`)](#2-rpy-to-text-converterpy)
3. [Установка Git Pre-commit хука (`install_git_hook.py`)](#3-install_git_hookpy)
4. [Быстрые скрипты обновления (`update_stats.bat` / `update_stats.ps1`)](#4-быстрые-скрипты-обновления)
5. [Публикатор релизов на GitHub (`release_publisher.py` / `.bat`)](#5-публикатор-релизов-на-github-release_publisherpy--bat)
6. [Генераторы графических и звуковых ассетов (`build_*.py`, `generate_textbox.py`)](#6-генераторы-графических-и-звуковых-ассетов)
7. [Архив одноразовых скриптов (`legacy/`)](#7-архив-одноразовых-скриптов-legacy)
8. [CI/CD автоматизация (GitHub Actions)](#8-cicd-автоматизация)

---

## 1. `script_stats_linter.py`

Основной инструмент аудита сценария новеллы. Сканирует все файлы глав в `game/game-scripts/`, вычисляет точный объём текста (диалоги, нарратив, статистика по персонажам) и синхронизирует бейджи и таблицы в `README.md` и `README.ru.md`.

### Основные команды:

```bash
# Вывести подробную статистику в консоль и обновить README файлы:
python tools/script_stats_linter.py

# Только проверка (режим CI, возвращает код 0 если README актуален, 1 если устарел):
python tools/script_stats_linter.py --check

# Тихий режим (для запуска внутри git pre-commit хука):
python tools/script_stats_linter.py --silent

# Генерация отчета в JSON:
python tools/script_stats_linter.py --json stats.json
```

---

## 2. `rpy-to-text-converter.py`

Конвертирует Ren'Py сценарии (`.rpy`) в чистый человекочитаемый текст без управляющих тегов, меток и программного кода. Незаменим для редакторов, корректоров и переводчиков.

### Основные команды:

```bash
# Конвертировать все главы (по умолчанию сохраняет в Downloads):
python tools/rpy-to-text-converter.py

# Конвертировать конкретную главу:
python tools/rpy-to-text-converter.py --chapter chapter1

# Сохранить результат в кастомную папку:
python tools/rpy-to-text-converter.py --chapter chapter5 --output ./exports/chapter5.txt

# Собрать все главы в единый файл Full_all.txt:
python tools/rpy-to-text-converter.py --combine
```

---

## 3. `install_git_hook.py`

Скрипт однократной настройки локального окружения разработчика. Создает `.git/hooks/pre-commit`, который при каждом коммите автоматически пересчитывает статистику слов и добавляет обновленные `README.md` и `README.ru.md` в коммит.

### Установка:

```bash
python tools/install_git_hook.py
```

---

## 4. Быстрые скрипты обновления

Для запуска в один клик без терминала:
- **`update_stats.bat`** — запускает линтер и выводит статистику через стандартный Windows `cmd`.
- **`update_stats.ps1`** — аналогичный запуск для пользователей PowerShell.

---

## 5. Публикатор релизов на GitHub (`release_publisher.py` / `.bat`)

Графическая утилита для быстрой выгрузки собранных Ren'Py пакетов (`*-dists`) в GitHub Releases без входа в браузер и без ограничения скорости веб-загрузки (~1 МБ/с).

### Возможности:
- Автоматически переносит свежие папки `DoctorNeonPrototype-*-dists` из родительского каталога в `../DrNeonVersions/` и сортирует версии от новых к старым.
- Парсит версию, канал (`early` / `stable` / `bt`), тег (`vX.Y.Z`), заголовок, флаг `Pre-release` и генерирует `Full Changelog`.
- Создаёт/пушит Git-тег на текущий `HEAD` при необходимости (не трогая коммиты).
- Определяет уже существующий релиз на GitHub (включая черновики), помечает загруженные файлы и позволяет дозагрузить недостающие (или перезаписать выбранные), а также опционально прикрепить `assets.zip` (DLC).
- Выгружает файлы параллельно в несколько потоков (с увеличенным TCP-буфером, чанками по 1 МБ и авто-повтором) и сначала создаёт `Draft`, публикуя релиз только после 100% загрузки всех архивов — чтобы корректно сработал `update_cdn_hash.yml`.

### Запуск:
```bash
# Двойной клик по tools/release_publisher.bat или из терминала:
python tools/release_publisher.py

# Неинтерактивная проверка окружения и связи с GitHub API:
python tools/release_publisher.py --self-test
```

---

## 6. Генераторы графических и звуковых ассетов

Автономные скрипты генерации ассетов и SFX (не используются рантаймом игры, но создают или пересобирают ресурсы проекта):

- **`build_ui_sfx.py`** — пайплайн сборки банка UI SFX в `game/gui/sfx/` из `source_assets/audio/ui_sfx/manifest.json` (`--audition`, `--apply-selection`, `--check`).
- **`build_minigame_sfx.py`** — процедурный генератор 48 kHz stereo `.opus` звуков для мини-игр и кодовых панелей в `game/gui/minigames/sfx/` (поддерживает `--prefix` для выборочной пересборки).
- **`build_keypad_assets.py`** — обработчик текстур физических 3×4 кодовых панелей из `source_assets/images/minigames/keypad/` в прозрачные RGBA-ассеты `game/gui/minigames/keypad/` (корпуса, 3D-кейкапы `idle`/`hover`/`pressed`, «детективные» потёртые цифры `worn_digit_0..9.png` и светодиоды).
- **`build_minigame_hydraulic_assets.py`** — генератор RGBA-спрайтов (4x суперсэмплинг) для мини-игры калибровки гидравлики в `game/gui/minigames/hydraulic/`.
- **`build_minigame_logic_assets.py`** — генератор векторных PNG-глифов логических вентилей и иконок для модуля логики в `game/gui/minigames/logic/`.
- **`generate_textbox.py`** — процедурный генератор текстуры диалогового окна (`textbox.png`) и превью (`preview_1920x1080.png`) с гортензией.
- **`build_itch_page_assets.py`** — генератор графики страницы itch.io в стиле «Сумеречная гортензия» (шапка `1236×420`, бесшовный фон `512×512`, CTA-кнопка `Download`, разделитель с гортензией, 5 баннеров разделов и актуальная дорожная карта `roadmap_twilight.png` с 2× суперсэмплингом; `--sync-promo` копирует результат в `source_assets/promo/itch_twilight/`).

### Запуск:
```bash
# Проверка/сборка UI SFX:
python tools/build_ui_sfx.py --check
python tools/build_ui_sfx.py

# Пересборка звуков и ассетов мини-игр:
python tools/build_minigame_sfx.py
python tools/build_minigame_hydraulic_assets.py
python tools/build_minigame_logic_assets.py

# Генерация диалогового окна (сохраняет в tools/output/ или в путь из --output-dir):
python tools/generate_textbox.py
python tools/generate_textbox.py --output-dir ./tools/output

# Генерация комплекта баннеров и темы itch.io (с копированием в source_assets/promo/itch_twilight/):
python tools/build_itch_page_assets.py
python tools/build_itch_page_assets.py --sync-promo
```

---

## 7. Архив одноразовых скриптов (`legacy/`)

В `tools/legacy/` хранятся исторические одноразовые скрипты и рабочие дампы, ранее лежавшие внутри `game/`:
- **`legacy/chapter1_tl/`** — скрипты выгрузки/патча перевода главы 1 (`extract.py`, `translate_1.py`–`translate_3.py`, `untranslated.json`).
- **`legacy/chapter5_tl/`** — рабочий черновик шаблона перевода главы 5 (`en-tl.txt`).
- **`legacy/chapters_script.txt`** — старый текстовый дамп ранних глав сценария.

Также в корне каталога лежит памятка предрелизных команд консоли Ren'Py — **`version-pre-release.md`**.

---

## 8. CI/CD автоматизация

Проект настроен на непрерывную интеграцию через GitHub Actions:
- **`.github/workflows/stats_lint.yml`**: При каждом пуше или PR проверяет соответствие статистики в README реальному тексту игры. Для экономии квоты GitHub LFS в шаге `actions/checkout` явно задан флаг `lfs: false`.
- **`.github/workflows/update_cdn_hash.yml`**: При выпуске релиза вычисляет контрольные суммы SHA-256 и обновляет манифест CDN-лаунчера.
