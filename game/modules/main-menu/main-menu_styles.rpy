################################################################################
## Совместимые стили меню (делегируют в единую систему «Сумеречная гортензия»)
## Все старые имена стилей (modern_*, settings_*, danger_*, chapter_*)
## сохранены ради обратной совместимости с модами и подэкранами.
################################################################################

#
# Основные панели
#
style modern_panel is twilight_panel

style modern_panel_wide is twilight_panel_wide

#
# Вертикальные контейнеры
#
style modern_vbox is vbox:
    xalign 0.5
    spacing 18

style main_menu_vbox is vbox:
    xalign 0.0
    spacing 10

#
# Заголовки
#
style modern_title_label is twilight_title_label:
    bottom_margin 18

style modern_title_text is twilight_title_text

#
# Кнопки
#
style modern_button is twilight_button

style modern_button_text is twilight_button_text

style main_menu_button is twilight_button:
    xsize 420
    ysize 64

style main_menu_button_text is twilight_button_text:
    font UI_FONT_DISPLAY_BOLD
    size 28

style modern_back_button is twilight_button_secondary:
    xsize 220
    ysize 48
    xalign 0.5

style modern_back_button_text is twilight_button_secondary_text:
    xalign 0.5
    text_align 0.5

#
# Настройки (единый сумеречный стиль без кислотных цветов)
#
style settings_check_label is label:
    xalign 0.0

style settings_check_label_text is label_text:
    font UI_FONT_SEMIBOLD
    size 20
    color UI_TEXT_SECONDARY
    bottom_margin 5

style settings_check_button is button:
    properties gui.button_properties("check_button")
    foreground "gui/button/check_[prefix_]foreground.png"
    xsize 400

style settings_check_button_text is button_text:
    properties gui.text_properties("check_button")
    size 20

style settings_slider_label is settings_check_label:
    text_align 1.0

style settings_slider_label_text is settings_check_label_text:
    size 20
    color UI_TEXT_PRIMARY

style settings_slider_bar is twilight_slider_bar

style settings_test_button is twilight_mini_btn:
    xsize 120
    ysize 40
    left_margin 12

style settings_test_button_text is twilight_mini_btn_text

style settings_card is twilight_card

style settings_chip_btn is twilight_chip_btn

style settings_chip_text is twilight_chip_text

style settings_mini_btn is twilight_mini_btn

style settings_mini_btn_text is twilight_mini_btn_text

style settings_tab_btn is twilight_tab_btn:
    xsize 216
    ysize 48

style settings_tab_text is twilight_tab_text

style settings_tab_nav_arrow is twilight_mini_btn:
    xsize 64
    ysize 48
    padding (8, 6)

style settings_tab_nav_arrow_text is twilight_mini_btn_text:
    color UI_ACCENT_ICE
    hover_color "#ffffff"

#
# Карточки выбора глав
#
style chapter_button is button:
    background UI_FRAME_CARD_IDLE
    hover_background UI_FRAME_CARD_HOVER
    xsize 376
    ysize 292
    padding (14, 14)
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_CLICK

style chapter_title_text is text:
    font UI_FONT_DISPLAY_BOLD
    size 24
    color UI_ACCENT_ICE
    layout "subtitle"

style chapter_subtitle_text is text:
    font UI_FONT_BODY
    size 18
    color UI_TEXT_SECONDARY

#
# Опасная зона / Разработка (гармоничные сумеречные карточки)
#
style danger_zone_frame is twilight_card:
    ysize 114
    margin (0, 6)

style danger_zone_frame_red is twilight_card_danger:
    ysize 114
    margin (0, 6)

style danger_zone_frame_green is twilight_card_ok:
    ysize 114
    margin (0, 6)

style danger_title_text is text:
    font UI_FONT_SEMIBOLD
    size 21
    color UI_TEXT_PRIMARY

style danger_desc_text is text:
    font UI_FONT_BODY
    size 18
    color UI_TEXT_SECONDARY

style danger_button is twilight_button_danger:
    xalign 1.0
    yalign 0.5

style danger_button_text is twilight_button_danger_text

style safe_button is twilight_button_ok:
    xalign 1.0
    yalign 0.5

style neutral_button is twilight_button_secondary:
    xsize 210
    ysize 48
    xalign 1.0
    yalign 0.5

#
# Совместимый компонент icon_button (принимает путь к PNG-иконке или None; без эмодзи)
#
screen icon_button(icon, txt, action, btn_style="modern_button", txt_color=None):
    button:
        action action
        style btn_style

        hbox:
            align (0.5, 0.5)
            spacing 12

            if icon and isinstance(icon, str) and (icon.endswith(".png") or icon.endswith(".avif") or icon.endswith(".webp")):
                add icon at ui_icon_interactive(22)

            text txt:
                style btn_style + "_text"
                if txt_color:
                    idle_color txt_color


################################################################################
## Global Tooltip Overlay Component
################################################################################

screen global_tooltip_display():
    zorder 1000
    if getattr(persistent, "show_tooltips", True):
        $ tt = GetTooltip()
        if tt:
            nearrect:
                focus "tooltip"
                prefer_top True
                frame:
                    style "modern_tooltip_frame"
                    text tt style "modern_tooltip_text"

init python:
    if "global_tooltip_display" not in config.overlay_screens:
        config.overlay_screens.append("global_tooltip_display")
    if hasattr(config, "always_shown_screens") and "global_tooltip_display" not in config.always_shown_screens:
        config.always_shown_screens.append("global_tooltip_display")
