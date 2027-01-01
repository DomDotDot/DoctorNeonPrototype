################################################################################
## Экраны сохранений и загрузки (Save & Load Screens)
## Semitone Resonance — Единый стиль «Сумеречная гортензия»
################################################################################

init offset = 2

screen save(return_screen=None):
    tag menu
    use save_load_screen("save", return_screen=return_screen)

screen load(return_screen=None):
    tag menu
    use save_load_screen("load", return_screen=return_screen)


screen save_load_screen(mode="load", return_screen=None):

    $ _back_action = ShowMenu(return_screen) if return_screen else Return()

    on "show" action Function(ui_sfx_play, "panel_open")
    use ui_menu_backdrop(dim_alpha=0.64)

    # Горячие клавиши навигации по страницам (англ. и рус. раскладка)
    key "save_page_prev" action FilePagePrevious(max=9, wrap=False, auto=True, quick=True)
    key "save_page_next" action FilePageNext(max=9, wrap=False, auto=True, quick=True)
    key "K_q" action FilePagePrevious(max=9, wrap=False, auto=True, quick=True)
    key "q" action FilePagePrevious(max=9, wrap=False, auto=True, quick=True)
    key "Q" action FilePagePrevious(max=9, wrap=False, auto=True, quick=True)
    key "й" action FilePagePrevious(max=9, wrap=False, auto=True, quick=True)
    key "Й" action FilePagePrevious(max=9, wrap=False, auto=True, quick=True)
    key "K_e" action FilePageNext(max=9, wrap=False, auto=True, quick=True)
    key "e" action FilePageNext(max=9, wrap=False, auto=True, quick=True)
    key "E" action FilePageNext(max=9, wrap=False, auto=True, quick=True)
    key "у" action FilePageNext(max=9, wrap=False, auto=True, quick=True)
    key "У" action FilePageNext(max=9, wrap=False, auto=True, quick=True)
    key "game_menu" action [Function(ui_sfx_play, "panel_close"), _back_action]

    use global_tooltip_display

    fixed:
        align (0.5, 0.5)
        xsize 1400
        ysize 920
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 1400
            ysize 854

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (42, 26)

                fixed:
                    xfill True
                    yfill True

                    # Шапка: Режимы (со сдвигом от гортензии) и Навигация страниц
                    vbox:
                        xpos 0
                        ypos 0
                        xfill True
                        spacing 14

                        hbox:
                            xfill True
                            yalign 0.5

                            # Переключатель «Сохранение / Загрузка» (правее угловой гортензии)
                            frame:
                                background None
                                padding (52, 0, 0, 0)
                                yalign 0.5
                                hbox:
                                    spacing 10
                                    yalign 0.5

                                    use ui_tab_icon_btn(
                                        "gui/icons/ic_save.png",
                                        _("Сохранение"),
                                        (mode == "save"),
                                        ShowMenu("save", return_screen=return_screen),
                                        tooltip_text=(_("Режим сохранения прогресса") if not main_menu else _("Сохранение доступно только во время игры")),
                                        btn_width=200,
                                        is_sensitive=(not main_menu)
                                    )

                                    use ui_tab_icon_btn(
                                        "gui/icons/ic_folder.png",
                                        _("Загрузка"),
                                        (mode == "load"),
                                        ShowMenu("load", return_screen=return_screen),
                                        tooltip_text=_("Режим загрузки сохранённой игры"),
                                        btn_width=190
                                    )

                            # Полоса страниц: [ Q ] [ Авто ] [ Быстрые ] [ 1..9 ] [ E ]
                            hbox:
                                xalign 1.0
                                yalign 0.5
                                spacing 6

                                button:
                                    style "saveload_page_arrow_btn"
                                    action FilePagePrevious(max=9, wrap=False, auto=True, quick=True)
                                    tooltip _("Предыдущая страница (Q)")
                                    hbox:
                                        align (0.5, 0.5)
                                        spacing 4
                                        add "gui/icons/ic_left.png" at ui_icon_tf(16, UI_ACCENT_ICE)
                                        text "Q" style "saveload_page_arrow_text"

                                if config.has_autosave:
                                    button:
                                        style "saveload_page_special_btn"
                                        action FilePage("auto")
                                        tooltip _("Автоматические сохранения")
                                        text _("Авто") style "saveload_page_btn_text"

                                if config.has_quicksave:
                                    button:
                                        style "saveload_page_special_btn"
                                        action FilePage("quick")
                                        tooltip _("Быстрые сохранения")
                                        text _("Быстрые") style "saveload_page_btn_text"

                                for page in range(1, 10):
                                    button:
                                        style "saveload_page_num_btn"
                                        action FilePage(page)
                                        tooltip (__("Страница {}").format(page))
                                        text "[page]" style "saveload_page_btn_text"

                                button:
                                    style "saveload_page_arrow_btn"
                                    action FilePageNext(max=9, wrap=False, auto=True, quick=True)
                                    tooltip _("Следующая страница (E)")
                                    hbox:
                                        align (0.5, 0.5)
                                        spacing 4
                                        text "E" style "saveload_page_arrow_text"
                                        add "gui/icons/ic_right.png" at ui_icon_tf(16, UI_ACCENT_ICE)

                        use ui_section_divider()

                    # Средняя зона: сетка слотов 3 × 2
                    fixed:
                        xpos 0
                        ypos 76
                        xfill True
                        ysize 726

                        vbox:
                            align (0.5, 0.5)
                            spacing 14
                            xfill True

                            if mode == "save" and FileCurrentPage() == "auto":
                                frame:
                                    style "saveload_readonly_banner"
                                    hbox:
                                        spacing 10
                                        xalign 0.5
                                        yalign 0.5
                                        add "gui/icons/ic_lock.png" at ui_icon_tf(20, UI_ACCENT_ICE)
                                        text _("Автосохранения перезаписываются игрой. Выберите страницу 1–9 или «Быстрые» для записи."):
                                            font UI_FONT_MEDIUM
                                            size 18
                                            color UI_ACCENT_ICE
                                            yalign 0.5

                            grid 3 2:
                                spacing 20
                                xalign 0.5

                                for i in range(6):
                                    $ slot = i + 1
                                    use save_slot_card(slot, mode)

            use ui_panel_hydrangeas(tl_size=135, br_size=110)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 872
            xsize 1400
            ysize 48

            text _("ESC — Выйти  •  Q / E — Страницы  •  DEL — Удалить слот"):
                style "twilight_footer_hint_text"
                yalign 0.5

            hbox:
                xalign 1.0
                yalign 0.5
                spacing 12

                if config.has_sync:
                    if mode == "save":
                        textbutton _("Выгрузить Sync"):
                            action UploadSync()
                            style "twilight_mini_btn"
                            text_style "twilight_mini_btn_text"
                            yalign 0.5
                    else:
                        textbutton _("Скачать Sync"):
                            action DownloadSync()
                            style "twilight_mini_btn"
                            text_style "twilight_mini_btn_text"
                            yalign 0.5

                textbutton _("Назад"):
                    action _back_action
                    style "twilight_button_secondary"
                    xsize 190
                    ysize 44
                    yalign 0.5


