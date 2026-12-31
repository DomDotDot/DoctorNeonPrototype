################################################################################
## Модуль интерфейса диалогов (Say & Quick Menu)
## Semitone Resonance — Единый стиль «Сумеречная гортензия»
################################################################################

## Экран say ###################################################################

screen say(who, what):

    default ctc = None

    # -------------------------------------------------------------------------
    # Гипнотический эффект Серафины (при репликах с тильдой '~')
    # -------------------------------------------------------------------------
    $ seraphina_hypnosis_update_state(who, what)
    $ _hyp_active = is_seraphina_hypnosis(who, what)
    $ _hyp_static = bool(getattr(persistent, "disable_gpu_animations", False) or getattr(persistent, "reduce_flashes", False))

    if _hyp_active:
        if not _hyp_static:
            add Solid("#050811"):
                xsize config.screen_width
                ysize config.screen_height
                at seraphina_hypnosis_screen_tf
        else:
            add Solid("#050811"):
                xsize config.screen_width
                ysize config.screen_height
                at seraphina_hypnosis_static_tf

    $ _tb_alpha = get_textbox_opacity() if hasattr(store, "get_textbox_opacity") else 1.0
    $ _has_who = bool(who)
    $ _ctc_size = get_ctc_target_size() if hasattr(store, "get_ctc_target_size") else 34
    $ _name_row_h = max(_ctc_size + 12, int(round(gui.name_text_size * 1.26)))

    window:
        id "window"
        background Transform("gui/textbox.png", alpha=_tb_alpha)

        vbox:
            xalign 0.5
            ypos (gui.name_ypos if _has_who else 66)
            spacing 0

            if _has_who:
                # Сбалансированный 3-колоночный ряд: имя всегда строго по центру над
                # разделительной линией, а CTC появляется прямо справа от имени
                # в фиксированном размере без смещения имени влево.
                hbox:
                    xalign 0.5
                    spacing 12
                    ysize _name_row_h

                    null width _ctc_size

                    $ _name_fx = get_name_effect(who)
                    if _name_fx is not None:
                        add _name_fx yalign 0.5
                    else:
                        text who id "who" yalign 0.5

                    fixed:
                        xysize (_ctc_size, _ctc_size)
                        yalign 0.5
                        if ctc is not None:
                            add get_fixed_size_ctc(ctc, _ctc_size) xalign 0.0 yalign 0.5

                null height 4
                add "gui/dialogue_divider.png" xalign 0.5
                null height 14

            text what id "what":
                xalign 0.5
                xsize gui.dialogue_width
                text_align gui.dialogue_text_xalign
                at (seraphina_hypnosis_text_flicker if (_hyp_active and not _hyp_static) else default_dialogue_tf)

        # CTC для рассказчика (когда имени нет) — в правом нижнем углу стеклянной рамки
        if (not _has_who) and (ctc is not None):
            fixed:
                xysize (_ctc_size, _ctc_size)
                xpos (gui.textbox_width - 122)
                xanchor 1.0
                ypos (gui.textbox_height - 38)
                yanchor 1.0
                add get_fixed_size_ctc(ctc, _ctc_size) align (0.5, 0.5)

    ## Боковое изображение ("голова"), если используется
    if not renpy.variant("small"):
        add SideImage() xalign 0.0 yalign 1.0

    # Ачивка "Вдумчивый читатель": 3 минуты на реплике Неон
    if who is not None and (who == _("Неон") or who == "Неон" or who == "Neon" or who == neon.name):
        timer 180.0 action Function(grant_achievement, "thoughtful_reader")

    on "hide" action Function(restore_hypnosis)


init python:
    if 'namebox' not in config.character_id_prefixes:
        config.character_id_prefixes.append('namebox')

style window is default
style say_label is default
style say_dialogue is default
style say_thought is say_dialogue

style namebox is default
style namebox_label is say_label

style window:
    xalign 0.5
    xsize gui.textbox_width
    ysize gui.textbox_height
    yalign gui.textbox_yalign
    padding (0, 0, 0, 0)
    background "gui/textbox.png"

style namebox:
    xalign 0.5
    yalign 0.5

style say_label:
    properties gui.text_properties("name", accent=True)
    xalign 0.5
    text_align 0.5
    outlines [ (2, "#060e1fcc", 0, 1) ]

style say_dialogue:
    properties gui.text_properties("dialogue")
    xalign 0.5
    xsize gui.dialogue_width
    text_align gui.dialogue_text_xalign
    outlines [ (1, "#060e1fbb", 0, 1) ]
    adjust_spacing False


default _prologue_was_skipped = False

