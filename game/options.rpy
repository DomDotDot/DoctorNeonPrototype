## Данный файл содержит настройки, способные изменить вашу игру.
##
## Строки, начинающиеся  с двух '#' — комментарии, и вы не должны их
## раскомментировать. Строки, начинающиеся с одной '#' — комментированный код,
## который вы можете раскомментировать, если посчитаете это нужным.


## Основное ####################################################################

## Читаемое название игры. Используется при установке стандартного заголовка
## окна, показывается в интерфейсе и отчётах об ошибках.
##
## Символы "_()", окружающие название, отмечают его как пригодное для перевода.

define config.name = _("The Brightest Neon - Semitone Resonance")


## Определяет, показывать ли заголовок, данный выше, на экране главного меню.
## Установите на False, чтобы спрятать заголовок.

define gui.show_name = True


## Версия игры.

define config.version = "0.8.23-stable"

## Текст, помещённый в экран "Об игре". Поместите текст между тройными скобками.
## Для отделения абзацев оставляйте между ними пустую строку.

define gui.about = _p("""

Спасибо за игру в этот прототип. Это моя первая визуальная новелла, и я многому научился в процессе её создания. Я надеюсь, что вам понравится история и персонажи, и я с нетерпением жду возможности поделиться с вами остальной частью истории в будущем.\n

________________________________________\n

Автор и разработчик: Dot\n

________________________________________\n

Роялти-фри Музыка и звуковые эффекты:\n

1. Purge Protocol (by ksho) - https://www.youtube.com/@kshowashere\n

2. И другие источники роялти-фри музыки и звуковых эффектов. Не было времени прописывать все источники. В продолжение игры я постараюсь исправить это.\n



Licensed under Creative Commons: By Attribution 3.0 License http://creativecommons.org/licenses/by/3.0/\n
________________________________________
""")


## Короткое название игры, используемое для исполняемых файлов и директорий при
## постройке дистрибутивов. Оно должно содержать текст формата ASCII и не должно
## содержать пробелы, двоеточия и точки с запятой.

define build.name = "DoctorNeonPrototype"


## Звуки и музыка ##############################################################

## Эти три переменные управляют, среди прочего, тем, какие микшеры показываются
## игроку по умолчанию. Установка одной из них в False скроет соответствующий
## микшер.

define config.has_sound = True
define config.has_music = True
define config.has_voice = True

define config.defer_tl_scripts = True


## Чтобы разрешить игроку тестировать громкость на звуковом или голосовом
## каналах, раскомментируйте строчку и настройте пример звука для прослушивания.

define sample_music = "audio/music/BGM/Commuting.opus"
define config.sample_sound = "audio/sfx/sound_sample.opus"
define config.sample_voice = "audio/voice/voice_sample.ogg"


## Музыка главного меню управляется динамически по уровням в main-menu_custom-new.rpy
define config.main_menu_music = None


## Переходы ####################################################################
##
## Эти переменные задают переходы, используемые в различных событиях. Каждая
## переменная должна задавать переход или None, чтобы указать на то, что переход
## не должен использоваться.

## Вход и выход в игровое меню.

define config.enter_transition = dissolve
define config.exit_transition = dissolve


## Переход между экранами игрового меню.

define config.intra_transition = dissolve


## Переход, используемый после загрузки слота сохранения (из главного меню и паузы).

define config.after_load_transition = diamond_wipe


## Переход при запуске флешбека / воспоминания (Replay) из главного меню.

define config.enter_replay_transition = diamond_wipe


## Используется при входе в главное меню после того, как игра закончится.

define config.end_game_transition = dissolve


## Переменная, устанавливающая переход, когда старт игры не существует. Вместо
## неё используйте функцию with после показа начальной сценки.


## Управление окнами ###########################################################
##
## Эта строка контролирует, когда появляется диалоговое окно. Если "show" — оно
## всегда показано. Если "hide" — оно показывается, только когда представлен
## диалог. Если "auto" — окно скрыто до появления оператора scene и показывается
## при появлении диалога.
##
## После начала игры этот параметр можно изменить с помощью "window show",
## "window hide" и "window auto".

define config.window = "auto"



## Переходы, используемые при показе и скрытии диалогового окна

define config.window_show_transition = Dissolve(.2)
define config.window_hide_transition = Dissolve(.2)


## Стандартные настройки #######################################################

## Контролирует стандартную скорость текста. По умолчанию, это 0 — мгновенно,
## в то время как любая другая цифра — это количество символов, печатаемых в
## секунду.

default preferences.text_cps = 25
default preferences.volume.main = 1
default preferences.volume.music = 0.5
default preferences.volume.sfx = 0.5
default preferences.volume.voice = 0.5
default preferences.volume.ambient = 0.5

## Стандартная задержка авточтения. Большие значения означают долгие ожидания, а
## от 0 до 30 — вполне допустимый диапазон.

default preferences.afm_time = 15


