################################################################################
## Модуль визуализации геймпада — «Сумеречная гортензия»
################################################################################

screen gamepad_visual(cur_key):
    frame:
        style "controls_device_frame"
        xfill True
        ysize 546

        vbox:
            spacing 6
            xfill True

            hbox:
                xfill True
                yalign 0.5
                text _("Интерактивная схема геймпада") style "twilight_section_title"
                if GamepadExists():
                    text _("Геймпад подключён и готов") font UI_FONT_SEMIBOLD size 17 color UI_STATUS_OK xalign 1.0 yalign 0.5
                else:
                    text _("Геймпад не обнаружен (Xbox, PlayStation, Switch)") font UI_FONT_BODY size 17 color UI_TEXT_MUTED xalign 1.0 yalign 0.5

            fixed:
                xsize 980
                ysize 476
                xalign 0.5

                add "gui/controls/gamepad_base.png"

                if cur_key == "gp_lt":
                    add "gui/controls/gp_glow_lt.png"
                elif cur_key == "gp_rt":
                    add "gui/controls/gp_glow_rt.png"
                elif cur_key == "gp_lb":
                    add "gui/controls/gp_glow_lb.png"
                elif cur_key == "gp_rb":
                    add "gui/controls/gp_glow_rb.png"
                elif cur_key == "gp_dpad":
                    add "gui/controls/gp_glow_dpad.png"
                elif cur_key == "gp_lstick":
                    add "gui/controls/gp_glow_lstick.png"
                elif cur_key == "gp_rstick":
                    add "gui/controls/gp_glow_rstick.png"
                elif cur_key == "gp_back":
                    add "gui/controls/gp_glow_back.png"
                elif cur_key == "gp_start":
                    add "gui/controls/gp_glow_start.png"
                elif cur_key == "gp_a":
                    add "gui/controls/gp_glow_a.png"
                elif cur_key == "gp_b":
                    add "gui/controls/gp_glow_b.png"
                elif cur_key == "gp_x":
                    add "gui/controls/gp_glow_x.png"
                elif cur_key == "gp_y":
                    add "gui/controls/gp_glow_y.png"

                # Левая сторона
                use controls_callout_chip("gp_lt", "LT / L2", _("Откат назад"), 6, 20, 232, 38, cur_key)
                use controls_callout_chip("gp_lb", "LB / L1", _("Откат назад"), 6, 76, 232, 38, cur_key)
                use controls_callout_chip("gp_back", "Back", _("Гид / Система"), 6, 128, 232, 36, cur_key)
                use controls_callout_chip("gp_dpad", "D-Pad", _("Навигация"), 6, 174, 232, 38, cur_key)
                use controls_callout_chip("gp_lstick", "L-Stick", _("Курсор / Выбор"), 6, 286, 232, 38, cur_key)

                # Правая сторона
                use controls_callout_chip("gp_rt", "RT / R2", _("Листание"), 742, 20, 232, 36, cur_key)
                use controls_callout_chip("gp_rb", "RB / R1", _("Вперёд"), 742, 74, 232, 36, cur_key)
                use controls_callout_chip("gp_start", "Start", _("Пауза"), 742, 114, 232, 34, cur_key)
                use controls_callout_chip("gp_y", "Y / △", _("Скрыть UI"), 742, 152, 232, 34, cur_key)
                use controls_callout_chip("gp_x", "X / □", _("Пропуск"), 742, 190, 232, 34, cur_key)
                use controls_callout_chip("gp_b", "B / O", _("Назад"), 742, 228, 232, 34, cur_key)
                use controls_callout_chip("gp_a", "A / ×", _("Выбор"), 742, 266, 232, 34, cur_key)
                use controls_callout_chip("gp_rstick", "R-Stick", _("Прокрутка"), 742, 310, 232, 38, cur_key)

                # Хотспоты корпуса геймпада
                use controls_hotspot("gp_lt", 345, 55, 48, 42)
                use controls_hotspot("gp_rt", 588, 55, 48, 42)
                use controls_hotspot("gp_lb", 315, 92, 70, 28)
                use controls_hotspot("gp_rb", 595, 92, 70, 28)
                use controls_hotspot("gp_dpad", 305, 175, 70, 70)
                use controls_hotspot("gp_lstick", 385, 275, 60, 60)
                use controls_hotspot("gp_rstick", 535, 275, 60, 60)
                use controls_hotspot("gp_back", 395, 138, 22, 22)
                use controls_hotspot("gp_start", 565, 138, 22, 22)
                use controls_hotspot("gp_y", 627, 172, 26, 26)
                use controls_hotspot("gp_b", 652, 197, 26, 26)
                use controls_hotspot("gp_a", 627, 222, 26, 26)
                use controls_hotspot("gp_x", 602, 197, 26, 26)

                button:
                    style "twilight_mini_btn"
                    action Function(_sys_open_gamepad_hub)
                    xalign 0.5
                    ypos 430
                    padding (18, 8)
                    tooltip _("Открыть хаб геймпада: выбор раскладки Xbox/PS/Switch, live-тестер и пошаговая калибровка")
                    hbox:
                        spacing 8
                        yalign 0.5
                        add "gui/icons/ic_gamepad.png" at ui_icon_interactive(18)
                        text _("Хаб и калибровка геймпада") style "twilight_mini_btn_text"


screen gamepad_btn_card(kid, badge_text, desc_text, w, h, cur_key):
    $ is_sel = (cur_key == kid)
    button:
        xsize w
        ysize h
        background (UI_FRAME_BTN_SEL if is_sel else UI_FRAME_CARD_IDLE)
        hover_background UI_FRAME_BTN_HOVER
        hover_sound UI_SFX_HOVER
        activate_sound UI_SFX_CLICK
        action [SetVariable("selected_control_key", kid), SetVariable("hovered_control_key", kid)]
        hovered SetVariable("hovered_control_key", kid)
        unhovered SetVariable("hovered_control_key", "")
        hbox:
            align (0.5, 0.5)
            spacing 6
            text __(badge_text) substitute False font UI_FONT_BOLD size 15 color ("#ffffff" if is_sel else UI_ACCENT_ICE)
            text __(desc_text) substitute False font UI_FONT_BODY size 14 color ("#e8f3ff" if is_sel else UI_TEXT_SECONDARY)


screen gamepad_action_btn(kid, badge_text, desc_text, tag_color, cur_key):
    $ is_sel = (cur_key == kid)
    button:
        xsize 135
        ysize 48
        background (UI_FRAME_BTN_SEL if is_sel else UI_FRAME_CARD_IDLE)
        hover_background UI_FRAME_BTN_HOVER
        hover_sound UI_SFX_HOVER
        activate_sound UI_SFX_CLICK
        action [SetVariable("selected_control_key", kid), SetVariable("hovered_control_key", kid)]
        hovered SetVariable("hovered_control_key", kid)
        unhovered SetVariable("hovered_control_key", "")
        vbox:
            align (0.5, 0.5)
            spacing 1
            text __(badge_text) substitute False font UI_FONT_BOLD size 15 color ("#ffffff" if is_sel else tag_color) xalign 0.5
            text __(desc_text) substitute False font UI_FONT_BODY size 14 color ("#e8f3ff" if is_sel else UI_TEXT_SECONDARY) xalign 0.5
