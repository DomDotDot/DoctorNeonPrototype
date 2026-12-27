################################################################################
## Модуль визуализации клавиатуры и мыши — «Сумеречная гортензия»
################################################################################

screen keyboard_visual(cur_key):
    frame:
        style "controls_device_frame"
        xfill True
        ysize 546

        vbox:
            spacing 14
            xfill True

            hbox:
                xfill True
                yalign 0.5
                text _("Раскладка клавиатуры") style "twilight_section_title"
                text _("Подсвеченные клавиши функциональны") font UI_FONT_BODY size 17 color UI_TEXT_MUTED xalign 1.0 yalign 0.5

            hbox:
                spacing 14
                xfill True

                vbox:
                    spacing 4
                    xsize 820

                    hbox:
                        spacing 3
                        for kid, lbl, w, is_func in KB_ROW1:
                            if kid is None:
                                null width w
                            else:
                                use keycap_button(kid, lbl, w, 34, cur_key, is_func)

                    hbox:
                        spacing 3
                        for kid, lbl, w, is_func in KB_ROW2:
                            use keycap_button(kid, lbl, w, 36, cur_key, is_func)

                    hbox:
                        spacing 3
                        for kid, lbl, w, is_func in KB_ROW3:
                            use keycap_button(kid, lbl, w, 36, cur_key, is_func)

                    hbox:
                        spacing 3
                        for kid, lbl, w, is_func in KB_ROW4:
                            use keycap_button(kid, lbl, w, 36, cur_key, is_func)

                    hbox:
                        spacing 3
                        for kid, lbl, w, is_func in KB_ROW5:
                            use keycap_button(kid, lbl, w, 36, cur_key, is_func)

                    hbox:
                        spacing 3
                        for kid, lbl, w, is_func in KB_ROW6:
                            use keycap_button(kid, lbl, w, 38, cur_key, is_func)

                vbox:
                    spacing 5
                    xsize 146

                    text _("Навигация") font UI_FONT_SEMIBOLD size 16 color UI_TEXT_MUTED xalign 0.5

                    hbox:
                        spacing 4
                        xalign 0.5
                        use keycap_button("pgup", "PgUp", 68, 36, cur_key, True)
                        use keycap_button("pgdown", "PgDn", 68, 36, cur_key, True)

                    null height 18

                    hbox:
                        xalign 0.5
                        use keycap_button("arrows", "Up", 48, 36, cur_key, True)

                    hbox:
                        spacing 3
                        xalign 0.5
                        use keycap_button("arrows", "L", 44, 36, cur_key, True)
                        use keycap_button("arrows", "Dn", 44, 36, cur_key, True)
                        use keycap_button("arrows", "R", 44, 36, cur_key, True)

            use ui_section_divider()

            # Быстрые комбинации клавиш
            frame:
                style "twilight_inset_frame"
                xfill True
                vbox:
                    spacing 10
                    text _("Быстрые комбинации и горячие клавиши") font UI_FONT_BOLD size 18 color UI_ACCENT_ICE
                    hbox:
                        spacing 12
                        xfill True

                        frame:
                            background Solid("#112242cc")
                            xsize 228
                            padding (12, 8)
                            vbox:
                                spacing 2
                                text "F5 / F6" font UI_FONT_BOLD size 17 color UI_ACCENT_ICE
                                text _("Быстрое сохр. / загр.") font UI_FONT_BODY size 15 color UI_TEXT_SECONDARY

                        frame:
                            background Solid("#112242cc")
                            xsize 228
                            padding (12, 8)
                            vbox:
                                spacing 2
                                text "F11 / Alt+Enter" font UI_FONT_BOLD size 17 color UI_ACCENT_ICE
                                text _("Полноэкранный режим") font UI_FONT_BODY size 15 color UI_TEXT_SECONDARY

                        frame:
                            background Solid("#112242cc")
                            xsize 228
                            padding (12, 8)
                            vbox:
                                spacing 2
                                text "Space" font UI_FONT_BOLD size 17 color UI_ACCENT_ICE
                                text _("Без случайного выбора") font UI_FONT_BODY size 15 color UI_TEXT_SECONDARY

                        frame:
                            background Solid("#112242cc")
                            xsize 228
                            padding (12, 8)
                            vbox:
                                spacing 2
                                text "Tab / Ctrl" font UI_FONT_BOLD size 17 color UI_ACCENT_ICE
                                text _("Автопропуск / Ускорение") font UI_FONT_BODY size 15 color UI_TEXT_SECONDARY


screen mouse_visual(cur_key):
    frame:
        style "controls_device_frame"
        xfill True
        ysize 546

        vbox:
            spacing 8
            xfill True

            hbox:
                xfill True
                yalign 0.5
                text _("Интерактивная схема мыши") style "twilight_section_title"
                text _("Наведите на элементы мыши или плашки") font UI_FONT_BODY size 17 color UI_TEXT_MUTED xalign 1.0 yalign 0.5

            fixed:
                xsize 980
                ysize 476
                xalign 0.5

                add "gui/controls/mouse_base.png"

                if cur_key == "lmb":
                    add "gui/controls/mouse_glow_lmb.png"
                elif cur_key == "rmb":
                    add "gui/controls/mouse_glow_rmb.png"
                elif cur_key == "mmb":
                    add "gui/controls/mouse_glow_mmb.png"
                elif cur_key == "wheelup":
                    add "gui/controls/mouse_glow_wheelup.png"
                elif cur_key == "wheeldown":
                    add "gui/controls/mouse_glow_wheeldown.png"

                use controls_callout_chip("lmb", _("ЛКМ"), _("Диалог / Выбор"), 14, 84, 260, 42, cur_key)
                use controls_callout_chip("wheelup", _("Колесо ↑"), _("Откат назад"), 14, 204, 260, 42, cur_key)

                use controls_callout_chip("rmb", _("ПКМ"), _("Меню / Назад"), 706, 84, 260, 42, cur_key)
                use controls_callout_chip("mmb", _("СКМ"), _("Скрыть UI"), 706, 184, 260, 42, cur_key)
                use controls_callout_chip("wheeldown", _("Колесо ↓"), _("Вперёд"), 706, 274, 260, 42, cur_key)

                use controls_hotspot("lmb", 400, 80, 75, 120)
                use controls_hotspot("rmb", 505, 80, 75, 120)
                use controls_hotspot("wheelup", 480, 95, 20, 32)
                use controls_hotspot("mmb", 480, 127, 20, 26)
                use controls_hotspot("wheeldown", 480, 153, 20, 32)


screen keycap_button(kid, label_text, w, h, cur_key, is_functional):
    $ is_active = (cur_key == kid and is_functional)
    button:
        xsize w
        ysize h
        padding (2, 2)
        if is_functional:
            background (Solid(UI_ACCENT_ICE) if is_active else Solid("#152c54"))
            hover_background Solid("#b6e2ff")
            hover_sound UI_SFX_HOVER
            activate_sound UI_SFX_CLICK
            action [SetVariable("selected_control_key", kid), SetVariable("hovered_control_key", kid)]
            hovered SetVariable("hovered_control_key", kid)
            unhovered SetVariable("hovered_control_key", "")
            $ _key_label = __(label_text)
            text _key_label substitute False:
                align (0.5, 0.5)
                font UI_FONT_BOLD
                size (13 if len(_key_label) > 5 else 15)
                color ("#091326" if is_active else UI_ACCENT_ICE)
        else:
            background Solid("#0c172e99")
            text label_text substitute False:
                align (0.5, 0.5)
                font UI_FONT_MEDIUM
                size 13
                color "#647ea3"
