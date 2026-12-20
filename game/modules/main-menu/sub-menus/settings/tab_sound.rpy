################################################################################
## Раздел 2: Звук (Audio Settings) — «Сумеречная гортензия»
################################################################################

screen settings_tab_sound():
    timer 0.8 action NullAction() repeat True

    $ is_all_muted = bool(_preferences.get_mute("music") and _preferences.get_mute("sfx"))
    $ mus_vol = int(preferences.volumes["music"] * 100) if config.has_music else 0
    $ sfx_vol = int(preferences.volumes["sfx"] * 100) if config.has_sound else 0
    $ amb_vol = int(preferences.volumes.get("ambient", 1.0) * 100)
    $ voi_vol = int(preferences.volumes["voice"] * 100) if config.has_voice else 0
    $ menu_sfx_vol = int(preferences.volumes.get("menu_sfx", 0.8) * 100)
    $ main_vol = int(preferences.volumes.get("main", 1.0) * 100)
    $ menu_music_on = getattr(persistent, "main_menu_music_enabled", True)
    $ cur_track_filename, cur_track_path = get_playing_track_info()

    viewport:
        mousewheel True
        draggable True
        scrollbars "vertical"
        xfill True
        yfill True
        side_spacing 14

        vbox:
            spacing 16
            xfill True

            # Верхняя информационная плашка
            frame:
                style "twilight_card"
                padding (22, 14)

                hbox:
                    spacing 16
                    yalign 0.5
                    xfill True

                    add "gui/icons/ic_sound.png" at ui_icon_tf(28, UI_ACCENT_ICE)
                    vbox:
                        yalign 0.5
                        spacing 2
                        text _("Аудиосистема и баланс громкости") style "twilight_card_title" size 22
                        text _("Точная настройка музыки, эффектов, интерфейса, окружения и озвучки.") style "twilight_card_desc"

                    frame:
                        xalign 1.0
                        yalign 0.5
                        background (Solid(UI_STATUS_DANGER_BG) if is_all_muted else Solid(UI_STATUS_OK_BG))
                        padding (14, 6)
                        text (_("Звук отключён") if is_all_muted else _("Аудио активно")):
                            font UI_FONT_BOLD
                            size 17
                            color (UI_STATUS_DANGER if is_all_muted else UI_STATUS_OK)

            # Микшер: 2 ровные колонки
            hbox:
                spacing 20
                xfill True

                # --------------------------------------------------------------
                # ЛЕВАЯ КОЛОНКА: Мастер, Музыка, SFX
                # --------------------------------------------------------------
                vbox:
                    xsize 636
                    spacing 14

                    # Мастер-громкость
                    frame:
                        style "twilight_card"
                        vbox:
                            spacing 10
                            xfill True

                            hbox:
                                xfill True
                                yalign 0.5
                                vbox:
                                    text _("Общая громкость") style "twilight_card_title"
                                    text _("Основной уровень всех каналов") style "twilight_hint_text"
                                text f"{main_vol}%" font UI_FONT_BOLD size 22 color UI_ACCENT_ICE xalign 1.0 yalign 0.5

                            bar value Preference("main volume") style "twilight_slider_bar" changed ui_sfx_slider_tick

                            hbox:
                                xalign 1.0
                                spacing 10
                                button:
                                    style "twilight_mini_btn"
                                    action Preference("main volume", 1.0)
                                    tooltip _("Вернуть общую громкость на 100%")
                                    hbox:
                                        spacing 6
                                        yalign 0.5
                                        add "gui/icons/ic_reset.png" at ui_icon_interactive(16)
                                        text _("100%") style "twilight_mini_btn_text"

                                button:
                                    style "twilight_mini_btn"
                                    action Preference("all mute", "toggle")
                                    tooltip _("Заглушить или включить все звуки")
                                    text (_("Включить звук") if is_all_muted else _("Заглушить всё")) style "twilight_mini_btn_text"

                    # Музыка
                    if config.has_music:
                        frame:
                            style "twilight_card"
                            vbox:
                                spacing 10
                                xfill True

                                hbox:
                                    xfill True
                                    yalign 0.5
                                    vbox:
                                        text _("Музыка") style "twilight_card_title"
                                        text _("Саундтрек и фоновые композиции") style "twilight_hint_text"
                                    text f"{mus_vol}%" font UI_FONT_BOLD size 22 color UI_ACCENT_ICE xalign 1.0 yalign 0.5

                                bar value Preference("music volume") style "twilight_slider_bar" changed ui_sfx_slider_tick

                                hbox:
                                    xalign 1.0
                                    spacing 10
                                    button:
                                        style "twilight_mini_btn"
                                        action Preference("music volume", 1.0)
                                        hbox:
                                            spacing 6
                                            yalign 0.5
                                            add "gui/icons/ic_reset.png" at ui_icon_interactive(16)
                                            text _("Сброс") style "twilight_mini_btn_text"

                                    $ cur_sample_music = get_music_sample()
                                    button:
                                        style "twilight_mini_btn"
                                        action Play("music", cur_sample_music)
                                        hbox:
                                            spacing 6
                                            yalign 0.5
                                            add "gui/icons/ic_play.png" at ui_icon_interactive(15)
                                            text _("Тест") style "twilight_mini_btn_text"

                                    if cur_track_filename:
                                        button:
                                            style "twilight_mini_btn"
                                            action Stop("music", fadeout=0.5)
                                            hbox:
                                                spacing 6
                                                yalign 0.5
                                                add "gui/icons/ic_stop.png" at ui_icon_interactive(15)
                                                text _("Стоп") style "twilight_mini_btn_text"

                    # Звуковые эффекты (SFX)
                    if config.has_sound:
                        frame:
                            style "twilight_card"
                            vbox:
                                spacing 10
                                xfill True

                                hbox:
                                    xfill True
                                    yalign 0.5
                                    vbox:
                                        text _("Звуковые эффекты (SFX)") style "twilight_card_title"
                                        text _("Шаги, взаимодействия и эффекты сцен") style "twilight_hint_text"
                                    text f"{sfx_vol}%" font UI_FONT_BOLD size 22 color UI_ACCENT_ICE xalign 1.0 yalign 0.5

                                bar value Preference("sound volume") style "twilight_slider_bar" changed ui_sfx_slider_tick

                                hbox:
                                    xalign 1.0
                                    spacing 10
                                    button:
                                        style "twilight_mini_btn"
                                        action Preference("sound volume", 1.0)
                                        hbox:
                                            spacing 6
                                            yalign 0.5
                                            add "gui/icons/ic_reset.png" at ui_icon_interactive(16)
                                            text _("Сброс") style "twilight_mini_btn_text"

                                    $ sfx_sample = get_sound_sample()
                                    button:
                                        style "twilight_mini_btn"
                                        action Play("sound", sfx_sample)
                                        hbox:
                                            spacing 6
                                            yalign 0.5
                                            add "gui/icons/ic_play.png" at ui_icon_interactive(15)
                                            text _("Тест") style "twilight_mini_btn_text"

                # --------------------------------------------------------------
                # ПРАВАЯ КОЛОНКА: Интерфейс, Эмбиент, Голос
                # --------------------------------------------------------------
                vbox:
                    xsize 636
                    spacing 14

                    # Звуки интерфейса
                    frame:
                        style "twilight_card"
                        vbox:
                            spacing 10
                            xfill True

                            hbox:
                                xfill True
                                yalign 0.5
                                vbox:
                                    text _("Звуки интерфейса (UI)") style "twilight_card_title"
                                    text _("Наведение, клики и переходы меню") style "twilight_hint_text"
                                text f"{menu_sfx_vol}%" font UI_FONT_BOLD size 22 color UI_ACCENT_ICE xalign 1.0 yalign 0.5

                            bar value Preference("menu_sfx volume") style "twilight_slider_bar" changed ui_sfx_slider_tick

                            hbox:
                                xfill True
                                yalign 0.5
                                spacing 8

                                $ _cur_sfx_theme = get_ui_sfx_theme()
                                hbox:
                                    spacing 6
                                    yalign 0.5
                                    for _pack_id, _pack_title in get_available_ui_sfx_packs():
                                        button:
                                            style "twilight_mini_btn"
                                            selected (_cur_sfx_theme == _pack_id)
                                            activate_sound None
                                            action Function(set_ui_sfx_theme, _pack_id)
                                            tooltip (_("Звуковой профиль интерфейса: {0}").format(_pack_title))
                                            text _pack_title style "twilight_mini_btn_text" size 17

                                hbox:
                                    xalign 1.0
                                    spacing 8
                                    button:
                                        style "twilight_mini_btn"
                                        action Preference("menu_sfx volume", 1.0)
                                        hbox:
                                            spacing 6
                                            yalign 0.5
                                            add "gui/icons/ic_reset.png" at ui_icon_interactive(16)
                                            text _("Сброс") style "twilight_mini_btn_text"

                                    button:
                                        style "twilight_mini_btn"
                                        activate_sound None
                                        action Function(ui_sfx_play_test_cycle)
                                        tooltip _("Прослушать примеры звуков активной темы интерфейса")
                                        hbox:
                                            spacing 6
                                            yalign 0.5
                                            add "gui/icons/ic_play.png" at ui_icon_interactive(15)
                                            text _("Тест") style "twilight_mini_btn_text"

                                    if config.developer and renpy.has_screen("ui_sfx_audition_dev"):
                                        button:
                                            style "twilight_mini_btn"
                                            action Show("ui_sfx_audition_dev")
                                            tooltip _("DEV: Открыть панель прослушки всех UI-звуков")
                                            text "DEV" style "twilight_mini_btn_text" size 16

                    # Фоновый эмбиент
                    frame:
                        style "twilight_card"
                        vbox:
                            spacing 10
                            xfill True

                            hbox:
                                xfill True
                                yalign 0.5
                                vbox:
                                    text _("Фоновый эмбиент") style "twilight_card_title"
                                    text _("Дождь, ветер, шум города и атмосфера") style "twilight_hint_text"
                                text f"{amb_vol}%" font UI_FONT_BOLD size 22 color UI_ACCENT_ICE xalign 1.0 yalign 0.5

                            bar value Preference("ambient volume") style "twilight_slider_bar" changed ui_sfx_slider_tick

                            hbox:
                                xalign 1.0
                                spacing 10
                                button:
                                    style "twilight_mini_btn"
                                    action Preference("ambient volume", 1.0)
                                    hbox:
                                        spacing 6
                                        yalign 0.5
                                        add "gui/icons/ic_reset.png" at ui_icon_interactive(16)
                                        text _("Сброс") style "twilight_mini_btn_text"

                    # Голос и озвучка
                    if config.has_voice:
                        frame:
                            style "twilight_card"
                            vbox:
                                spacing 10
                                xfill True

                                hbox:
                                    xfill True
                                    yalign 0.5
                                    vbox:
                                        text _("Голос и озвучка") style "twilight_card_title"
                                        text _("Реплики персонажей") style "twilight_hint_text"
                                    text f"{voi_vol}%" font UI_FONT_BOLD size 22 color UI_ACCENT_ICE xalign 1.0 yalign 0.5

                                bar value Preference("voice volume") style "twilight_slider_bar" changed ui_sfx_slider_tick

                                hbox:
                                    xalign 1.0
                                    spacing 10
                                    button:
                                        style "twilight_mini_btn"
                                        action Preference("voice volume", 1.0)
                                        hbox:
                                            spacing 6
                                            yalign 0.5
                                            add "gui/icons/ic_reset.png" at ui_icon_interactive(16)
                                            text _("Сброс") style "twilight_mini_btn_text"

                                    $ cur_voice_sample = get_voice_sample()
                                    if cur_voice_sample:
                                        button:
                                            style "twilight_mini_btn"
                                            action Play("voice", cur_voice_sample)
                                            hbox:
                                                spacing 6
                                                yalign 0.5
                                                add "gui/icons/ic_play.png" at ui_icon_interactive(15)
                                                text _("Тест") style "twilight_mini_btn_text"

            # Нижний ряд: Музыка главного меню + Общий сброс
            hbox:
                spacing 20
                xfill True

                frame:
                    style "twilight_card"
                    xsize 636
                    vbox:
                        spacing 12
                        xfill True

                        text _("Музыка главного меню") style "twilight_section_title"

                        use ui_toggle_row(
                            _("Воспроизводить тему меню"),
                            menu_music_on,
                            Function(toggle_main_menu_music),
                            tooltip_text=_("Включает или отключает музыку на экранах главного меню.")
                        )

                        frame:
                            style "twilight_inset_frame"
                            xfill True
                            vbox:
                                spacing 4
                                text _("Сейчас играет:") font UI_FONT_MEDIUM size 17 color UI_TEXT_MUTED
                                if cur_track_filename:
                                    text cur_track_filename font UI_FONT_SEMIBOLD size 19 color UI_ACCENT_ICE
                                else:
                                    text _("Фоновая музыка не воспроизводится") font UI_FONT_BODY size 18 color UI_TEXT_MUTED

                frame:
                    style "twilight_card"
                    xsize 636
                    vbox:
                        spacing 14
                        xfill True

                        text _("Сброс микшера") style "twilight_section_title"
                        text _("Вернуть все 6 каналов (Мастер, Музыка, SFX, UI, Эмбиент, Голос) к 100%.") style "twilight_card_desc"

                        button:
                            xfill True
                            ysize 48
                            style "twilight_mini_btn"
                            action [
                                Preference("main volume", 1.0),
                                Preference("music volume", 1.0),
                                Preference("sound volume", 1.0),
                                Preference("ambient volume", 1.0),
                                Preference("voice volume", 1.0),
                                Preference("menu_sfx volume", 1.0)
                            ]
                            hbox:
                                align (0.5, 0.5)
                                spacing 10
                                add "gui/icons/ic_reset.png" at ui_icon_interactive(18)
                                text _("Сбросить все каналы на 100%") style "twilight_mini_btn_text" size 19
