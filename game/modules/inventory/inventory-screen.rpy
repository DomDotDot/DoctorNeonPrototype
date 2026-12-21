# --- Инвентарь — Единый стиль «Сумеречная гортензия» ---

screen inventory_listener():
    key "K_m" action If(inventory_allowed, ToggleScreen("inventory_screen"), Notify(_("Инвентарь недоступен")))

screen inventory_screen():
    modal True
    on "show" action Function(ui_sfx_play, "panel_open")
    add Solid("#050b18cc")
    key "game_menu" action [Function(ui_sfx_play, "panel_close"), SetVariable("selected_item", None), Hide("inventory_screen")]

    fixed:
        align (0.5, 0.5)
        xsize 920
        ysize 740
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 920
            ysize 674

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (44, 26)

                fixed:
                    xfill True
                    yfill True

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
                                text _("Инвентарь") style "twilight_title_text" text_align 0.0
                            text _("Клавиша M — открыть / закрыть") style "twilight_hint_text" xalign 1.0 yalign 0.5

                        use ui_section_divider()

                    vpgrid:
                        ypos 74
                        cols 5
                        rows 4
                        spacing 16
                        draggable True
                        mousewheel True
                        scrollbars "vertical"
                        xalign 0.5
                        xsize 760
                        ysize 548

                        for item in inventory_list:
                            button:
                                background UI_FRAME_CARD_IDLE
                                hover_background UI_FRAME_CARD_HOVER
                                xysize (136, 118)
                                padding (10, 10)
                                hover_sound UI_SFX_CARD_HOVER
                                activate_sound UI_SFX_CARD_CLICK
                                action SetVariable("selected_item", item)
                                tooltip _(item.name)

                                add Transform(item.icon, fit="contain", xysize=(96, 96)) align (0.5, 0.5)

                        for i in range(max(0, 20 - len(inventory_list))):
                            frame:
                                background Solid("#0c1830aa")
                                xysize (136, 118)

            use ui_panel_hydrangeas(tl_size=145, br_size=110)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 692
            xsize 920
            ysize 48

            textbutton _("Закрыть (M)"):
                action [SetVariable("selected_item", None), Hide("inventory_screen")]
                style "twilight_button_secondary"
                xalign 0.5
                yalign 0.5
                xsize 220
                ysize 46

    if selected_item:
        use item_context_menu(selected_item)


screen item_context_menu(item):
    modal True
    add Solid("#050b18aa")

    button:
        yfill True
        xfill True
        background None
        action SetVariable("selected_item", None)

    fixed:
        align (0.5, 0.5)
        xsize 680
        ysize 700

        frame:
            background UI_FRAME_PANEL
            xfill True
            yfill True
            padding (40, 32)

            vbox:
                align (0.5, 0.5)
                spacing 18
                xfill True

                text _(item.name) style "twilight_title_text" size 34 xalign 0.5
                use ui_section_divider(width=460)

                frame:
                    xalign 0.5
                    xysize (440, 400)
                    background UI_FRAME_CARD_IDLE
                    padding (16, 16)
                    add Transform(item.icon, fit="contain", xysize=(408, 368)) align (0.5, 0.5)

                hbox:
                    spacing 14
                    xalign 0.5

                    textbutton _("Осмотреть"):
                        style "twilight_button"
                        xsize 190
                        ysize 50
                        action [Show("item_description", i=item), Function(track_item_inspected, item.id)]

                    if item.use_func:
                        textbutton _("Использовать"):
                            style "twilight_button_ok"
                            xsize 200
                            ysize 50
                            action Function(use_current_item)
                    else:
                        textbutton _("Использовать"):
                            style "twilight_button_secondary"
                            xsize 200
                            ysize 50
                            action [Notify(_("Это нельзя использовать здесь.")), Function(track_invalid_item_use)]

                    textbutton _("Отмена"):
                        style "twilight_button_secondary"
                        xsize 160
                        ysize 50
                        action SetVariable("selected_item", None)

        use ui_panel_hydrangeas(tl_size=130, br_size=100)


screen item_description(i):
    modal True
    add Solid("#050b18cc")

    fixed:
        align (0.5, 0.5)
        xsize 720
        ysize 460

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 720
            ysize 394

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (44, 28)

                fixed:
                    xfill True
                    yfill True

                    vbox:
                        xpos 0
                        ypos 0
                        xfill True
                        spacing 14

                        text _(i.name) style "twilight_title_text" size 32 xalign 0.5
                        use ui_section_divider()

                    viewport:
                        xpos 0
                        ypos 68
                        mousewheel True
                        scrollbars "vertical"
                        xfill True
                        ysize 270
                        text _(i.description) font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY line_spacing 5

            use ui_panel_hydrangeas(tl_size=125, br_size=95)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 412
            xsize 720
            ysize 48

            textbutton _("Понятно"):
                action Hide("item_description")
                style "twilight_button"
                xsize 220
                ysize 48
                xalign 0.5
                yalign 0.5