## Директория сохранений #######################################################
##
## Контролирует зависимое от платформы место, куда Ren'Py будет складывать файлы
## сохранения этой игры. Файлы сохранений будут храниться в:
##
## Windows: %APPDATA\RenPy\<config.save_directory>
##
## Macintosh: $HOME/Library/RenPy/<config.save_directory>
##
## Linux: $HOME/.renpy/<config.save_directory>.
##
## Этот параметр обычно не должен изменяться, а если и изменился, должен быть
## текстовой строчкой, а не выражением.

define config.save_directory = "DoctorNeonPrototype-1744495698"


## Иконка ######################################################################
##
## Иконка, показываемая на панели задач или на dock.

default persistent.game_finished = False

init -1 python:
    def is_game_finished():
        return bool(getattr(persistent, "game_finished", False) or getattr(persistent, "end_unlocked", False))

    def update_window_icon():
        if is_game_finished():
            config.window_icon = "gui/window_icon-finished.png"
        else:
            config.window_icon = "gui/window_icon.png"

        interface = getattr(renpy.display, "interface", None) or getattr(renpy.game, "interface", None)
        if interface is not None:
            try:
                interface.set_icon()
            except Exception:
                pass

    def mark_game_as_finished():
        persistent.game_finished = True
        persistent.end_unlocked = True
        renpy.save_persistent()
        update_window_icon()

define config.window_icon = "gui/window_icon-finished.png" if (getattr(persistent, "game_finished", False) or getattr(persistent, "end_unlocked", False)) else "gui/window_icon.png"


## Настройка Дистрибутива ######################################################
##
## Эта секция контролирует, как Ren'Py строит дистрибутивные файлы из вашего
## проекта.

init python:

    ## Следующие функции берут образцы файлов. Образцы файлов не учитывают
    ## регистр и соответствующе зависят от директории проекта (base), с или без
    ## учёта /, задающей директорию. Если обнаруживается множество одноимённых
    ## файлов, то используется только первый.
    ##
    ## Инструкция:
    ##
    ## / — разделитель директорий.
    ##
    ## * включает в себя все символы, исключая разделитель директорий.
    ##
    ## ** включает в себя все символы, включая разделитель директорий.
    ##
    ## Например, "*.txt" берёт все файлы формата txt из директории base, "game/
    ## **.ogg" берёт все файлы ogg из директории game и всех поддиректорий, а
    ## "**.psd" берёт все файлы psd из любого места проекта.

    ## Классифицируйте файлы как None, чтобы исключить их из дистрибутивов.

    build.classify('**~', None)
    build.classify('**.bak', None)
    build.classify('**/.**', None)
    build.classify('**/#**', None)
    build.classify('**/thumbs.db', None)
    
    build.classify('game/disabled/**', 'dev')
    build.classify('**/*.disabled', 'dev')

    build.classify('game/devtools/**', 'dev')
    build.classify('installer/**', None)
    build.classify('**/renpy_warp_*.rpe*', None)
    build.classify('**/*.rpe.py', None)
    build.classify('game/cache/**', None)

    build.classify('**.7z', None)
    build.classify('**.zip', None)

    build.classify('README.md', None)
    build.classify('README.ru.md', None)
    build.classify('LICENSE', None)
    build.classify('*.md', None)
    build.classify('errors.txt', None)
    build.classify('traceback.txt', None)
    build.classify('log.txt', None)
    build.classify('*.txt', None)
    build.classify('audio_errors.txt', None)
    build.classify('image_errors.txt', None)
    build.classify('project.json', None)
    build.classify('progressive_download.txt', None)
    build.classify('game/modules/characters/characters-old.txt', None)

    # Изображения и исходники
    build.classify('game/dev-images/**', 'dev') # Backup rule if move failed
    build.classify('source_assets/**', None)
    build.classify('**.pdn', None)
    build.classify('**.psd', None)
    build.classify('tools/**', None)
    build.classify('unused/**', None)

    # 1. Музыка
    build.classify('game/audio/music/**', None)
    
    # 2. SFX и Эмбиент
    build.classify('game/audio/sfx/**', None)
    build.classify('game/audio/ambient/**', None)
    
    # 3. Русская озвучка (основная папка)
    build.classify('game/audio/voice/**', None)
    
    # 4. Английская озвучка (в папке перевода)
    build.classify('game/tl/english_us/audio/voice/**', None)

    # 5. Сгенерированный манифест DLC (поставляется внутри assets.zip, не в основном билде)
    build.classify('game/dlc_manifest.json', None)

    ## Чтобы архивировать файлы, классифицируйте их, например, как 'archive'.

    # build.classify('game/**.png', 'archive')
    # build.classify('game/**.jpg', 'archive')

    ## Файлы, соответствующие образцам документации, дублируются в приложениях
    ## Mac, чтобы они появлялись и в приложении, и в zip архиве.

    build.documentation('*.html')
    build.documentation('*.txt')



## Для совершения покупок в приложении требуется лицензионный ключ Google Play.
## Его можно найти в консоли разработчика Google Play в разделе "Монетизация" >
## "Настройка монетизации" > "Лицензирование".

# define build.google_play_key = "..."


## Имя пользователя и название проекта, ассоциированные с проектом на itch.io,
## разделённые дробью.

define build.itch_project = "dotprod/bright-neon-semitone-resonance"