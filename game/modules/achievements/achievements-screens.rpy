# =============================================================================
# ДОСТИЖЕНИЯ — Единый стиль «Сумеречная гортензия»
# =============================================================================

transform ach_icon_thumb(w=86, h=86):
    fit "contain"
    xysize (w, h)
    align (0.5, 0.5)

transform ach_icon_locked(w=86, h=86):
    fit "contain"
    xysize (w, h)
    align (0.5, 0.5)
    matrixcolor TintMatrix("#6e84a3") * SaturationMatrix(0.15)

transform ach_toast_appear:
    on show:
        alpha 0.0 yoffset -24
        easeout_cubic 0.28 alpha 1.0 yoffset 0
    on hide:
        easein_cubic 0.24 alpha 0.0 yoffset -18

# Дефолтные графические заглушки для иконок в сумеречной палитре
image ach_default_icon_unlocked:
    Composite(
        (128, 128),
        (0, 0), Solid("#102143"),
        (4, 4), Solid("#9ad1fa", xsize=120, ysize=120),
        (7, 7), Solid("#152a52", xsize=114, ysize=114),
        (32, 32), Transform("gui/icons/ic_trophy.png", xysize=(64, 64), matrixcolor=TintMatrix("#fcd34d"))
    )

image ach_default_icon_locked:
    Composite(
        (128, 128),
        (0, 0), Solid("#0b162e"),
        (4, 4), Solid("#41618e", xsize=120, ysize=120),
        (7, 7), Solid("#0d1a33", xsize=114, ysize=114),
        (36, 36), Transform("gui/icons/ic_lock.png", xysize=(56, 56), matrixcolor=TintMatrix("#8aa8ce"), alpha=0.55)
    )


