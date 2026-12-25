################################################################################
## Модуль истории диалогов (History / Classic VN Backlog)
## Semitone Resonance — Единый стиль «Сумеречная гортензия»
################################################################################

define gui.history_allow_tags = { "alt", "noalt", "rt", "rb", "art" }

init python:
    def is_history_protagonist(h):
        """Проверяет, принадлежит ли реплика Неон (протагонисту)."""
        if not h or not h.who:
            return False
        if getattr(h, "image_tag", None) == "neon":
            return True
        who_str = str(h.who).strip()
        return who_str in (_("Неон"), "Неон", "Neon", getattr(renpy.store.neon, "name", "Неон"))

    class HistoryScrollTo(Action):
        """Быстрая прокрутка списка истории диалогов в самое начало или в конец."""
        def __init__(self, id, target="bottom"):
            self.id = id
            self.target = target

        def __call__(self):
            w = renpy.get_widget(None, self.id)
            if w and hasattr(w, "yadjustment") and w.yadjustment is not None:
                if self.target == "top":
                    w.yadjustment.change(0)
                else:
                    w.yadjustment.change(w.yadjustment.range)
            renpy.restart_interaction()


screen history(return_screen=None):

    tag menu
    modal True
    zorder 150
    predict False

    $ _back_action = ShowMenu(return_screen) if return_screen else Return()

    use ui_menu_backdrop(dim_alpha=0.72)

    key "game_menu" action _back_action
    key "hide_windows" action _back_action

    fixed:
        align (0.5, 0.5)
        xsize 1440
        ysize 940
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 1440
            ysize 874

            frame:
                style "history_panel"
                xfill True
                yfill True

                fixed:
                    xfill True
                    yfill True

                    # Шапка журнала (заголовок сдвинут правее угловой гортензии)
                    vbox:
                        xpos 0
                        ypos 0
                        xfill True
                        spacing 14

                        hbox:
                            xfill True
                            yalign 0.5

                            frame:
                                background None
                                padding (UI_HEADER_FLOWER_PAD, 0, 0, 0)
                                yalign 0.5
                                vbox:
                                    spacing 2
                                    yalign 0.5
                                    text _("История диалогов"):
                                        font UI_FONT_DISPLAY_BOLD
                                        size 38
                                        color UI_TEXT_PRIMARY
                                        outlines [ (2, "#060e1fcc", 0, 2) ]
                                    text _("Журнал прочитанных реплик"):
                                        font UI_FONT_BODY
                                        size 18
                                        color UI_TEXT_MUTED

                            button:
                                style "twilight_mini_btn"
                                xalign 1.0
                                yalign 0.5
                                padding (16, 10)
                                action _back_action
                                tooltip _("Закрыть историю (ESC)")
                                hbox:
                                    spacing 8
                                    yalign 0.5
                                    add "gui/icons/ic_close.png" at ui_icon_interactive(18)
                                    text _("Закрыть") style "twilight_mini_btn_text" size 18

                        use ui_section_divider()

                    # Классический читабельный журнал VN (точная высота вьюпорта)
                    viewport:
                        id "history_vp"
                        xpos 0
                        ypos 96
                        scrollbars "vertical"
                        mousewheel True
                        draggable True
                        pagekeys True
                        yinitial 1.0
                        side_spacing 16
                        xfill True
                        ysize 722

                        vbox:
                            spacing 0
                            xfill True

                            for h in _history_list:
                                $ _is_neon = is_history_protagonist(h)
                                $ what = renpy.filter_text_tags(h.what, allow=gui.history_allow_tags)
                                $ _has_voice = bool(getattr(h, "voice", None) and getattr(h.voice, "filename", None))

                                frame:
                                    style ("history_row_neon" if _is_neon else "history_row_base")
                                    xfill True

                                    hbox:
                                        spacing 22
                                        xfill True

                                        # Компактный левый акцент для реплик протагониста (без yfill True!)
                                        if _is_neon:
                                            frame:
                                                background Solid(UI_ACCENT_ICE)
                                                xsize 3
                                                ysize 30
                                                yalign 0.0
                                                yoffset 4
                                                padding (0, 0)
                                        else:
                                            null width 3

                                        # Колонка имени персонажа
                                        frame:
                                            background None
                                            padding (0, 0)
                                            xsize 230
                                            yalign 0.0

                                            if h.who:
                                                $ _speaker_color = h.who_args.get("color", UI_ACCENT_ICE)
                                                text h.who:
                                                    font UI_FONT_DIALOGUE
                                                    size 26
                                                    color _speaker_color
                                                    xalign 1.0
                                                    text_align 1.0
                                                    outlines [ (1, "#060e1fcc", 0, 1) ]
                                                    substitute False
                                            else:
                                                text "—":
                                                    font UI_FONT_BODY
                                                    size 22
                                                    color UI_TEXT_MUTED
                                                    xalign 1.0

                                        # Основной текст реплики
                                        text what:
                                            style ("history_text_narrator" if not h.who else "history_text_dialogue")
                                            xfill True
                                            substitute False

                                        # Кнопка повторного воспроизведения озвучки
                                        if _has_voice:
                                            button:
                                                style "twilight_mini_btn"
                                                xsize 42
                                                ysize 38
                                                padding (0, 0)
                                                yalign 0.0
                                                action Play("voice", h.voice.filename)
                                                tooltip _("Повторить озвучку")
                                                add "gui/icons/ic_sound.png" at ui_icon_interactive(20)
                                        else:
                                            null width 42

                                # Тонкий делитель между строками журнала
                                frame:
                                    background Solid("#6fa6de24")
                                    xfill True
                                    ysize 1
                                    padding (0, 0)

                            if not _history_list:
                                null height 180
                                text _("История диалогов пока пуста."):
                                    font UI_FONT_BODY
                                    size 24
                                    color UI_TEXT_MUTED
                                    xalign 0.5
                                null height 180

            # Нерастягиваемые угловые гортензии поверх чистой 9-slice панели
            use ui_panel_hydrangeas(tl_size=155, br_size=120)

        # Внешняя панель навигации строго под рамкой
        hbox:
            xpos 0
            ypos 892
            xsize 1440
            ysize 48

            text _("Колесо мыши / Стрелки — прокрутка  •  ESC / ПКМ — закрыть"):
                style "twilight_footer_hint_text"
                yalign 0.5

            hbox:
                xalign 1.0
                yalign 0.5
                spacing 12

                button:
                    style "twilight_mini_btn"
                    padding (14, 8)
                    action HistoryScrollTo("history_vp", "top")
                    hbox:
                        spacing 6
                        yalign 0.5
                        add "gui/icons/ic_up.png" at ui_icon_interactive(18)
                        text _("В начало") style "twilight_mini_btn_text" size 18

                button:
                    style "twilight_mini_btn"
                    padding (14, 8)
                    action HistoryScrollTo("history_vp", "bottom")
                    hbox:
                        spacing 6
                        yalign 0.5
                        add "gui/icons/ic_down.png" at ui_icon_interactive(18)
                        text _("В конец") style "twilight_mini_btn_text" size 18

                textbutton (_("Назад") if return_screen else _("Вернуться в игру")):
                    style "twilight_button_secondary"
                    xsize (190 if return_screen else 230)
                    ysize 44
                    action _back_action


## Стили журнала истории #######################################################

style history_panel is frame:
    background UI_FRAME_PANEL
    padding (44, 28, 44, 28)

style history_row_base is frame:
    background None
    padding (16, 16, 16, 16)

style history_row_neon is frame:
    background Solid("#74b1fd12")
    padding (16, 16, 16, 16)

style history_text_dialogue is default:
    font UI_FONT_DIALOGUE
    size 27
    color UI_TEXT_PRIMARY
    line_spacing 5
    outlines [ (1, "#060e1f99", 0, 1) ]

style history_text_narrator is default:
    font UI_FONT_DIALOGUE
    size 26
    color UI_TEXT_SECONDARY
    italic True
    line_spacing 5

style history_vp_vscrollbar is twilight_vscrollbar
style history_vscrollbar is twilight_vscrollbar
