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


## Экран быстрого меню #########################################################
##
## Минималистичная сумеречно-стеклянная полоса тонких линейных иконок с
## всплывающими подсказками (tooltip) в правом нижнем углу текстового окна.

screen quick_menu():

    zorder 100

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