# =============================================================================
# ОСНОВНОЙ ЭКРАН ДОСТИЖЕНИЙ
# =============================================================================
screen achievements_screen():
    tag menu
    modal True
    zorder 25

    use ui_menu_backdrop(dim_alpha=0.64)
    key "game_menu" action Return()

    default current_filter = "all"

    $ unlocked_count, total_count, percent_val = get_achievements_stats()

    python:
        if current_filter == "all":
            displayed_achievements = achievements_list
        elif current_filter == "unlocked":
            displayed_achievements = [a for a in achievements_list if a.is_unlocked()]
        elif current_filter == "locked":
            displayed_achievements = [a for a in achievements_list if not a.is_unlocked()]
        elif current_filter == "normal":
            displayed_achievements = [a for a in achievements_list if a.ach_type == ACH_TYPE_NORMAL]
        elif current_filter == "hidden":
            displayed_achievements = [a for a in achievements_list if a.ach_type == ACH_TYPE_HIDDEN]
        elif current_filter == "tracking":
            displayed_achievements = [a for a in achievements_list if a.ach_type == ACH_TYPE_TRACKING]
        else:
            displayed_achievements = achievements_list

    fixed:
        align (0.5, 0.5)
        xsize 1380
        ysize 920
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 1380
            ysize 854

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (42, 26)

                fixed:
                    xfill True
                    yfill True

                    # Шапка и фильтры
                    vbox:
                        xpos 0
                        ypos 0
                        xfill True
                        spacing 14

                        # Шапка со статистикой и прогресс-баром
                        hbox:
                            xfill True
                            yalign 0.5

                            frame:
                                background None
                                padding (UI_HEADER_FLOWER_PAD, 0, 0, 0)
                                yalign 0.5
                                vbox:
                                    spacing 2
                                    text _("Достижения") style "twilight_title_text" text_align 0.0
                                    text _("Коллекция наград и скрытых открытий") style "twilight_hint_text"

                            vbox:
                                xalign 1.0
                                yalign 0.5
                                spacing 6

                                hbox:
                                    xalign 1.0
                                    spacing 10
                                    text _("Разблокировано:") font UI_FONT_MEDIUM size 19 color UI_TEXT_SECONDARY
                                    text "[unlocked_count] / [total_count] ([percent_val]%)":
                                        font UI_FONT_BOLD
                                        size 20
                                        color (UI_STATUS_OK if percent_val == 100 else UI_ACCENT_ICE)

                                bar:
                                    value unlocked_count
                                    range (total_count if total_count > 0 else 1)
                                    xsize 420
                                    style "twilight_progress_bar"
                                    xalign 1.0

                        use ui_section_divider()

                        # Фильтры
                        hbox:
                            xalign 0.5
                            spacing 10

                            textbutton _("Все"):
                                action SetScreenVariable("current_filter", "all")
                                style "ach_filter_button"
                                selected (current_filter == "all")

                            textbutton _("Обычные"):
                                action SetScreenVariable("current_filter", "normal")
                                style "ach_filter_button"
                                selected (current_filter == "normal")

                            textbutton _("Скрытые"):
                                action SetScreenVariable("current_filter", "hidden")
                                style "ach_filter_button"
                                selected (current_filter == "hidden")

                            textbutton _("Прогресс"):
                                action SetScreenVariable("current_filter", "tracking")
                                style "ach_filter_button"
                                selected (current_filter == "tracking")

                            textbutton _("Открытые"):
                                action SetScreenVariable("current_filter", "unlocked")
                                style "ach_filter_button"
                                selected (current_filter == "unlocked")

                    # Список достижений (точная высота, без выталкивания футера)
                    viewport:
                        xpos 0
                        ypos 158
                        xfill True
                        ysize 644
                        scrollbars "vertical"
                        mousewheel True
                        draggable True
                        side_spacing 14

                        vbox:
                            spacing 12
                            xfill True

                            if not displayed_achievements:
                                frame:
                                    background None
                                    xfill True
                                    ysize 240
                                    text _("В этой категории пока нет достижений."):
                                        font UI_FONT_BODY
                                        color UI_TEXT_MUTED
                                        size 22
                                        align (0.5, 0.5)

                            for ach in displayed_achievements:
                                $ is_un = ach.is_unlocked()

                                button:
                                    style ("ach_card_button_unlocked" if is_un else "ach_card_button")
                                    action Show("achievement_detail", ach=ach)

                                    hbox:
                                        spacing 18
                                        yalign 0.5
                                        xfill True

                                        # Иконка достижения
                                        frame:
                                            xysize (86, 86)
                                            background Solid("#091326")
                                            padding (0, 0)
                                            yalign 0.5

                                            if is_un:
                                                add ach.get_icon_displayable() at ach_icon_thumb(86, 86)
                                            else:
                                                add ach.get_icon_displayable() at ach_icon_locked(86, 86)

                                        # Информация
                                        vbox:
                                            yalign 0.5
                                            spacing 5
                                            xfill True

                                            hbox:
                                                spacing 12
                                                yalign 0.5
                                                xfill True

                                                hbox:
                                                    spacing 10
                                                    yalign 0.5

                                                    text ach.get_display_name():
                                                        font UI_FONT_SEMIBOLD
                                                        size 22
                                                        color (UI_TEXT_PRIMARY if is_un else UI_TEXT_SECONDARY)

                                                    if ach.ach_type == ACH_TYPE_HIDDEN:
                                                        frame:
                                                            background Solid("#3b2a66cc")
                                                            padding (10, 3)
                                                            yalign 0.5
                                                            text _("Скрытое") font UI_FONT_BOLD size 15 color "#d8b4fe"
                                                    elif ach.ach_type == ACH_TYPE_TRACKING:
                                                        frame:
                                                            background Solid(UI_STATUS_INFO_BG)
                                                            padding (10, 3)
                                                            yalign 0.5
                                                            text _("Прогресс") font UI_FONT_BOLD size 15 color UI_ACCENT_ICE
                                                    else:
                                                        frame:
                                                            background Solid("#102143cc")
                                                            padding (10, 3)
                                                            yalign 0.5
                                                            text _("Обычное") font UI_FONT_MEDIUM size 15 color UI_TEXT_MUTED

                                                if is_un:
                                                    text ach.get_unlock_time_string():
                                                        font UI_FONT_MEDIUM
                                                        size 17
                                                        color UI_STATUS_OK
                                                        xalign 1.0
                                                        yalign 0.5

                                            text ach.get_display_description():
                                                font UI_FONT_BODY
                                                size 18
                                                color (UI_TEXT_SECONDARY if is_un else UI_TEXT_MUTED)

                                            if ach.ach_type == ACH_TYPE_TRACKING:
                                                hbox:
                                                    spacing 12
                                                    yalign 0.5

                                                    bar:
                                                        value ach.get_progress()
                                                        range ach.max_progress
                                                        xsize 320
                                                        style "twilight_progress_bar"
                                                        yalign 0.5

                                                    text "[ach.get_progress()] / [ach.max_progress]":
                                                        font UI_FONT_SEMIBOLD
                                                        size 17
                                                        color (UI_STATUS_OK if is_un else UI_ACCENT_ICE)
                                                        yalign 0.5

                                        # Статус справа (линейная иконка)
                                        frame:
                                            background None
                                            xsize 44
                                            yalign 0.5
                                            if is_un:
                                                add "gui/icons/ic_check.png" at ui_icon_tf(26, UI_STATUS_OK)
                                            else:
                                                add "gui/icons/ic_lock.png" at ui_icon_tf(24, UI_TEXT_MUTED)

            use ui_panel_hydrangeas(tl_size=150, br_size=115)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 872
            xsize 1380
            ysize 48
            text _("Нажмите на карточку для подробностей  •  ESC — Назад") style "twilight_footer_hint_text" yalign 0.5
            textbutton _("Назад"):
                action Return()
                style "twilight_button_secondary"
                xsize 190
                ysize 44
                xalign 1.0
                yalign 0.5


