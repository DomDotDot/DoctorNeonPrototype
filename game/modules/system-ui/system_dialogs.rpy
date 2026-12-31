################################################################################
## Semitone Resonance — Системные диалоги ввода и синхронизации сохранений
## Переработка input, sync_confirm, sync_prompt, sync_success, sync_error, sync_progress
## Единая дизайн-система «Сумеречная гортензия» (Уровень 1)
################################################################################

init offset = 5

# ==============================================================================
# 1. СТАНДАРТНЫЙ ЭКРАН ТЕКСТОВОГО ВВОДА (renpy.input)
# ==============================================================================

screen input(prompt):
    modal True
    zorder 210

    $ _mg_skip = getattr(store, "_minigame_skip_ctx", None)

    on "show" action Function(sys_play_sfx, "panel_open")
    add Solid("#050b18cc")

    fixed:
        align (0.5, 0.5)
        xsize 820
        ysize (436 if _mg_skip is not None else 370)
        at (twilight_panel_in if sys_gpu_anim_enabled() else None)

        fixed:
            xpos 0
            ypos 0
            xsize 820
            ysize 370

            frame:
                background sys_safe_panel_bg()
                xfill True
                yfill True
                padding (46, 34)

                vbox:
                    spacing 18
                    xfill True
                    yalign 0.5

                    hbox:
                        xalign 0.5
                        yalign 0.5
                        spacing 12
                        add "gui/icons/ic_text.png" at ui_icon_tf(26, UI_ACCENT_ICE)
                        text _("Ввод текста") font UI_FONT_DISPLAY_BOLD size 30 color UI_TEXT_PRIMARY yalign 0.5

                    use ui_section_divider(width=540)

                    text prompt:
                        font UI_FONT_MEDIUM
                        size 20
                        color UI_TEXT_SECONDARY
                        xalign 0.5
                        text_align 0.5

                    frame:
                        style "twilight_inset_frame"
                        xfill True
                        padding (18, 12)
                        input id "input":
                            font UI_FONT_BODY
                            size 22
                            color UI_TEXT_PRIMARY
                            xalign 0.0

                    text _("Нажмите Enter для подтверждения"):
                        font UI_FONT_BODY
                        size 16
                        color UI_TEXT_MUTED
                        xalign 0.5

            use ui_panel_hydrangeas(tl_size=122, br_size=92)

        if _mg_skip is not None:
            hbox:
                xpos 0
                ypos 386
                xsize 820
                ysize 50

                button:
                    style "twilight_button_secondary"
                    activate_sound UI_SFX_CLICK
                    xalign 0.5
                    yalign 0.5
                    xsize 310
                    ysize 48
                    action Show(
                        "minigame_skip_confirm",
                        title=_mg_skip["title"],
                        desc=_mg_skip["desc"],
                        confirm_action=Function(minigame_skip_execute_jump, _mg_skip["target_label"]),
                        extra_note=_mg_skip.get("extra_note"),
                    )
                    hbox:
                        align (0.5, 0.5)
                        spacing 8
                        add "gui/icons/ic_skip.png" at ui_icon_tf(18, UI_TEXT_PRIMARY)
                        text _("Пропустить мини-игру") style "twilight_button_secondary_text" size 18


# ==============================================================================
# 2. ЭКРАНЫ REN'PY SAVE SYNC (sync_confirm, sync_prompt, sync_success, sync_error, sync_progress)
# ==============================================================================

screen sync_confirm():
    modal True
    layer config.interface_layer
    zorder 100

    on "show" action Function(sys_play_sfx, "panel_open")
    add Solid("#050b18cc")

    use sys_modal_popup(
        _("Синхронизация сохранений"),
        icon="gui/icons/ic_database.png",
        tone="info",
        width=780,
        close_action=Return(False)
    ):
        text _("Ваши сохранения будут зашифрованы и загружены на сервер {a=https://sync.renpy.org}Ren'Py Sync{/a}.\nПродолжить выгрузку?"):
            font UI_FONT_BODY
            size 20
            color UI_TEXT_PRIMARY
            text_align 0.5
            xalign 0.5

        null height 8

        hbox:
            xalign 0.5
            spacing 20
            textbutton _("Да, загрузить"):
                style "twilight_button_ok"
                xsize 230
                ysize 50
                action Return(True)
            textbutton _("Отмена"):
                style "twilight_button_secondary"
                xsize 190
                ysize 50
                action Return(False)

    use sys_tooltip_overlay
    use sys_inline_toast


