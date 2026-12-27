################################################################################
## Раздел 3: Звук (Audio Settings) — «Сумеречная гортензия»
################################################################################

screen settings_tab_sound():
    timer 0.8 action NullAction() repeat True

    $ is_all_muted = is_all_audio_muted()
    $ mus_vol = int(preferences.volumes["music"] * 100) if config.has_music else 0
    $ sfx_vol = int(preferences.volumes["sfx"] * 100) if config.has_sound else 0
    $ amb_vol = int(preferences.volumes.get("ambient", 0.5) * 100)
    $ voi_vol = int(preferences.volumes["voice"] * 100) if config.has_voice else 0
    $ menu_sfx_vol = int(preferences.volumes.get("menu_sfx", 0.8) * 100)
    $ main_vol = int(preferences.volumes.get("main", 1.0) * 100)

    $ is_mus_muted = bool(_preferences.get_mute("music"))
    $ is_sfx_muted = bool(_preferences.get_mute("sfx"))
    $ is_amb_muted = bool(_preferences.get_mute("ambient"))
    $ is_voi_muted = bool(_preferences.get_mute("voice"))
    $ is_ui_muted = bool(_preferences.get_mute("menu_sfx"))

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
                        text _("Точная настройка 6 каналов, фонового воспроизведения, озвучки и моно-аудио.") style "twilight_card_desc"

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
                                text (_("Мьют") if is_all_muted else "{0}%".format(main_vol)):
                                    font UI_FONT_BOLD
                                    size 22
                                    color (UI_STATUS_DANGER if is_all_muted else UI_ACCENT_ICE)
                                    xalign 1.0
                                    yalign 0.5

                            bar value Preference("main volume") style "twilight_slider_bar" changed ui_sfx_slider_tick

                            hbox:
                                xalign 1.0
                                spacing 10
                                button:
                                    style "twilight_mini_btn"
                                    action Function(reset_single_mixer, "main")
                                    tooltip _("Вернуть общую громкость на 100%")
                                    hbox:
                                        spacing 6
                                        yalign 0.5
                                        add "gui/icons/ic_reset.png" at ui_icon_interactive(16)
                                        text _("100%") style "twilight_mini_btn_text"

                                button:
                                    style "twilight_mini_btn"
                                    selected is_all_muted
                                    action Preference("all mute", "toggle")
                                    tooltip _("Заглушить или включить все звуки")
                                    hbox:
                                        spacing 6
                                        yalign 0.5
                                        add ("gui/icons/ic_mute.png" if is_all_muted else "gui/icons/ic_sound.png") at ui_icon_interactive(16)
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
                                    text (_("Мьют") if is_mus_muted else "{0}%".format(mus_vol)):
                                        font UI_FONT_BOLD
                                        size 22
                                        color (UI_STATUS_DANGER if is_mus_muted else UI_ACCENT_ICE)
                                        xalign 1.0
                                        yalign 0.5

                                bar value Preference("music volume") style "twilight_slider_bar" changed ui_sfx_slider_tick

                                hbox:
                                    xalign 1.0
                                    spacing 10
                                    button:
                                        style "twilight_mini_btn"
                                        selected is_mus_muted
                                        action ToggleMute("music")
                                        tooltip (_("Включить музыку") if is_mus_muted else _("Заглушить музыку"))
                                        add ("gui/icons/ic_mute.png" if is_mus_muted else "gui/icons/ic_sound.png") at ui_icon_tf(17, UI_STATUS_DANGER if is_mus_muted else UI_TEXT_SECONDARY)

                                    button:
                                        style "twilight_mini_btn"
                                        action Function(reset_single_mixer, "music")
                                        tooltip _("Вернуть стандартную громкость музыки (50%)")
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
                                    text (_("Мьют") if is_sfx_muted else "{0}%".format(sfx_vol)):
                                        font UI_FONT_BOLD
                                        size 22
                                        color (UI_STATUS_DANGER if is_sfx_muted else UI_ACCENT_ICE)
                                        xalign 1.0
                                        yalign 0.5

                                bar value Preference("sound volume") style "twilight_slider_bar" changed ui_sfx_slider_tick

                                hbox:
                                    xalign 1.0
                                    spacing 10
                                    button:
                                        style "twilight_mini_btn"
                                        selected is_sfx_muted
                                        action ToggleMute("sfx")
                                        tooltip (_("Включить звуковые эффекты") if is_sfx_muted else _("Заглушить звуковые эффекты"))
                                        add ("gui/icons/ic_mute.png" if is_sfx_muted else "gui/icons/ic_sound.png") at ui_icon_tf(17, UI_STATUS_DANGER if is_sfx_muted else UI_TEXT_SECONDARY)

                                    button:
                                        style "twilight_mini_btn"
                                        action Function(reset_single_mixer, "sfx")
                                        tooltip _("Вернуть стандартную громкость эффектов (50%)")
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
                                text (_("Мьют") if is_ui_muted else "{0}%".format(menu_sfx_vol)):
                                    font UI_FONT_BOLD
                                    size 22
                                    color (UI_STATUS_DANGER if is_ui_muted else UI_ACCENT_ICE)
                                    xalign 1.0
                                    yalign 0.5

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
                                            tooltip (__("Звуковой профиль интерфейса: {0}").format(__(_pack_title)))
                                            text _pack_title style "twilight_mini_btn_text" size 17

                                hbox:
                                    xalign 1.0
                                    spacing 8
                                    button:
                                        style "twilight_mini_btn"
                                        selected is_ui_muted
                                        action ToggleMute("menu_sfx")
                                        tooltip (_("Включить звуки интерфейса") if is_ui_muted else _("Заглушить звуки интерфейса"))
                                        add ("gui/icons/ic_mute.png" if is_ui_muted else "gui/icons/ic_sound.png") at ui_icon_tf(17, UI_STATUS_DANGER if is_ui_muted else UI_TEXT_SECONDARY)

                                    button:
                                        style "twilight_mini_btn"
                                        action Function(reset_single_mixer, "menu_sfx")
                                        tooltip _("Вернуть стандартную громкость интерфейса (80%)")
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
                                text (_("Мьют") if is_amb_muted else "{0}%".format(amb_vol)):
                                    font UI_FONT_BOLD
                                    size 22
                                    color (UI_STATUS_DANGER if is_amb_muted else UI_ACCENT_ICE)
                                    xalign 1.0
                                    yalign 0.5

                            bar value Preference("ambient volume") style "twilight_slider_bar" changed ui_sfx_slider_tick

                            hbox:
                                xalign 1.0
                                spacing 10
                                button:
                                    style "twilight_mini_btn"
                                    selected is_amb_muted
                                    action ToggleMute("ambient")
                                    tooltip (_("Включить эмбиент") if is_amb_muted else _("Заглушить эмбиент"))
                                    add ("gui/icons/ic_mute.png" if is_amb_muted else "gui/icons/ic_sound.png") at ui_icon_tf(17, UI_STATUS_DANGER if is_amb_muted else UI_TEXT_SECONDARY)

                                button:
                                    style "twilight_mini_btn"
                                    action Function(reset_single_mixer, "ambient")
                                    tooltip _("Вернуть стандартную громкость эмбиента (50%)")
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
                                    text (_("Мьют") if is_voi_muted else "{0}%".format(voi_vol)):
                                        font UI_FONT_BOLD
                                        size 22
                                        color (UI_STATUS_DANGER if is_voi_muted else UI_ACCENT_ICE)
                                        xalign 1.0
                                        yalign 0.5

                                bar value Preference("voice volume") style "twilight_slider_bar" changed ui_sfx_slider_tick

                                hbox:
                                    xalign 1.0
                                    spacing 10
                                    button:
                                        style "twilight_mini_btn"
                                        selected is_voi_muted
                                        action ToggleMute("voice")
                                        tooltip (_("Включить озвучку") if is_voi_muted else _("Заглушить озвучку"))
                                        add ("gui/icons/ic_mute.png" if is_voi_muted else "gui/icons/ic_sound.png") at ui_icon_tf(17, UI_STATUS_DANGER if is_voi_muted else UI_TEXT_SECONDARY)

                                    button:
                                        style "twilight_mini_btn"
                                        action Function(reset_single_mixer, "voice")
                                        tooltip _("Вернуть стандартную громкость озвучки (50%)")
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

            # Блок поведения звука и озвучки (2 ровные колонки)
            frame:
                style "twilight_card"
                xfill True
                vbox:
                    spacing 12
                    xfill True

                    hbox:
                        xfill True
                        yalign 0.5
                        text _("Поведение звука и озвучки") style "twilight_section_title"
                        text _("Фон, речь и моно-режим") style "twilight_hint_text" xalign 1.0 yalign 0.5

                    hbox:
                        spacing 18
                        xfill True

                        vbox:
                            xsize 604
                            spacing 10

                            if not renpy.variant("web"):
                                $ is_audio_min = bool(getattr(_preferences, "audio_when_minimized", True))
                                use ui_toggle_row(
                                    _("Звук при сворачивании окна"),
                                    is_audio_min,
                                    Preference("audio when minimized", "toggle"),
                                    desc_text=_("Продолжать воспроизведение звука, когда окно игры свёрнуто."),
                                    active_tone="ice"
                                )

                                $ is_audio_unfoc = bool(getattr(_preferences, "audio_when_unfocused", True))
                                use ui_toggle_row(
                                    _("Звук в неактивном окне"),
                                    is_audio_unfoc,
                                    Preference("audio when unfocused", "toggle"),
                                    desc_text=_("Сохранять звук при переключении фокуса на другое приложение."),
                                    active_tone="ice"
                                )

                            $ is_emph_audio = bool(getattr(_preferences, "emphasize_audio", False))
                            use ui_toggle_row(
                                _("Приглушать музыку во время голоса"),
                                is_emph_audio,
                                Preference("emphasize audio", "toggle"),
                                desc_text=_("Плавно снижать громкость фоновой музыки при звучании реплик озвучки."),
                                active_tone="ice"
                            )

                            $ is_mono_audio = bool(getattr(_preferences, "mono_audio", False))
                            use ui_toggle_row(
                                _("Моно-аудио"),
                                is_mono_audio,
                                Preference("mono audio", "toggle"),
                                desc_text=_("Сводить левый и правый аудиоканалы в один для комфорта при прослушивании в одном наушнике."),
                                active_tone="ice"
                            )

                        vbox:
                            xsize 604
                            spacing 10

                            $ is_voice_sustain = bool(getattr(_preferences, "voice_sustain", False))
                            use ui_toggle_row(
                                _("Доигрывать озвучку при перелистывании"),
                                is_voice_sustain,
                                Preference("voice sustain", "toggle"),
                                desc_text=_("Не прерывать текущую реплику озвучки при переходе к следующей строке."),
                                active_tone="ice"
                            )

                            $ is_wait_voice = bool(getattr(_preferences, "wait_for_voice", True))
                            use ui_toggle_row(
                                _("Ждать окончания озвучки в авточтении"),
                                is_wait_voice,
                                Preference("wait for voice", "toggle"),
                                desc_text=_("Не перелистывать диалог в режиме Авто, пока актёр не договорит фразу."),
                                active_tone="ice"
                            )

                            $ is_voice_menu = bool(getattr(_preferences, "voice_after_game_menu", False))
                            use ui_toggle_row(
                                _("Продолжать озвучку в меню паузы"),
                                is_voice_menu,
                                Preference("voice after game menu", "toggle"),
                                desc_text=_("Не останавливать голосовую дорожку при открытии паузы или настроек."),
                                active_tone="ice"
                            )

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
                        text _("Вернуть все 6 каналов к комфортному балансу (Мастер 100%, UI 80%, остальные 50%) и снять заглушение.") style "twilight_card_desc"

                        button:
                            xfill True
                            ysize 48
                            style "twilight_mini_btn"
                            action Function(reset_audio_mixer_defaults)
                            hbox:
                                align (0.5, 0.5)
                                spacing 10
                                add "gui/icons/ic_reset.png" at ui_icon_interactive(18)
                                text _("Вернуть стандартный баланс") style "twilight_mini_btn_text" size 19