# =============================================================================
# МОДАЛЬНОЕ ОКНО ДЕТАЛЬНОГО ПРОСМОТРА ДОСТИЖЕНИЯ
# =============================================================================
screen achievement_detail(ach):
    modal True
    zorder 100

    on "show" action Function(ui_sfx_play, "panel_open")

    add Solid("#050b18cc")

    button:
        xfill True
        yfill True
        background None
        action Hide("achievement_detail")

    $ is_un = ach.is_unlocked()

    fixed:
        align (0.5, 0.5)
        xsize 740
        ysize 640
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 740
            ysize 574

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (44, 30)

                vbox:
                    align (0.5, 0.5)
                    spacing 16
                    xfill True

                    frame:
                        xalign 0.5
                        xysize (156, 156)
                        background UI_FRAME_CARD_IDLE
                        padding (6, 6)

                        if is_un:
                            add ach.get_icon_displayable() at ach_icon_thumb(144, 144)
                        else:
                            add ach.get_icon_displayable() at ach_icon_locked(144, 144)

                    text ach.get_display_name():
                        font UI_FONT_DISPLAY_BOLD
                        size 32
                        xalign 0.5
                        text_align 0.5
                        color (UI_TEXT_PRIMARY if is_un else UI_TEXT_SECONDARY)

                    hbox:
                        xalign 0.5
                        spacing 14

                        if ach.ach_type == ACH_TYPE_HIDDEN:
                            text _("Тип: Скрытое") font UI_FONT_SEMIBOLD size 18 color "#d8b4fe"
                        elif ach.ach_type == ACH_TYPE_TRACKING:
                            text _("Тип: Прогресс") font UI_FONT_SEMIBOLD size 18 color UI_ACCENT_ICE
                        else:
                            text _("Тип: Обычное") font UI_FONT_SEMIBOLD size 18 color UI_TEXT_SECONDARY

                        text "•" size 18 color UI_TEXT_MUTED

                        if is_un:
                            text _("Получено") font UI_FONT_BOLD size 18 color UI_STATUS_OK
                        else:
                            text _("Заблокировано") font UI_FONT_SEMIBOLD size 18 color UI_TEXT_MUTED

                    frame:
                        style "twilight_card"
                        xfill True
                        vbox:
                            spacing 6
                            text _("Описание / Способ получения") font UI_FONT_SEMIBOLD size 17 color UI_TEXT_MUTED
                            text ach.get_display_description():
                                font UI_FONT_BODY
                                size 20
                                color UI_TEXT_PRIMARY

                    if ach.ach_type == ACH_TYPE_TRACKING:
                        vbox:
                            xfill True
                            spacing 6

                            hbox:
                                xfill True
                                text _("Текущий прогресс:") font UI_FONT_MEDIUM size 18 color UI_TEXT_SECONDARY
                                text "[ach.get_progress()] / [ach.max_progress]" font UI_FONT_BOLD size 18 color UI_ACCENT_ICE xalign 1.0

                            bar:
                                value ach.get_progress()
                                range ach.max_progress
                                xfill True
                                style "twilight_progress_bar"

                    if is_un and ach.get_unlock_time_string():
                        text _("Дата получения: [ach.get_unlock_time_string()]"):
                            font UI_FONT_MEDIUM
                            size 18
                            color UI_STATUS_OK
                            xalign 0.5

            use ui_panel_hydrangeas(tl_size=130, br_size=100)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 592
            xsize 740
            ysize 48

            textbutton _("Закрыть"):
                action Hide("achievement_detail")
                style "twilight_button_secondary"
                xsize 240
                ysize 48
                xalign 0.5
                yalign 0.5

    key "game_menu" action [Function(ui_sfx_play, "panel_close"), Hide("achievement_detail")]