screen sync_prompt(prompt):
    modal True
    layer config.interface_layer
    zorder 100

    on "show" action Function(sys_play_sfx, "panel_open")
    add Solid("#050b18cc")

    use sys_modal_popup(
        _("Введите Sync ID"),
        icon="gui/icons/ic_database.png",
        tone="info",
        width=820,
        close_action=Return("")
    ):
        text prompt:
            font UI_FONT_BODY
            size 19
            color UI_TEXT_SECONDARY
            text_align 0.5
            xalign 0.5

        frame:
            style "twilight_inset_frame"
            xfill True
            padding (18, 12)
            input id "input":
                xalign 0.5
                font "DejaVuSans.woff2"
                size 26
                color UI_ACCENT_ICE

        text _("Будет выполнено подключение к серверу {a=https://sync.renpy.org}Ren'Py Sync{/a}. Нажмите Enter после ввода кода."):
            font UI_FONT_BODY
            size 16
            color UI_TEXT_MUTED
            text_align 0.5
            xalign 0.5

        hbox:
            xalign 0.5
            textbutton _("Отмена"):
                style "twilight_button_secondary"
                xsize 200
                ysize 48
                action Return("")

    use sys_tooltip_overlay
    use sys_inline_toast


screen sync_success(sync_id):
    modal True
    layer config.interface_layer
    zorder 100

    on "show" action Function(sys_play_sfx, "confirm")
    add Solid("#050b18cc")

    use sys_modal_popup(
        _("Синхронизация выполнена"),
        icon="gui/icons/ic_check.png",
        tone="ok",
        width=820,
        close_action=Return(True)
    ):
        text _("Ваш код синхронизации (Sync ID):") font UI_FONT_MEDIUM size 19 color UI_TEXT_SECONDARY xalign 0.5

        frame:
            style "twilight_card_ok"
            xsize 420
            xalign 0.5
            padding (24, 14)
            text "[sync_id!q]" font "DejaVuSans.woff2" size 32 bold True color UI_STATUS_OK xalign 0.5

        text _("Используйте этот код на другом устройстве для загрузки сохранений.\nКод действует 1 час. Сервис поддерживается {a=https://www.renpy.org/sponsors.html}спонсорами Ren'Py{/a}."):
            font UI_FONT_BODY
            size 17
            color UI_TEXT_SECONDARY
            text_align 0.5
            xalign 0.5

        hbox:
            xalign 0.5
            spacing 16
            button:
                style "twilight_button"
                xsize 260
                ysize 48
                action Function(sys_copy_to_clipboard, sync_id, _("Sync ID скопирован в буфер обмена"))
                hbox:
                    align (0.5, 0.5)
                    spacing 8
                    add "gui/icons/ic_copy.png" at ui_icon_tf(18, "#ffffff")
                    text _("Копировать Sync ID") style "twilight_button_text" size 18
            textbutton _("Продолжить"):
                style "twilight_button_secondary"
                xsize 190
                ysize 48
                action Return(True)

    use sys_tooltip_overlay
    use sys_inline_toast


screen sync_error(message):
    modal True
    layer config.interface_layer
    zorder 100

    on "show" action Function(sys_play_sfx, "danger")
    add Solid("#050b18cc")

    use sys_modal_popup(
        _("Ошибка синхронизации"),
        icon="gui/icons/ic_warning.png",
        tone="danger",
        width=760,
        close_action=Return(True)
    ):
        text message:
            font UI_FONT_BODY
            size 19
            color "#ffe4e6"
            text_align 0.5
            xalign 0.5

        null height 6

        hbox:
            xalign 0.5
            textbutton _("Продолжить"):
                style "twilight_button_secondary"
                xsize 200
                ysize 48
                action Return(True)

    use sys_tooltip_overlay
    use sys_inline_toast


screen sync_progress():
    modal True
    layer config.interface_layer
    zorder 100

    add Solid("#050b18cc")

    fixed:
        align (0.5, 0.5)
        xsize 740
        ysize 280

        frame:
            background sys_safe_panel_bg()
            xfill True
            yfill True
            padding (44, 34)

            vbox:
                spacing 18
                xfill True
                yalign 0.5

                hbox:
                    xalign 0.5
                    spacing 12
                    add "gui/icons/ic_refresh.png" at ui_icon_tf(26, UI_ACCENT_ICE)
                    text _("Синхронизация сохранений...") font UI_FONT_DISPLAY_BOLD size 28 color UI_TEXT_PRIMARY yalign 0.5

                use ui_section_divider(width=460)

                bar value FetchProgressValue() xsize 540 ysize 16 xalign 0.5 style "twilight_progress_bar"

                text _("Пожалуйста, подождите — идёт обмен зашифрованными данными с сервером."):
                    font UI_FONT_BODY
                    size 17
                    color UI_TEXT_MUTED
                    xalign 0.5

        use ui_panel_hydrangeas(tl_size=110, br_size=84)

    key "game_menu" action NullAction()