## Карточка одного слота сохранения ############################################

screen save_slot_card(slot, mode):
    $ is_loadable = FileLoadable(slot)
    $ is_auto_page = (FileCurrentPage() == "auto")
    $ can_save_here = (mode == "save" and not main_menu and not is_auto_page)

    fixed:
        xsize 418
        ysize 304

        button:
            style "saveload_card_btn"
            xfill True
            yfill True
            activate_sound ((UI_SFX_SAVE if can_save_here else UI_SFX_LOCKED) if mode == "save" else (UI_SFX_LOAD if is_loadable else UI_SFX_LOCKED))
            action (FileLoad(slot) if mode == "load" else FileSave(slot))

            key "save_delete" action FileDelete(slot)

            vbox:
                spacing 8
                xfill True
                yfill True

                # Верхняя строка: номер слота
                hbox:
                    xfill True
                    ysize 24
                    yalign 0.5

                    text get_save_slot_title(slot):
                        style "saveload_slot_badge_text"
                        yalign 0.5

                # Превью скриншота (16:9) или пустой слот
                frame:
                    style "saveload_thumb_frame"
                    xsize 386
                    ysize 194
                    xalign 0.5

                    if is_loadable:
                        add FileScreenshot(slot):
                            size (386, 194)
                            align (0.5, 0.5)
                    else:
                        vbox:
                            align (0.5, 0.5)
                            spacing 6

                            text (_("Свободный слот") if can_save_here else _("Пустой слот")):
                                style "saveload_empty_title_text"

                            if can_save_here:
                                text _("Нажмите, чтобы сохранить"):
                                    style "saveload_empty_sub_text"

                # Подвал карточки: название главы и дата/время
                vbox:
                    spacing 2
                    xfill True

                    if is_loadable:
                        text format_save_slot_chapter(FileSaveName(slot)):
                            style "saveload_chapter_text"

                        text FileTime(slot, format=_("{#file_time}%d.%m.%Y в %H:%M"), empty=""):
                            style "saveload_time_text"
                    else:
                        text (_("Доступно для записи") if can_save_here else _("Нет данных")):
                            style "saveload_chapter_empty_text"

                        text "—":
                            style "saveload_time_text"

        # Кнопка удаления слота
        if is_loadable:
            button:
                style "saveload_delete_btn"
                action FileDelete(slot)
                tooltip _("Удалить сохранение (Delete)")
                add "gui/icons/ic_trash.png" at ui_icon_interactive(18, idle_tint="#b8cde8", hover_tint="#ffffff")


