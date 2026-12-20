################################################################################
## Semitone Resonance — Переиспользуемые компоненты UI («Сумеречная гортензия»)
################################################################################

# ==============================================================================
# 1. Единый умный фон экранов меню (убирает серый gui/main_menu.png навсегда)
# ==============================================================================
screen ui_menu_backdrop(dim_alpha=0.58):
    if main_menu:
        use main_menu_background
        if dim_alpha > 0:
            add Solid("#060e1f") alpha dim_alpha
    else:
        add FileCurrentScreenshot(empty=Solid("#071022")):
            xsize config.screen_width
            ysize config.screen_height
        add Solid("#060e1f") alpha max(0.72, dim_alpha)


# ==============================================================================
# 2. Декоративный разделитель с цветком гортензии
# ==============================================================================
screen ui_section_divider(width=None, crest=False):
    if crest:
        hbox:
            xalign 0.5
            yalign 0.5
            spacing 10
            if width:
                xsize width
            add "gui/theme/hydrangea_divider_crest.png":
                xalign 0.5
                yalign 0.5
                ysize 54
                fit "contain"
    else:
        frame:
            background "gui/theme/divider_line.png"
            if width:
                xsize width
                xalign 0.5
            else:
                xfill True
            ysize 3
            padding (0, 0)


# ==============================================================================
# 3. Угловые гортензии для модальных панелей (накладываются поверх, не растягиваются)
# ==============================================================================
screen ui_panel_hydrangeas(show_top_left=True, show_bottom_right=True, tl_size=175, br_size=130):
    if show_top_left:
        add "gui/theme/hydrangea_corner_tl.png":
            xpos -14
            ypos -14
            xysize (tl_size, tl_size)
            fit "contain"
            alpha 0.92
    if show_bottom_right:
        add "gui/theme/hydrangea_corner_br.png":
            xalign 1.0
            yalign 1.0
            xoffset 12
            yoffset 12
            xysize (br_size, br_size)
            fit "contain"
            alpha 0.72


# ==============================================================================
# 4. Пункт бокового меню с крутящейся гортензией (Antinomy of Common Flowers)
# ==============================================================================
screen hydrangea_nav_item(label_text, action, is_sensitive=True, is_primary=False, tooltip_text=None, sfx_activate=None):
    button:
        style "twilight_nav_item_btn"
        sensitive is_sensitive
        action action
        if sfx_activate is not None:
            activate_sound sfx_activate
        elif is_primary:
            activate_sound UI_SFX_CONFIRM
        if tooltip_text:
            tooltip tooltip_text

        hbox:
            spacing 14
            yalign 0.5

            # Слот для вращающегося цветка гортензии слева от текста
            fixed:
                xsize 36
                ysize 36
                yalign 0.5

                frame:
                    background None
                    padding (0, 0)
                    xysize (36, 36)
                    at hydrangea_hover_fade

                    if getattr(persistent, "disable_gpu_animations", False):
                        add "gui/theme/hydrangea_cursor.png" at hydrangea_static_icon(34)
                    else:
                        add "gui/theme/hydrangea_cursor.png" at hydrangea_spin_loop(34)

            text label_text:
                style ("twilight_nav_item_primary_text" if is_primary else "twilight_nav_item_text")
                at nav_text_hover_shift


# ==============================================================================
# 5. Стандартная кнопка-тумблер (для Настроек и экранов 18+/AI)
# ==============================================================================
screen ui_toggle_row(label_text, is_on, action, desc_text=None, tooltip_text=None, on_label=None, off_label=None, active_tone="ok", row_height=None):
    $ _on_lbl = on_label if on_label is not None else _("ВКЛ")
    $ _off_lbl = off_label if off_label is not None else _("ВЫКЛ")

    if active_tone == "danger":
        $ _badge_bg = UI_STATUS_DANGER_BG
        $ _badge_fg = UI_STATUS_DANGER
    elif active_tone == "warn":
        $ _badge_bg = UI_STATUS_WARN_BG
        $ _badge_fg = UI_STATUS_WARN
    elif active_tone == "ice":
        $ _badge_bg = UI_STATUS_INFO_BG
        $ _badge_fg = UI_STATUS_INFO
    else:
        $ _badge_bg = UI_STATUS_OK_BG
        $ _badge_fg = UI_STATUS_OK

    button:
        xfill True
        if row_height:
            ysize row_height
        style "twilight_chip_btn"
        selected is_on
        activate_sound (UI_SFX_TOGGLE_OFF if is_on else UI_SFX_TOGGLE_ON)
        action action
        if tooltip_text:
            tooltip tooltip_text

        hbox:
            xfill True
            yalign 0.5
            spacing 14

            vbox:
                yalign 0.5
                spacing 2
                text label_text:
                    font UI_FONT_SEMIBOLD
                    size 19
                    color (UI_TEXT_PRIMARY if is_on else UI_TEXT_SECONDARY)
                if desc_text:
                    text desc_text:
                        font UI_FONT_BODY
                        size 17
                        color UI_TEXT_MUTED

            frame:
                xalign 1.0
                yalign 0.5
                background (Solid(_badge_bg) if is_on else Solid("#0d1a33cc"))
                padding (14, 5)
                text (_on_lbl if is_on else _off_lbl):
                    font UI_FONT_BOLD
                    size 16
                    color (_badge_fg if is_on else UI_TEXT_MUTED)


# ==============================================================================
# 6. Кнопка-утилита с линейной иконкой и опциональным бейджем счётчика
# ==============================================================================
screen ui_utility_icon_btn(icon_path, action, tooltip_text, badge_count=0):
    fixed:
        xsize 58
        ysize 58

        button:
            style "twilight_utility_btn"
            align (0.5, 0.5)
            action action
            tooltip tooltip_text

            add icon_path at ui_icon_interactive(26)

        if badge_count and badge_count > 0:
            $ _badge_str = "99+" if badge_count > 99 else str(badge_count)
            frame:
                xalign 1.0
                yalign 0.0
                xoffset 2
                yoffset -2
                background Solid(UI_STATUS_WARN)
                padding (6, 2)
                xminimum 22
                text _badge_str:
                    font UI_FONT_BOLD
                    size 14
                    color "#091326"
                    align (0.5, 0.5)


# ==============================================================================
# 7. Кнопка вкладки с тонкой линейной иконкой
# ==============================================================================
screen ui_tab_icon_btn(icon_path, label_text, is_selected, action, tooltip_text=None, btn_width=None, is_sensitive=True):
    button:
        style "twilight_tab_btn"
        if btn_width:
            xsize btn_width
        selected is_selected
        sensitive is_sensitive
        action action
        if tooltip_text:
            tooltip tooltip_text

        hbox:
            align (0.5, 0.5)
            spacing 10
            if icon_path:
                add icon_path at ui_icon_tf(20, "#ffffff" if is_selected else (UI_TEXT_SECONDARY if is_sensitive else "#5a7394")):
                    alpha (1.0 if is_sensitive else 0.45)
            text label_text:
                style "twilight_tab_text"
                color ("#ffffff" if is_selected else (UI_TEXT_SECONDARY if is_sensitive else UI_TEXT_DISABLED))
