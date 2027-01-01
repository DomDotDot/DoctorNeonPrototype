################################################################################
## Центр уведомлений — Единый стиль «Сумеречная гортензия»
################################################################################

screen notification_center():
    tag menu
    modal True

    use ui_menu_backdrop(dim_alpha=0.64)
    on "show" action Function(check_notification_center_achievement)
    on "replace" action Function(check_notification_center_achievement)
    key "game_menu" action [Function(mark_all_read), Return()]

    fixed:
        align (0.5, 0.5)
        xsize 1180
        ysize 880
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 1180
            ysize 814

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (44, 28)

                fixed:
                    xfill True
                    yfill True

                    # Шапка (заголовок сдвинут правее угловой гортензии)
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
                                    text _("Центр уведомлений") style "twilight_title_text" text_align 0.0
                                    text _("Системные сообщения, обращения автора и обновления") style "twilight_hint_text"

                            if get_unread_count() > 0:
                                textbutton _("Прочитать все"):
                                    action Function(mark_all_read)
                                    style "twilight_mini_btn"
                                    text_style "twilight_mini_btn_text"
                                    xalign 1.0
                                    yalign 0.5

                        use ui_section_divider()

                    # Список уведомлений (точная высота вьюпорта, без yfill True на полоске!)
                    viewport:
                        xpos 0
                        ypos 100
                        scrollbars "vertical"
                        mousewheel True
                        draggable True
                        xfill True
                        ysize 658
                        side_spacing 14

                        vbox:
                            spacing 14
                            xfill True

                            if not persistent.notifications:
                                null height 180
                                text _("Уведомлений пока нет.") font UI_FONT_BODY size 22 color UI_TEXT_MUTED xalign 0.5
                                null height 180

                            for note in persistent.notifications:
                                frame:
                                    style "twilight_card"
                                    background (UI_FRAME_CARD_IDLE if note.is_read else UI_FRAME_CARD_SEL)
                                    xfill True
                                    padding (22, 18)

                                    hbox:
                                        spacing 18
                                        xfill True

                                        # Компактный вертикальный акцент фиксированной высоты (не растягивает карточку!)
                                        frame:
                                            background Solid(UI_STATUS_WARN if not note.is_read else "#4c71a055")
                                            xsize 4
                                            ysize 44
                                            yalign 0.0
                                            yoffset 4
                                            padding (0, 0)

                                        vbox:
                                            spacing 8
                                            xfill True

                                            hbox:
                                                xfill True
                                                yalign 0.5
                                                text "[note.title!t]":
                                                    font UI_FONT_BOLD
                                                    size 22
                                                    color (UI_TEXT_PRIMARY if not note.is_read else UI_TEXT_SECONDARY)
                                                    yalign 0.5

                                                button:
                                                    style "twilight_mini_btn"
                                                    xsize 36
                                                    ysize 36
                                                    padding (0, 0)
                                                    xalign 1.0
                                                    yalign 0.0
                                                    action Function(delete_notification, note)
                                                    tooltip _("Удалить уведомление")
                                                    add "gui/icons/ic_close.png" at ui_icon_interactive(16, idle_tint="#8aa8ce", hover_tint="#fda4af")

                                            text "[note.message!t]":
                                                font UI_FONT_BODY
                                                size 19
                                                color (UI_TEXT_PRIMARY if not note.is_read else UI_TEXT_SECONDARY)
                                                line_spacing 4

                                            if note.version_tag:
                                                null height 6
                                                hbox:
                                                    spacing 12
                                                    yalign 0.5
                                                    if note.link_itch:
                                                        textbutton _("Itch.io"):
                                                            action OpenURL(note.link_itch)
                                                            style "twilight_mini_btn"
                                                            text_style "twilight_mini_btn_text"
                                                    if note.link_github:
                                                        textbutton _("GitHub"):
                                                            action OpenURL(note.link_github)
                                                            style "twilight_mini_btn"
                                                            text_style "twilight_mini_btn_text"

                                                    if persistent.ignored_version == note.version_tag:
                                                        textbutton _("Включить напоминание"):
                                                            action SetField(persistent, "ignored_version", None)
                                                            style "twilight_mini_btn"
                                                            text_style "twilight_mini_btn_text"
                                                    else:
                                                        textbutton _("Не напоминать"):
                                                            action SetField(persistent, "ignored_version", note.version_tag)
                                                            style "twilight_mini_btn"
                                                            text_style "twilight_mini_btn_text"

            use ui_panel_hydrangeas(tl_size=150, br_size=115)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 832
            xsize 1180
            ysize 48
            text _("ESC — Вернуться назад") style "twilight_footer_hint_text" yalign 0.5
            textbutton _("Назад"):
                action [Function(mark_all_read), Return()]
                style "twilight_button_secondary"
                xsize 190
                ysize 44
                xalign 1.0
                yalign 0.5
