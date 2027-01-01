################################################################################
## Модуль «Книга Воспоминаний» — Главный экран Библиотеки и Интерактивной Книги
## Semitone Resonance
##
## Закладки сверху вниз (физически на разных страницах слева/справа):
##   0. Выбор глав  — Гортензия (bookmark_hydrangea.png)
##   1. Галерея CG  — Клавиши   (bookmark_piano.png)
##   2. Флешбеки    — Лаванда   (bookmark_lavender.png)
################################################################################

# ATL-анимации интерактивных элементов книги
transform book_closed_hover_tf:
    subpixel True
    on idle:
        easein 0.22 zoom 1.0 yoffset 0
    on hover:
        easeout 0.22 zoom 1.018 yoffset -5

transform book_bookmark_left_tf(active=False, depth_shift=0):
    subpixel True
    on idle:
        easein 0.18 xoffset depth_shift matrixcolor (BrightnessMatrix(0.03) if active else BrightnessMatrix(-0.10))
    on hover:
        easeout 0.18 xoffset (depth_shift - 16) matrixcolor BrightnessMatrix(0.09)

transform book_bookmark_right_tf(depth_shift=0):
    subpixel True
    xzoom -1.0
    on idle:
        easein 0.18 xoffset depth_shift matrixcolor BrightnessMatrix(-0.08)
    on hover:
        easeout 0.18 xoffset (depth_shift + 16) matrixcolor BrightnessMatrix(0.09)

transform book_closed_bookmark_tf:
    subpixel True
    xzoom -1.0
    on idle:
        easein 0.18 xoffset 0 matrixcolor BrightnessMatrix(0.0)
    on hover:
        easeout 0.18 xoffset 16 matrixcolor BrightnessMatrix(0.10)

transform book_photo_card_tf:
    subpixel True
    rotate -2.1
    on idle:
        easein 0.20 zoom 1.0
    on hover:
        easeout 0.20 zoom 1.028

transform book_cover_slide_open(dur=0.85):
    subpixel True
    xoffset -320
    easein_cubic dur xoffset 0

transform book_cover_slide_close(dur=0.50):
    subpixel True
    xoffset 0
    easein_cubic dur xoffset -320

transform book_spread_fade_in(dur=0.45):
    alpha 0.0
    pause 0.22
    easein dur alpha 1.0

transform book_content_fade_in:
    alpha 0.0
    easein 0.24 alpha 1.0


# ==============================================================================
# Вспомогательный компонент: одна интерактивная закладка
# ==============================================================================
screen book_bookmark_tab(tab_id, img_path, img_h, y_pos, side, is_active, depth_idx, tooltip_label):
    # Открытый разворот стоит на xpos 270..1650 (xsize 1380)
    # Левая страница: 332..960 (текст с 390); правая: 960..1588
    if side == "left":
        $ _right_edge_x = 374 if is_active else 360
        $ _shift = (depth_idx * 16) if not is_active else 0
        button:
            xpos _right_edge_x
            xanchor 1.0
            ypos y_pos
            background None
            hover_background None
            padding (0, 0)
            hover_sound UI_SFX_CARD_HOVER
            activate_sound None
            tooltip tooltip_label
            action Function(book_switch_tab, tab_id)
            add Transform(img_path, ysize=img_h, fit="contain") at book_bookmark_left_tf(active=is_active, depth_shift=_shift)
    else:
        $ _left_edge_x = 1560
        $ _shift = -(depth_idx * 16)
        button:
            xpos _left_edge_x
            xanchor 0.0
            ypos y_pos
            background None
            hover_background None
            padding (0, 0)
            hover_sound UI_SFX_CARD_HOVER
            activate_sound None
            tooltip tooltip_label
            action Function(book_switch_tab, tab_id)
            add Transform(img_path, ysize=img_h, fit="contain") at book_bookmark_right_tf(depth_shift=_shift)