################################################################################
## Стили Save & Load («Сумеречная гортензия»)
################################################################################

style saveload_page_arrow_btn is twilight_mini_btn:
    xsize 60
    ysize 44
    padding (6, 4)

style saveload_page_arrow_text is text:
    font UI_FONT_BOLD
    size 17
    color UI_ACCENT_ICE
    hover_color "#ffffff"
    insensitive_color UI_TEXT_DISABLED
    yalign 0.5

style saveload_page_special_btn is twilight_tab_btn:
    ysize 44
    xminimum 96
    padding (14, 4)

style saveload_page_num_btn is twilight_tab_btn:
    xsize 44
    ysize 44
    padding (4, 4)

style saveload_page_btn_text is text:
    font UI_FONT_SEMIBOLD
    size 18
    color UI_TEXT_SECONDARY
    hover_color "#ffffff"
    selected_color "#ffffff"
    align (0.5, 0.5)

style saveload_readonly_banner is frame:
    xfill True
    ysize 40
    background Solid(UI_STATUS_INFO_BG)
    padding (16, 6)

style saveload_card_btn is button:
    background UI_FRAME_CARD_IDLE
    hover_background UI_FRAME_CARD_HOVER
    insensitive_background UI_FRAME_BTN_INSENS
    padding (16, 12)
    hover_sound UI_SFX_CARD_HOVER
    activate_sound UI_SFX_CARD_CLICK

style saveload_slot_badge_text is text:
    font UI_FONT_BOLD
    size 18
    color UI_ACCENT_ICE

style saveload_thumb_frame is frame:
    background Solid("#071022")
    padding (0, 0)

style saveload_empty_title_text is text:
    font UI_FONT_SEMIBOLD
    size 20
    color UI_TEXT_MUTED
    xalign 0.5
    text_align 0.5

style saveload_empty_sub_text is text:
    font UI_FONT_BODY
    size 18
    color UI_ACCENT_ICE
    xalign 0.5
    text_align 0.5

style saveload_chapter_text is text:
    font UI_FONT_SEMIBOLD
    size 19
    color UI_TEXT_PRIMARY
    xmaximum 386

style saveload_chapter_empty_text is text:
    font UI_FONT_BODY
    size 18
    color UI_TEXT_MUTED

style saveload_time_text is text:
    font UI_FONT_BODY
    size 17
    color UI_TEXT_SECONDARY

style saveload_delete_btn is button:
    xpos 0.965
    ypos 0.032
    xanchor 1.0
    yanchor 0.0
    xsize 32
    ysize 30
    background Solid("#102143dd")
    hover_background Solid("#832341ee")
    padding (0, 0)
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_DANGER
