label splashscreen:
    # Обновление иконки окна при запуске (если игра уже пройдена)
    $ update_window_icon()

    # Восстановление режима «Без рамок» и выбранного размера окна
    if hasattr(store, "apply_saved_display_mode"):
        $ apply_saved_display_mode()

    # Принудительная смена языка по команде из лаунчера
    python:
        import os
        launcher_lang = os.environ.get('RENPY_LANGUAGE')
        if launcher_lang:
            target_lang = None if launcher_lang in ("Originallium", "None") else launcher_lang
            if _preferences.language != target_lang:
                renpy.change_language(target_lang)
    # Автоподгрузка при перезапуске после скачивания файлов DLC
    if getattr(persistent, "dlc_reload_save", None):
        $ save_name = persistent.dlc_reload_save
        $ persistent.dlc_reload_save = None
        $ renpy.load(save_name)

    # -----------------------------------------------------------
    # 0. ПЕРВЫЙ ЗАПУСК: КИНЕМАТОГРАФИЧНЫЙ ПРОЛОГ
    # -----------------------------------------------------------
    if not getattr(persistent, "prologue_completed", False):
        $ persistent.prologue_first_run = True
        $ _prologue_was_skipped = False
        $ suppress_overlay = False
        $ quick_menu = True
        $ _game_menu_screen = "pause_menu"
        $ _history = True
        call krypton_firstmeet_flashback from _call_krypton_firstmeet_flashback_prologue
        
        # Фиксация параметров после завершения пролога
        $ persistent.prologue_first_run = False
        $ persistent.seen_splash = True
        $ persistent.firstlaunch = False
        $ persistent.last_run_version = config.version
        return

    $ persistent.prologue_first_run = False

    # -----------------------------------------------------------
    # 1. ТЕХНИЧЕСКИЕ ПРОВЕРКИ (На черном фоне)
    # -----------------------------------------------------------
    scene black
    
    # Определяем, запущена ли игра через лаунчер
    python:
        import os
        launched_from_launcher = os.environ.get('BN_LAUNCHER') == '1'

    # Сначала проверяем обновления (если включено в настройках и игра запущена без лаунчера)
    if not launched_from_launcher and getattr(persistent, "auto_check_updates", True):
        if hasattr(store, 'check_for_updates'):
            $ check_for_updates()

    $ renpy.pause(0.5, hard=True)

    # -----------------------------------------------------------
    # 2. ПОКАЗ ЛОГОТИПОВ (ЕДИНАЯ ЗАСТАВКА)
    # -----------------------------------------------------------
    call _intro_splash_sequence from _call__intro_splash_sequence


    # -----------------------------------------------------------
    # 3. НАСТРОЙКИ ПРИ ПЕРВОМ ЗАПУСКЕ (ИЛИ ОБНОВЛЕНИИ)
    # -----------------------------------------------------------
    
    # Если версия изменилась или это первый запуск
    if persistent.last_run_version != config.version:
        
        # Сброс флага "видел сплэш", чтобы игрок увидел новые дисклеймеры/логотипы
        $ persistent.seen_splash = False
        
        # Сбрасываем проверку DLC, чтобы модули заново инициализировались если надо
        $ persistent.dlc_setup_completed = None
        
        # Обновляем записанную версию
        $ persistent.last_run_version = config.version
        
        if not launched_from_launcher:
            # Если это совсем первый запуск (или переход со старой версии без этого флага)
            if persistent.firstlaunch:
                # Выбор языка (если есть такой экран)
                if renpy.has_screen("language_selection_screen"):
                    call screen language_selection_screen
                $ persistent.firstlaunch = False

            # Предупреждения о контенте и ИИ перенесены на первое нажатие "Новая игра"
            # TODO: Настройки доступности (размер текста и т.д)
            # call screen accessibility_settings 
        else:
            # Если запущено из лаунчера, пропускаем экраны, но сбрасываем флаг,
            # чтобы при случайном запуске без лаунчера они не появлялись внезапно
            $ persistent.firstlaunch = False

    # -----------------------------------------------------------
    # 4. ПРОВЕРКИ DLC И ОБНОВЛЕНИЙ
    # -----------------------------------------------------------
    
    if not launched_from_launcher:
        if renpy.has_label("dlc_check_sequence"):
            call dlc_check_sequence from _call_dlc_check_sequence

    if hasattr(store, 'updater_state'):
        $ wait_time = 0.0
        while updater_state["status"] == "checking" and wait_time < 3.0:
            $ renpy.pause(0.1, hard=True)
            $ wait_time += 0.1
            
        if updater_state["status"] == "update_available":
            call show_updater_prompt from _call_show_updater_prompt

    return