# ==============================================================================
# Вспомогательный компонент: вклеенная скотчем фотография на правой странице
# ==============================================================================
screen book_taped_photo(tab, item):
    $ _is_open = book_item_unlocked(tab, item)
    $ _preview = book_item_preview_displayable(tab, item, w=424, h=238)

    fixed:
        xsize 520
        ysize 340
        xalign 0.5

        button:
            align (0.5, 0.5)
            background None
            hover_background None
            padding (0, 0)
            hover_sound (UI_SFX_CARD_HOVER if _is_open else None)
            activate_sound None
            action (Function(book_trigger_launch) if _is_open else Function(ui_sfx_play, "locked"))
            tooltip (_("Нажмите, чтобы открыть") if _is_open else _("Запись ещё не открыта"))

            fixed:
                xsize 460
                ysize 276
                at book_photo_card_tf

                # Мягкая бумажная тень от вклеенного фото
                frame:
                    xpos 8
                    ypos 10
                    xsize 448
                    ysize 262
                    background Solid("#2b1c1238")
                    padding (0, 0)

                # Белая винтажная фото-рамка (полароид / карточка)
                frame:
                    xpos 0
                    ypos 0
                    xsize 448
                    ysize 262
                    background Solid("#f6efe1")
                    padding (12, 12)

                    if _is_open and _preview is not None:
                        add _preview align (0.5, 0.5)
                    else:
                        frame:
                            xsize 424
                            ysize 238
                            background Solid("#d7c8b2")
                            align (0.5, 0.5)
                            vbox:
                                align (0.5, 0.5)
                                spacing 10
                                add "gui/icons/ic_lock.png" at ui_icon_tf(42, "#6b523e")
                                text _("Запись скрыта"):
                                    font BOOK_FONT_ITALIC
                                    size 24
                                    color BOOK_INK_MID
                                    xalign 0.5

                    # Деликатная внутренняя кромка фото
                    frame:
                        xsize 424
                        ysize 238
                        align (0.5, 0.5)
                        background None
                        padding (0, 0)

                # Две полупрозрачные полоски состаренного скотча (duct tape) по углам
                add "gui/book/duct_tape_1.avif":
                    xpos -22
                    ypos 8
                    rotate -32
                    alpha 0.90

                add "gui/book/duct_tape_2.avif":
                    xpos 330
                    ypos 216
                    rotate -28
                    alpha 0.88


# ==============================================================================
# Главный экран: Библиотека и Интерактивная Книга Воспоминаний
# ==============================================================================
screen book_recollection_hub(initial_tab=None, skip_closed=False):
    tag menu
    modal True
    zorder 25

    use book_recollection_view(initial_tab=initial_tab, skip_closed=skip_closed)