init python:
    def skip_first_run_prologue():
        """Безопасно пропускает первый пролог к финальной вспышке и логотипу из любого контекста."""
        renpy.hide_screen("prologue_skip_confirm")
        renpy.hide_screen("confirm")
        store._prologue_was_skipped = True
        if renpy.context()._menu:
            renpy.jump_out_of_context("krypton_firstmeet_flashback_finale")
        else:
            renpy.jump("krypton_firstmeet_flashback_finale")


## Модальное окно подтверждения скипа первого пролога ##########################

screen prologue_skip_confirm():
    modal True
    zorder 250

    on "show" action Function(ui_sfx_play, "panel_open")
    key "game_menu" action [Function(ui_sfx_play, "panel_close"), Hide("prologue_skip_confirm")]

    add Solid("#050b18cc")

    fixed:
        align (0.5, 0.5)
        xsize 780
        ysize 440
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 780
            ysize 372

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (48, 34)

                vbox:
                    spacing 16
                    xfill True
                    yalign 0.5

                    hbox:
                        spacing 14
                        xalign 0.5
                        yalign 0.5
                        add "gui/icons/ic_warning.png" at ui_icon_tf(28, UI_STATUS_WARN)
                        text _("Пропустить пролог?"):
                            font UI_FONT_DISPLAY_BOLD
                            size 34
                            color UI_TEXT_PRIMARY
                            yalign 0.5

                    use ui_section_divider(width=540)

                    vbox:
                        spacing 12
                        xalign 0.5

                        text _("Пролог знакомит с ключевым воспоминанием и задаёт тон всей истории — пропустив его, вы потеряете важный контекст."):
                            font UI_FONT_SEMIBOLD
                            size 21
                            color UI_TEXT_PRIMARY
                            text_align 0.5
                            xalign 0.5
                            layout "subtitle"

                        text _("Вы всегда сможете перепройти его позже в разделе «Выбор глав»."):
                            font UI_FONT_BODY
                            size 18
                            color UI_TEXT_SECONDARY
                            text_align 0.5
                            xalign 0.5

            use ui_panel_hydrangeas(tl_size=135, br_size=105)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 390
            xsize 780
            ysize 50

            hbox:
                xalign 0.5
                yalign 0.5
                spacing 24

                textbutton _("Пропустить пролог"):
                    style "twilight_button_danger"
                    xsize 280
                    ysize 50
                    action Function(skip_first_run_prologue)

                textbutton _("Остаться в прологе"):
                    style "twilight_button_secondary"
                    xsize 280
                    ysize 50
                    action [Function(ui_sfx_play, "panel_close"), Hide("prologue_skip_confirm")]


## Экран быстрого меню #########################################################
##
## Минималистичная сумеречно-стеклянная полоса тонких линейных иконок с
## всплывающими подсказками (tooltip) в правом нижнем углу текстового окна.

