################################################################################
## Универсальный модуль экрана Game Over для мини-игр (задел под общий модуль)
## Semitone Resonance — Модальное окно критической неудачи с откатом к попытке
################################################################################

style minigame_go_retry_btn is button:
    background Solid("#224878f5")
    hover_background Solid("#3066a8ff")
    padding (28, 13)
    xminimum 270
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_CLICK

style minigame_go_retry_btn_text is button_text:
    font UI_FONT_BOLD
    size 18
    color "#d8f0ff"
    hover_color "#ffffff"
    align (0.5, 0.5)

style minigame_go_sec_btn is button:
    background Solid("#16233cee")
    hover_background Solid("#243960ff")
    padding (22, 13)
    xminimum 200
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_CLICK

style minigame_go_sec_btn_text is button_text:
    font UI_FONT_SEMIBOLD
    size 16
    color NEXUS_TEXT_SECONDARY
    hover_color "#ffffff"
    align (0.5, 0.5)

style minigame_go_danger_btn is button:
    background Solid("#3b161cf0")
    hover_background Solid("#59212aff")
    padding (22, 13)
    xminimum 200
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_BACK

style minigame_go_danger_btn_text is button_text:
    font UI_FONT_SEMIBOLD
    size 16
    color "#ffaca4"
    hover_color "#ffffff"
    align (0.5, 0.5)


screen minigame_gameover_screen(
    title=None,
    subtitle=None,
    reason=None,
    hint=None,
    icon_path="gui/minigames/hydraulic/ic_shatter_alert.png",
    can_retry=True
):
    modal True
    zorder 250

    $ _in_sandbox = bool(getattr(store, "_dev_sandbox_active", False))
    $ _title_txt = title if title is not None else __("КРИТИЧЕСКИЙ СБОЙ")
    $ _sub_txt = subtitle if subtitle is not None else __("ИНЦИДЕНТ ПРОТОКОЛА — ТРЕБУЕТСЯ ПОВТОРНАЯ ПОПЫТКА")
    $ _reason_txt = reason if reason is not None else __("Задача прервана из-за критической ошибки.")
    $ _hint_txt = hint if hint is not None else __("Вы вернётесь к моменту непосредственно перед началом мини-игры.")

    if can_retry:
        key "K_RETURN" action Return("retry")
        key "K_KP_ENTER" action Return("retry")
        key "K_SPACE" action Return("retry")

    # Тёмно-алый сумеречный фон с тревогой
    use nexus_terminal_backdrop(alert_level=0.90)
    add Solid("#18060acc")

    fixed:
        align (0.5, 0.5)
        xysize (860, 510)

        frame:
            background Solid("#ff5448dd")
            padding (2, 2)
            xfill True
            yfill True

            frame:
                background Solid("#101424f5")
                padding (42, 34)
                xfill True
                yfill True

                vbox:
                    spacing 18
                    xfill True
                    yfill True

                    # Верхний бейдж
                    frame:
                        xalign 0.5
                        background Solid("#3d1218ee")
                        padding (18, 6)
                        text __("GAME OVER  //  АВАРИЙНОЕ ПРЕРЫВАНИЕ") font UI_FONT_BOLD size 14 color "#ff8e86" substitute False

                    # Иконка + Заголовок
                    vbox:
                        xalign 0.5
                        spacing 10

                        if icon_path and renpy.loadable(icon_path):
                            add Transform(icon_path, xysize=(64, 64), matrixcolor=TintMatrix("#ff665c")) xalign 0.5

                        text _title_txt:
                            font UI_FONT_DISPLAY_BOLD
                            size 32
                            color "#ff8a82"
                            xalign 0.5
                            text_align 0.5
                            substitute False

                        text _sub_txt:
                            font UI_FONT_SEMIBOLD
                            size 14
                            color NEXUS_TEXT_MUTED
                            xalign 0.5
                            text_align 0.5
                            substitute False

                    frame:
                        background Solid("#ff544844")
                        xfill True
                        ysize 1
                        padding (0, 0)

                    # Описание причины и подсказка отката
                    frame:
                        background Solid("#1a1018dd")
                        padding (24, 16)
                        xfill True
                        vbox:
                            spacing 8
                            xfill True
                            text _reason_txt:
                                font UI_FONT_BODY
                                size 17
                                color NEXUS_TEXT_PRIMARY
                                xalign 0.5
                                text_align 0.5
                                substitute False
                            text _hint_txt:
                                font UI_FONT_MEDIUM
                                size 14
                                color NEXUS_TEXT_SECONDARY
                                xalign 0.5
                                text_align 0.5
                                substitute False

                    # Кнопки действий
                    hbox:
                        xalign 0.5
                        yalign 1.0
                        spacing 14

                        if can_retry:
                            button:
                                style "minigame_go_retry_btn"
                                action Return("retry")
                                text __("ПОВТОРИТЬ ПОПЫТКУ") style "minigame_go_retry_btn_text" substitute False

                        if not _in_sandbox:
                            button:
                                style "minigame_go_sec_btn"
                                action ShowMenu("load")
                                text __("ЗАГРУЗИТЬ") style "minigame_go_sec_btn_text" substitute False

                            button:
                                style "minigame_go_danger_btn"
                                action MainMenu(confirm=True)
                                text __("ГЛАВНОЕ МЕНЮ") style "minigame_go_danger_btn_text" substitute False
                        else:
                            button:
                                style "minigame_go_danger_btn"
                                action Function(dev_minigames.exit_sandbox)
                                text __("ВЫЙТИ ИЗ ПЕСОЧНИЦЫ") style "minigame_go_danger_btn_text" substitute False