screen book_recollection_view(initial_tab=None, skip_closed=False):
    default _book_boot = book_prepare_for_show(initial_tab=initial_tab, skip_closed=skip_closed)
    on "show" action Function(book_enter_audio)
    on "replace" action Function(book_on_enter_screen, initial_tab=initial_tab, skip_closed=skip_closed)

    $ _phase = _book_runtime["phase"]
    $ _tab = _book_runtime["tab"]
    $ _tab_idx = BOOK_TABS.index(_tab) if _tab in BOOK_TABS else 0
    $ _gpu = not getattr(persistent, "disable_gpu_animations", False)

    $ _items = book_get_items(_tab)
    $ _per_page = BOOK_ITEMS_PER_PAGE.get(_tab, 10)
    $ _max_page = book_get_max_page(_tab)
    $ _cur_page = max(0, min(_max_page, int(_book_runtime["pages"].get(_tab, 0))))
    $ _start_i = _cur_page * _per_page
    $ _end_i = min(len(_items), _start_i + _per_page)
    $ _sel_idx = int(_book_runtime["selected"].get(_tab, 0))
    $ _sel_item = _items[_sel_idx] if (0 <= _sel_idx < len(_items)) else None
    $ _unlocked_cnt, _total_cnt = book_count_unlocked(_tab)

    # Таймеры фаз анимаций
    if _phase == "opening":
        timer (0.85 if _gpu else 0.22) action Function(book_finish_opening)
    elif _phase == "turning":
        timer 0.24 action Function(book_apply_pending_turn)
        timer 0.52 action Function(book_finish_turning)
    elif _phase == "closing":
        timer (0.50 if _gpu else 0.18) action Function(book_finish_closing)
    elif _phase == "zooming":
        timer (0.78 if _gpu else 0.32) action Function(book_execute_pending_launch)

    # Горячие клавиши
    key "game_menu" action Function(book_request_close)
    if _phase == "open":
        key "K_q" action Function(book_turn_page, -1)
        key "q" action Function(book_turn_page, -1)
        key "Q" action Function(book_turn_page, -1)
        key "й" action Function(book_turn_page, -1)
        key "Й" action Function(book_turn_page, -1)
        key "K_e" action Function(book_turn_page, 1)
        key "e" action Function(book_turn_page, 1)
        key "E" action Function(book_turn_page, 1)
        key "у" action Function(book_turn_page, 1)
        key "У" action Function(book_turn_page, 1)
        key "mousedown_4" action Function(book_turn_page, -1)
        key "mousedown_5" action Function(book_turn_page, 1)

    # Чёрная подложка для идеального dissolve в чёрный при зуме
    add Solid("#000000")

    # ==========================================================================
    # ОСНОВНАЯ СЦЕНА (оборачивается GPU-шейдером зума+блюра в фазе "zooming")
    # ==========================================================================
    fixed:
        xpos 0
        ypos 0
        xsize config.screen_width
        ysize config.screen_height
        at (book_focus_blur_tf(zoom_epoch=_book_runtime["phase_epoch"], duration=0.78, focus=(0.669, 0.355)) if (_phase == "zooming" and _gpu) else (book_focus_fallback_tf(duration=0.32) if _phase == "zooming" else None))

        # 1. Фон библиотеки + живая GPU-атмосфера (пылинки, свет лампы, виньетка)
        add "gui/book/library_bg.avif":
            xsize config.screen_width
            ysize config.screen_height
            fit "cover"

        add LibraryAtmosphereDisplayable():
            xsize config.screen_width
            ysize config.screen_height

        # ======================================================================
        # ФАЗА A: ЗАКРЫТАЯ КНИГА НА СТОЛЕ (ждёт клика по обложке или закладкам)
        # ======================================================================
        if _phase == "closed":
            fixed:
                xpos 0
                ypos 0
                xsize 1920
                ysize 1080

                # Мягкая тень под закрытой книгой на столе
                frame:
                    xpos 602
                    ypos 106
                    xsize 714
                    ysize 872
                    background Solid("#09040c88")
                    padding (0, 0)

                # Три интерактивные закладки, выглядывающие СПРАВА из обреза закрытой книги
                button:
                    xpos 1140
                    xanchor 0.0
                    ypos 214
                    background None
                    hover_background None
                    padding (0, 0)
                    hover_sound UI_SFX_CARD_HOVER
                    tooltip _("Открыть на «Выбор глав»")
                    action Function(book_open_from_closed, "chapters")
                    add Transform("gui/book/bookmark_hydrangea.avif", ysize=84, fit="contain") at book_closed_bookmark_tf

                button:
                    xpos 1190
                    xanchor 0.0
                    ypos 418
                    background None
                    hover_background None
                    padding (0, 0)
                    hover_sound UI_SFX_CARD_HOVER
                    tooltip _("Открыть на «Галерея CG»")
                    action Function(book_open_from_closed, "gallery")
                    add Transform("gui/book/bookmark_piano.avif", ysize=74, fit="contain") at book_closed_bookmark_tf

                button:
                    xpos 1140
                    xanchor 0.0
                    ypos 610
                    background None
                    hover_background None
                    padding (0, 0)
                    hover_sound UI_SFX_CARD_HOVER
                    tooltip _("Открыть на «Флешбеки»")
                    action Function(book_open_from_closed, "flashbacks")
                    add Transform("gui/book/bookmark_lavender.avif", ysize=76, fit="contain") at book_closed_bookmark_tf

                # Интерактивная закрытая книга (корешок + обрез страниц + кожаная обложка с лавандой)
                button:
                    xpos 592
                    ypos 94
                    xsize 726
                    ysize 854
                    background None
                    hover_background None
                    padding (0, 0)
                    hover_sound UI_SFX_CARD_HOVER
                    activate_sound None
                    tooltip _("Нажмите, чтобы открыть книгу")
                    action Function(book_open_from_closed, None)

                    fixed:
                        xsize 726
                        ysize 854
                        at book_closed_hover_tf

                        # Обрез стопки страниц справа
                        add Transform("gui/book/page_edges_stack.avif", xzoom=-1.0, xysize=(36, 822)):
                            xpos 680
                            ypos 16

                        # Кожаный корешок слева
                        add "gui/book/book_spine.avif":
                            xpos 0
                            ypos 0
                            xsize 56
                            ysize 854

                        # Лицевая фиолетовая обложка с лавандой и золотыми уголками
                        add "gui/book/cover_leather_front.avif":
                            xpos 48
                            ypos 0
                            xsize 640
                            ysize 854

                # Нижняя подсказка под книгой
                hbox:
                    xpos 270
                    ypos 988
                    xsize 1380
                    ysize 48

                    text _("Нажмите на книгу или закладку, чтобы открыть  •  ESC — Главное меню"):
                        font BOOK_FONT_SEMIBOLD
                        size 22
                        color "#f3e6cf"
                        outlines [ (2, "#120a08e6", 0, 1) ]
                        yalign 0.5

                    textbutton _("Назад"):
                        action Function(book_request_close)
                        style "twilight_button_secondary"
                        xsize 190
                        ysize 44
                        xalign 1.0
                        yalign 0.5

        # ======================================================================
        # ФАЗА B: GPU 3D-РАСКРЫТИЕ ИЛИ ЗАКРЫТИЕ ОБЛОЖКИ
        # ======================================================================
        elif _phase in ("opening", "closing"):
            $ _is_closing = (_phase == "closing")
            $ _dur = 0.50 if _is_closing else 0.85

            fixed:
                xpos 270
                ypos 84
                xsize 1380
                ysize 880
                at (book_cover_slide_close(_dur) if _is_closing else book_cover_slide_open(_dur))

                # Подложка открытого разворота (правая половина видна сразу под поднимающейся обложкой)
                frame:
                    xpos 690
                    ypos 0
                    xsize 690
                    ysize 880
                    background None
                    padding (0, 0)
                    add Crop((690, 0, 690, 880), "gui/book/cover_leather_inner.avif")

                # Правый обрез страниц и правая пергаментная страница (обнажаются из-под обложки)
                add Transform("gui/book/page_edges_stack.avif", xzoom=-1.0, xysize=(34, 816)):
                    xpos 1314
                    ypos 32
                add BookPaperSurfaceDisplayable(side=1, xsize=628, ysize=816):
                    xpos 690
                    ypos 32

                # Левая половина кожаной обложки проявляется во второй половине раскрытия
                if not _is_closing:
                    add Crop((0, 0, 690, 880), "gui/book/cover_leather_inner.avif") at book_spread_fade_in(0.35)

                # Сама 3D-вращающаяся кожаная обложка (GPU-шейдер custom.book_cover_3d)
                add BookCover3DDisplayable(
                    duration=_dur,
                    reverse=_is_closing,
                    epoch=_book_runtime["phase_epoch"],
                    xsize=1380,
                    ysize=880
                ):
                    xpos 0
                    ypos 0

            # Клик во время открытия позволяет не ждать и сразу открыть разворот
            if not _is_closing:
                button:
                    xfill True
                    yfill True
                    background None
                    action Function(book_finish_opening)

        # ======================================================================
        # ФАЗА C: ОТКРЫТАЯ КНИГА (+ GPU ПЕРЕЛИСТЫВАНИЕ И ЗУМ+БЛЮР)
        # ======================================================================
        else:
            # Тень под открытым разворотом
            frame:
                xpos 282
                ypos 98
                xsize 1356
                ysize 866
                background Solid("#09040c80")
                padding (0, 0)

            # 1. Кожаный форзац с латунными уголками
            add "gui/book/cover_leather_inner.avif":
                xpos 270
                ypos 84
                xsize 1380
                ysize 880

            # 2. НЕАКТИВНЫЕ закладки — физически зажаты между обложкой и страницами!
            #    Слева — пройденные (i < _tab_idx), справа — следующие (i > _tab_idx)
            if _tab_idx > 0:
                use book_bookmark_tab("chapters", "gui/book/bookmark_hydrangea.avif", 84, 210, "left", False, _tab_idx, _("Выбор глав"))
            if _tab_idx > 1:
                use book_bookmark_tab("gallery", "gui/book/bookmark_piano.avif", 72, 405, "left", False, _tab_idx - 1, _("Галерея CG"))

            if _tab_idx < 1:
                use book_bookmark_tab("gallery", "gui/book/bookmark_piano.avif", 72, 405, "right", False, 1 - _tab_idx, _("Галерея CG"))
            if _tab_idx < 2:
                use book_bookmark_tab("flashbacks", "gui/book/bookmark_lavender.avif", 76, 595, "right", False, 2 - _tab_idx, _("Флешбеки"))

            # 3. Стопки обрезов страниц слева и справа
            add Transform("gui/book/page_edges_stack.avif", xysize=(34, 816)):
                xpos 302
                ypos 116
            add Transform("gui/book/page_edges_stack.avif", xzoom=-1.0, xysize=(34, 816)):
                xpos 1584
                ypos 116

            # 4. Обе пергаментные страницы (GLSL normal map + тень корешка + рваный край)
            add BookPaperSurfaceDisplayable(side=0, xsize=628, ysize=816):
                xpos 332
                ypos 116
            add BookPaperSurfaceDisplayable(side=1, xsize=628, ysize=816):
                xpos 960
                ypos 116

            # 5. АКТИВНАЯ закладка — лежит поверх кромки левого раскрытого листа!
            if _tab_idx == 0:
                use book_bookmark_tab("chapters", "gui/book/bookmark_hydrangea.avif", 84, 210, "left", True, 0, _("Выбор глав"))
            elif _tab_idx == 1:
                use book_bookmark_tab("gallery", "gui/book/bookmark_piano.avif", 72, 405, "left", True, 0, _("Галерея CG"))
            else:
                use book_bookmark_tab("flashbacks", "gui/book/bookmark_lavender.avif", 76, 595, "left", True, 0, _("Флешбеки"))

            # ==================================================================
            # 6. КОНТЕНТ ЛЕВОЙ СТРАНИЦЫ (Книжное оглавление по именам)
            # ==================================================================
            fixed:
                xpos 390
                ypos 156
                xsize 524
                ysize 736

                # Шапка раздела на левой странице
                vbox:
                    xpos 0
                    ypos 0
                    xfill True
                    spacing 6

                    hbox:
                        xfill True
                        yalign 0.5
                        if _tab == "chapters":
                            text _("Оглавление Глав") font BOOK_FONT_BOLD size 38 color BOOK_INK_DARK
                        elif _tab == "gallery":
                            text _("Галерея CG") font BOOK_FONT_BOLD size 38 color BOOK_INK_DARK
                        else:
                            text _("Флешбеки") font BOOK_FONT_BOLD size 38 color BOOK_INK_DARK

                        text _("{0} / {1}").format(_unlocked_cnt, _total_cnt):
                            font BOOK_FONT_ITALIC
                            size 22
                            color BOOK_INK_MID
                            xalign 1.0
                            yalign 0.7

                    # Тонкая чернильная черта
                    frame:
                        background Solid(BOOK_INK_LINE)
                        xfill True
                        ysize 2
                        padding (0, 0)

                # Нумерованный список записей текущей страницы
                vbox:
                    xpos 0
                    ypos 78
                    xfill True
                    spacing (4 if _tab == "chapters" else 8)

                    for _idx in range(_start_i, _end_i):
                        $ _it = _items[_idx]
                        $ _is_sel = (_idx == _sel_idx)
                        $ _is_un = book_item_unlocked(_tab, _it)
                        $ _lbl = book_item_list_label(_tab, _idx, _it)

                        button:
                            xfill True
                            ysize (46 if _tab == "chapters" else 52)
                            padding (14, 4)
                            background (Solid("#5b3a7c24") if _is_sel else None)
                            hover_background Solid("#5b3a7c18")
                            hover_sound UI_SFX_QUICK_HOVER
                            activate_sound None
                            action Function(book_select_item, _idx)

                            hbox:
                                xfill True
                                yalign 0.5
                                spacing 10

                                # Маленькая чернильная пометка выбранной строки на полях
                                text ("❧" if _is_sel else " "):
                                    font BOOK_FONT_BOLD
                                    size 20
                                    color BOOK_INK_ACCENT
                                    xsize 20
                                    yalign 0.5

                                text _lbl:
                                    font (BOOK_FONT_BOLD if _is_sel else (BOOK_FONT_SEMIBOLD if _is_un else BOOK_FONT_ITALIC))
                                    size (23 if _tab == "chapters" else 24)
                                    color (BOOK_INK_ACCENT if _is_sel else (BOOK_INK_DARK if _is_un else BOOK_INK_MUTED))
                                    hover_color (BOOK_INK_HOVER if _is_un else BOOK_INK_MUTED)
                                    yalign 0.5
                                    layout "nobreak"
                                    xmaximum 430

                                if _tab == "gallery" and _is_un:
                                    text _it.get_count_text():
                                        font BOOK_FONT_ITALIC
                                        size 19
                                        color (BOOK_INK_ACCENT if _is_sel else BOOK_INK_MID)
                                        xalign 1.0
                                        yalign 0.5

                # Нижняя книжная пагинация (если в разделе больше 1 страницы)
                if _max_page > 0:
                    hbox:
                        xpos 0
                        ypos 686
                        xfill True
                        ysize 44

                        button:
                            style "empty"
                            padding (12, 4)
                            sensitive (_cur_page > 0)
                            hover_sound UI_SFX_QUICK_HOVER
                            activate_sound None
                            action Function(book_turn_page, -1)
                            text _("← Назад"):
                                font BOOK_FONT_SEMIBOLD
                                size 22
                                color (BOOK_INK_DARK if _cur_page > 0 else BOOK_INK_MUTED)
                                hover_color BOOK_INK_HOVER
                                yalign 0.5

                        text _("Стр. {0} из {1}").format(_cur_page + 1, _max_page + 1):
                            font BOOK_FONT_ITALIC
                            size 21
                            color BOOK_INK_MID
                            xalign 0.5
                            yalign 0.5

                        button:
                            style "empty"
                            padding (12, 4)
                            sensitive (_cur_page < _max_page)
                            hover_sound UI_SFX_QUICK_HOVER
                            activate_sound None
                            action Function(book_turn_page, 1)
                            xalign 1.0
                            text _("Далее →"):
                                font BOOK_FONT_SEMIBOLD
                                size 22
                                color (BOOK_INK_DARK if _cur_page < _max_page else BOOK_INK_MUTED)
                                hover_color BOOK_INK_HOVER
                                yalign 0.5
                else:
                    text "— I —":
                        substitute False
                        font BOOK_FONT_ITALIC
                        size 20
                        color BOOK_INK_MUTED
                        xalign 0.5
                        ypos 694

            # ==================================================================
            # 7. КОНТЕНТ ПРАВОЙ СТРАНИЦЫ (Вклеенное фото на скотче + подпись от руки)
            # ==================================================================
            fixed:
                xpos 996
                ypos 156
                xsize 544
                ysize 736

                if _sel_item is not None:
                    $ _sel_unlocked = book_item_unlocked(_tab, _sel_item)

                    # Фотография на скотче (центр фото ~ (1284, 384) -> focus (0.669, 0.355))
                    fixed:
                        xpos 12
                        ypos 28
                        xsize 520
                        ysize 340
                        use book_taped_photo(_tab, _sel_item)

                    # Рукописное название под фотографией (Caveat Bold, как chapterNAME на референсе)
                    vbox:
                        xpos 16
                        ypos 382
                        xsize 512
                        spacing 10

                        text book_item_title(_tab, _sel_item):
                            font BOOK_FONT_HAND_BOLD
                            size 44
                            color (BOOK_INK_DARK if _sel_unlocked else BOOK_INK_MUTED)
                            text_align 0.5
                            xalign 0.5
                            xmaximum 492
                            line_spacing -4

                        frame:
                            background Solid(BOOK_INK_LINE)
                            xsize 320
                            ysize 1
                            xalign 0.5
                            padding (0, 0)

                        text book_item_subtitle(_tab, _sel_item):
                            font BOOK_FONT_ITALIC
                            size 24
                            color BOOK_INK_MID
                            text_align 0.5
                            xalign 0.5
                            xmaximum 492
                            layout "subtitle"

                    # Чернильная кнопка входа в нижней части правой страницы
                    if _sel_unlocked:
                        $ _btn_caption = _("Открыть главу") if _tab == "chapters" else (_("Рассмотреть иллюстрацию") if _tab == "gallery" else _("Пережить воспоминание"))
                        button:
                            xpos 102
                            ypos 606
                            xsize 340
                            ysize 54
                            background Solid("#4c2c721c")
                            hover_background Solid("#4c2c7236")
                            padding (18, 8)
                            hover_sound UI_SFX_HOVER
                            activate_sound None
                            action Function(book_trigger_launch)

                            fixed:
                                xfill True
                                yfill True

                                # Двойная тонкая книжная рамка
                                frame:
                                    xfill True
                                    ysize 2
                                    ypos 0
                                    background Solid("#5a3b7a88")
                                frame:
                                    xfill True
                                    ysize 2
                                    yalign 1.0
                                    background Solid("#5a3b7a88")

                                text _btn_caption:
                                    font BOOK_FONT_BOLD
                                    size 24
                                    color BOOK_INK_ACCENT
                                    hover_color BOOK_INK_DARK
                                    align (0.5, 0.5)
                    else:
                        text _("Страница ещё не написана"):
                            font BOOK_FONT_ITALIC
                            size 22
                            color BOOK_INK_MUTED
                            xalign 0.5
                            ypos 620

                # Декоративный номер правой страницы
                text ("— {0} —".format(_cur_page * 2 + 2)):
                    substitute False
                    font BOOK_FONT_ITALIC
                    size 20
                    color BOOK_INK_MUTED
                    xalign 0.5
                    ypos 694

            # 8. GPU-анимация 3D-перелистывания листа поверх разворота
            if _phase == "turning":
                add BookPageTurnDisplayable(
                    duration=0.52,
                    direction=_book_runtime["turn_dir"],
                    epoch=_book_runtime["phase_epoch"],
                    xsize=1276,
                    ysize=816
                ):
                    xpos 322
                    ypos 116

            # 9. Деликатная строка управления под книгой
            hbox:
                xpos 270
                ypos 988
                xsize 1380
                ysize 48

                $ _hint_line = _("Закладки — смена раздела  •  Колёсико / Q-E — страницы  •  ESC — Закрыть книгу") if _max_page > 0 else _("Закладки — смена раздела  •  Нажмите на фото для входа  •  ESC — Закрыть книгу")
                text _hint_line:
                    font BOOK_FONT_SEMIBOLD
                    size 22
                    color "#f3e6cf"
                    outlines [ (2, "#120a08e6", 0, 1) ]
                    yalign 0.5

                textbutton _("Закрыть книгу"):
                    action Function(book_request_close)
                    style "twilight_button_secondary"
                    xsize 220
                    ysize 44
                    xalign 1.0
                    yalign 0.5

    use global_tooltip_display