screen quick_menu():

    zorder 100

    $ _is_first_prologue = bool(getattr(persistent, "prologue_first_run", False))
    $ _mg_skip = getattr(store, "_minigame_skip_ctx", None)

    if quick_menu and getattr(persistent, "show_quick_menu", True):

        frame:
            background UI_FRAME_QUICK_BAR
            padding (12, 4)
            xpos 1656
            xanchor 1.0
            ypos 1020
            yanchor 0.0

            hbox:
                spacing 4
                yalign 0.5

                if _is_first_prologue:
                    # Компактная панель первого пролога: Пропустить пролог | Настройки | Меню паузы
                    button:
                        style "twilight_quick_action_btn"
                        action Show("prologue_skip_confirm")
                        tooltip _("Пропустить пролог и перейти к главному меню")
                        hbox:
                            spacing 8
                            yalign 0.5
                            add "gui/icons/ic_skip.png" at ui_icon_interactive(18)
                            text _("Пропустить пролог") style "twilight_quick_action_text"

                    frame:
                        background Solid("#6fa6de44")
                        xsize 1
                        ysize 22
                        yalign 0.5
                        margin (4, 0)

                    button:
                        style "twilight_quick_icon_btn"
                        action ShowMenu('settings_menu')
                        tooltip _("Настройки")
                        add "gui/icons/ic_settings.png" at ui_icon_interactive(22)

                    button:
                        style "twilight_quick_icon_btn"
                        action ShowMenu()
                        tooltip _("Меню паузы (ESC)")
                        add "gui/icons/ic_menu.png" at ui_icon_interactive(22)
                else:
                    if _mg_skip is not None:
                        button:
                            style "twilight_quick_action_btn"
                            action Show(
                                "minigame_skip_confirm",
                                title=_mg_skip["title"],
                                desc=_mg_skip["desc"],
                                confirm_action=Function(minigame_skip_execute_jump, _mg_skip["target_label"]),
                                extra_note=_mg_skip.get("extra_note"),
                            )
                            tooltip _("Пропустить текущий сегмент мини-игры")
                            hbox:
                                spacing 8
                                yalign 0.5
                                add "gui/icons/ic_skip.png" at ui_icon_interactive(18)
                                text _("Пропустить мини-игру") style "twilight_quick_action_text"

                        frame:
                            background Solid("#6fa6de44")
                            xsize 1
                            ysize 22
                            yalign 0.5
                            margin (4, 0)

                    button:
                        style "twilight_quick_icon_btn"
                        action Rollback()
                        tooltip _("Назад (Rollback)")
                        add "gui/icons/ic_back.png" at ui_icon_interactive(22)

                    button:
                        style "twilight_quick_icon_btn"
                        action ShowMenu('history')
                        tooltip _("История диалогов")
                        add "gui/icons/ic_history.png" at ui_icon_interactive(22)

                    button:
                        style "twilight_quick_icon_btn"
                        action Skip()
                        alternate Skip(fast=True, confirm=True)
                        tooltip _("Пропуск (ПКМ — быстрый)")
                        add "gui/icons/ic_skip.png" at ui_icon_interactive(22)

                    button:
                        style "twilight_quick_icon_btn"
                        action Preference("auto-forward", "toggle")
                        tooltip _("Авточтение")
                        add "gui/icons/ic_auto.png" at ui_icon_interactive(22)

                    # Тонкий вертикальный разделитель между навигацией и сейвами / меню
                    frame:
                        background Solid("#6fa6de44")
                        xsize 1
                        ysize 22
                        yalign 0.5
                        margin (4, 0)

                    if not _in_replay:
                        button:
                            style "twilight_quick_icon_btn"
                            action ShowMenu('save')
                            tooltip _("Сохранить игру")
                            add "gui/icons/ic_save.png" at ui_icon_interactive(22)

                        button:
                            style "twilight_quick_icon_btn"
                            activate_sound UI_SFX_SAVE
                            action QuickSave()
                            tooltip _("Быстрое сохранение")
                            add "gui/icons/ic_qsave.png" at ui_icon_interactive(22)

                        button:
                            style "twilight_quick_icon_btn"
                            activate_sound UI_SFX_LOAD
                            action QuickLoad(confirm=bool(getattr(persistent, "confirm_quick_load", True)))
                            tooltip _("Быстрая загрузка")
                            add "gui/icons/ic_qload.png" at ui_icon_interactive(22)

                        frame:
                            background Solid("#6fa6de44")
                            xsize 1
                            ysize 22
                            yalign 0.5
                            margin (4, 0)

                    button:
                        style "twilight_quick_icon_btn"
                        action ShowMenu('settings_menu')
                        tooltip _("Настройки")
                        add "gui/icons/ic_settings.png" at ui_icon_interactive(22)

                    button:
                        style "twilight_quick_icon_btn"
                        action ShowMenu()
                        tooltip _("Меню паузы (ESC)")
                        add "gui/icons/ic_menu.png" at ui_icon_interactive(22)

    elif quick_menu and (not _is_first_prologue) and (_mg_skip is not None):
        # Компактный фолбэк-ярлык пропуска мини-игры, если пользователь скрыл quick_menu в настройках
        frame:
            background UI_FRAME_QUICK_BAR
            padding (12, 4)
            xpos 1656
            xanchor 1.0
            ypos 1020
            yanchor 0.0

            button:
                style "twilight_quick_action_btn"
                action Show(
                    "minigame_skip_confirm",
                    title=_mg_skip["title"],
                    desc=_mg_skip["desc"],
                    confirm_action=Function(minigame_skip_execute_jump, _mg_skip["target_label"]),
                    extra_note=_mg_skip.get("extra_note"),
                )
                tooltip _("Пропустить текущий сегмент мини-игры")
                hbox:
                    spacing 8
                    yalign 0.5
                    add "gui/icons/ic_skip.png" at ui_icon_interactive(18)
                    text _("Пропустить мини-игру") style "twilight_quick_action_text"


init python:
    if "quick_menu" not in config.overlay_screens:
        config.overlay_screens.append("quick_menu")

default quick_menu = True

style quick_button is twilight_quick_icon_btn
style quick_button_text is button_text:
    font UI_FONT_SEMIBOLD
    size 20
    idle_color UI_TEXT_SECONDARY
    hover_color "#ffffff"
    selected_color UI_ACCENT_ICE
    insensitive_color UI_TEXT_DISABLED
    xalign 0.5
    yalign 0.5