# =============================================================================
# ВСПЛЫВАЮЩИЙ TOAST ПРИ ПОЛУЧЕНИИ ДОСТИЖЕНИЯ ВО ВРЕМЯ ИГРЫ
# =============================================================================
screen achievement_popup_toast(ach):
    zorder 200

    on "show" action Function(ui_sfx_play, "achievement")
    timer 4.0 action Hide("achievement_popup_toast")

    frame:
        at ach_toast_appear
        align (0.98, 0.04)
        xsize 470
        ysize 106
        padding (16, 12)
        background UI_FRAME_CARD_SEL

        hbox:
            spacing 16
            yalign 0.5

            frame:
                xysize (74, 74)
                background Solid("#091326")
                padding (0, 0)
                yalign 0.5
                add ach.get_icon_displayable() at ach_icon_thumb(74, 74)

            vbox:
                yalign 0.5
                spacing 4
                text _("ДОСТИЖЕНИЕ ПОЛУЧЕНО") font UI_FONT_BOLD size 15 color UI_STATUS_WARN
                text ach.get_display_name() font UI_FONT_SEMIBOLD size 20 color UI_TEXT_PRIMARY


# =============================================================================
# СТИЛИ КАРТОЧЕК И ФИЛЬТРОВ ДОСТИЖЕНИЙ
# =============================================================================
style ach_card_button is button:
    background UI_FRAME_CARD_IDLE
    hover_background UI_FRAME_CARD_HOVER
    xfill True
    padding (20, 14)
    yminimum 114
    hover_sound UI_SFX_CARD_HOVER
    activate_sound UI_SFX_CARD_CLICK

style ach_card_button_unlocked is ach_card_button:
    background UI_FRAME_CARD_SEL
    hover_background UI_FRAME_CARD_HOVER

style ach_filter_button is twilight_tab_btn:
    xsize 190
    ysize 44
    padding (14, 6)

style ach_filter_button_text is twilight_tab_text
