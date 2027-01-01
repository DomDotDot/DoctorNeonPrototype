################################################################################
## Semitone Resonance — Единая дизайн-система «Сумеречная гортензия»
## (Twilight Glass & Hydrangea Design System — Core Tokens, Transforms & Styles)
################################################################################

init offset = -1

# ==============================================================================
# 1. ЦВЕТОВЫЕ ТОКЕНЫ (сняты с эталонного game/gui/textbox.png)
# ==============================================================================

define UI_BG_BACKDROP       = "#071022d9"
define UI_BG_BACKDROP_LIGHT = "#07102299"
define UI_BG_DEEP           = "#091326eb"
define UI_BG_GLASS_TOP      = "#1c3661f2"
define UI_BG_GLASS_MID      = "#162b52f0"
define UI_BG_GLASS_BOT      = "#101f40f5"
define UI_BG_CARD           = "#122344cc"
define UI_BG_CARD_HOVER     = "#1c3563e0"
define UI_BG_INSET          = "#0b162ee6"

define UI_BORDER_BRIGHT     = "#9ad1fa"
define UI_BORDER_SOFT       = "#5c87beaa"
define UI_BORDER_INNER      = "#4c71a088"
define UI_DIVIDER_COLOR     = "#6fa6de44"

define UI_ACCENT_ICE        = "#9cd5ff"
define UI_ACCENT_HYDRANGEA  = "#74b1fd"
define UI_ACCENT_PERIWINKLE = "#829cf9"

define UI_TEXT_PRIMARY      = "#f2f7ff"
define UI_TEXT_SECONDARY    = "#c4d8f2"
define UI_TEXT_MUTED        = "#8aa8ce"
define UI_TEXT_DISABLED     = "#647d9e99"

# Семантические статусы (гармоничные с сумеречной палитрой, без кислотного #39ff14)
define UI_STATUS_OK         = "#6ee7b7"
define UI_STATUS_OK_BG      = "#133a3ce6"
define UI_STATUS_WARN       = "#fcd34d"
define UI_STATUS_WARN_BG    = "#382b12e6"
define UI_STATUS_DANGER     = "#fda4af"
define UI_STATUS_DANGER_BG  = "#4d1527e6"
define UI_STATUS_INFO       = "#9cd5ff"
define UI_STATUS_INFO_BG    = "#163561e6"

# Константы геометрии модальных панелей (отступ заголовка от гортензии и внешний футер)
define UI_HEADER_FLOWER_PAD = 62
define UI_FOOTER_GAP        = 18
define UI_FOOTER_HEIGHT     = 48

# ==============================================================================
# 2. ТИПОГРАФИКА (WDXLLubrifontTC + Philosopher + Manrope)
# ==============================================================================

define UI_FONT_DIALOGUE     = "fonts/WDXLLubrifontTC-Regular.ttf"
define UI_FONT_DISPLAY      = "fonts/Philosopher-Regular.ttf"
define UI_FONT_DISPLAY_BOLD = "fonts/Philosopher-Bold.ttf"
define UI_FONT_BODY         = "fonts/Manrope-Regular.ttf"
define UI_FONT_MEDIUM       = "fonts/Manrope-Medium.ttf"
define UI_FONT_SEMIBOLD     = "fonts/Manrope-SemiBold.ttf"
define UI_FONT_BOLD         = "fonts/Manrope-Bold.ttf"

# Звуки интерфейса (полифонический банк в game/gui/sfx/, с перехватом в ui_sfx_engine.rpy)
define UI_SFX_HOVER         = ui_sfx_canonical("hover", "audio/sfx/cursor-hover.opus")
define UI_SFX_CLICK         = ui_sfx_canonical("click", "audio/sfx/button-click.opus")
define UI_SFX_NAV_HOVER     = ui_sfx_canonical("nav_hover", UI_SFX_HOVER)
define UI_SFX_NAV_CLICK     = ui_sfx_canonical("nav_click", UI_SFX_CLICK)
define UI_SFX_CONFIRM       = ui_sfx_canonical("confirm", UI_SFX_CLICK)
define UI_SFX_BACK          = ui_sfx_canonical("back", UI_SFX_CLICK)
define UI_SFX_DANGER        = ui_sfx_canonical("danger", UI_SFX_CLICK)
define UI_SFX_TAB           = ui_sfx_canonical("tab", UI_SFX_CLICK)
define UI_SFX_CARD_HOVER    = ui_sfx_canonical("card_hover", UI_SFX_HOVER)
define UI_SFX_CARD_CLICK    = ui_sfx_canonical("card_click", UI_SFX_CLICK)
define UI_SFX_TOGGLE_ON     = ui_sfx_canonical("toggle_on", UI_SFX_CLICK)
define UI_SFX_TOGGLE_OFF    = ui_sfx_canonical("toggle_off", UI_SFX_CLICK)
define UI_SFX_SAVE          = ui_sfx_canonical("save", UI_SFX_CONFIRM)
define UI_SFX_LOAD          = ui_sfx_canonical("load", UI_SFX_CONFIRM)
define UI_SFX_CHOICE_HOVER  = ui_sfx_canonical("choice_hover", UI_SFX_HOVER)
define UI_SFX_CHOICE_SELECT = ui_sfx_canonical("choice_select", UI_SFX_CONFIRM)
define UI_SFX_QUICK_HOVER   = ui_sfx_canonical("quick_hover", UI_SFX_HOVER)
define UI_SFX_QUICK_CLICK   = ui_sfx_canonical("quick_click", UI_SFX_CLICK)
define UI_SFX_LOCKED        = ui_sfx_canonical("locked", UI_SFX_BACK)

# ==============================================================================
# 3. 9-SLICE ГРАФИЧЕСКИЕ ПРИМИТИВЫ
# ==============================================================================

define UI_FRAME_PANEL       = Frame("gui/theme/panel_glass.png", 36, 36)
define UI_FRAME_CARD_IDLE   = Frame("gui/theme/card_idle.png", 18, 18)
define UI_FRAME_CARD_HOVER  = Frame("gui/theme/card_hover.png", 18, 18)
define UI_FRAME_CARD_SEL    = Frame("gui/theme/card_selected.png", 18, 18)
define UI_FRAME_CARD_DANGER = Frame("gui/theme/card_danger.png", 18, 18)
define UI_FRAME_CARD_OK     = Frame("gui/theme/card_ok.png", 18, 18)

define UI_FRAME_BTN_IDLE    = Frame("gui/theme/btn_idle.png", 16, 12)
define UI_FRAME_BTN_HOVER   = Frame("gui/theme/btn_hover.png", 16, 12)
define UI_FRAME_BTN_SEL     = Frame("gui/theme/btn_selected.png", 16, 12)
define UI_FRAME_BTN_INSENS  = Frame("gui/theme/btn_insensitive.png", 16, 12)
define UI_FRAME_BTN_DANGER  = Frame("gui/theme/btn_danger_idle.png", 16, 12)
define UI_FRAME_BTN_DANGER_H = Frame("gui/theme/btn_danger_hover.png", 16, 12)
define UI_FRAME_BTN_OK      = Frame("gui/theme/btn_ok_idle.png", 16, 12)
define UI_FRAME_BTN_OK_H    = Frame("gui/theme/btn_ok_hover.png", 16, 12)

define UI_FRAME_CHOICE_IDLE  = Frame("gui/theme/choice_idle.png", 26, 14)
define UI_FRAME_CHOICE_HOVER = Frame("gui/theme/choice_hover.png", 26, 14)
define UI_FRAME_TOOLTIP     = Frame("gui/theme/tooltip_glass.png", 14, 10)
define UI_FRAME_QUICK_BAR   = Frame("gui/theme/quick_bar_glass.png", 20, 10)

# ==============================================================================
# 4. ATL-ТРАНСФОРМЫ (AoCF крутящаяся гортензия, выезд сайдбара, иконки)
# ==============================================================================

# Внутреннее непрерывное вращение цветка гортензии (для активного GPU-режима)
transform hydrangea_spin_loop(size_px=34):
    xysize (size_px, size_px)
    fit "contain"
    anchor (0.5, 0.5)
    align (0.5, 0.5)
    subpixel True
    rotate 0.0
    linear 8.5 rotate 360.0
    repeat

# Статичный вариант (при disable_gpu_animations = True)
transform hydrangea_static_icon(size_px=34):
    xysize (size_px, size_px)
    fit "contain"
    anchor (0.5, 0.5)
    align (0.5, 0.5)
    subpixel True

# Плавное проявление при наведении и растворение при снятии фокуса (Antinomy of Common Flowers)
transform hydrangea_hover_fade:
    anchor (0.5, 0.5)
    align (0.5, 0.5)
    subpixel True
    alpha 0.0
    zoom 0.72
    on idle:
        easeout 0.24 alpha 0.0 zoom 0.72
    on insensitive:
        easeout 0.16 alpha 0.0 zoom 0.72
    on hover:
        easein 0.20 alpha 1.0 zoom 1.0
    on selected_idle:
        easeout 0.24 alpha 0.0 zoom 0.72
    on selected_hover:
        easein 0.20 alpha 1.0 zoom 1.0

# Лёгкий сдвиг текста пункта меню вправо при наведении
transform nav_text_hover_shift:
    subpixel True
    xoffset 0
    on idle:
        easeout 0.18 xoffset 0
    on hover:
        easein 0.18 xoffset 6
    on selected_hover:
        easein 0.18 xoffset 6

# Выезд левого сайдбара Паузы
transform twilight_drawer_left_in:
    on show:
        alpha 0.0 xoffset -85
        easeout_cubic 0.26 alpha 1.0 xoffset 0
    on hide:
        easein_cubic 0.18 alpha 0.0 xoffset -60

# Мягкое появление модальной панели
transform twilight_panel_in:
    on show:
        alpha 0.0 yoffset 14
        easeout_cubic 0.20 alpha 1.0 yoffset 0

# Окраска белых линейных PNG-иконок через TintMatrix
transform ui_icon_tf(size_px=22, tint_color="#c4d8f2"):
    xysize (size_px, size_px)
    fit "contain"
    align (0.5, 0.5)
    subpixel True
    matrixcolor TintMatrix(tint_color)

# Интерактивная линейная иконка (реагирует на hover/selected родительской кнопки)
transform ui_icon_interactive(size_px=24, idle_tint="#a8c4e4", hover_tint="#ffffff", sel_tint="#9cd5ff", insens_tint="#5a7394"):
    xysize (size_px, size_px)
    fit "contain"
    align (0.5, 0.5)
    subpixel True
    alpha 1.0
    matrixcolor TintMatrix(idle_tint)
    on idle:
        ease 0.14 matrixcolor TintMatrix(idle_tint) zoom 1.0 alpha 1.0
    on hover:
        ease 0.14 matrixcolor TintMatrix(hover_tint) zoom 1.08 alpha 1.0
    on selected_idle:
        ease 0.14 matrixcolor TintMatrix(sel_tint) zoom 1.0 alpha 1.0
    on selected_hover:
        ease 0.14 matrixcolor TintMatrix(hover_tint) zoom 1.08 alpha 1.0
    on insensitive:
        matrixcolor TintMatrix(insens_tint) zoom 1.0 alpha 0.45

# ==============================================================================
# 5. БАЗОВЫЕ СТИЛИ «СУМЕРЕЧНАЯ ГОРТЕНЗИЯ» (twilight_*)
# ==============================================================================

style twilight_panel is frame:
    background UI_FRAME_PANEL
    xalign 0.5
    yalign 0.5
    xsize 1060
    padding (44, 34)
    modal True

style twilight_panel_wide is twilight_panel:
    xsize 1340
    padding (42, 30)

style twilight_card is frame:
    background UI_FRAME_CARD_IDLE
    xfill True
    padding (22, 16)

style twilight_card_danger is frame:
    background UI_FRAME_CARD_DANGER
    xfill True
    padding (22, 16)

style twilight_card_ok is frame:
    background UI_FRAME_CARD_OK
    xfill True
    padding (22, 16)

style twilight_inset_frame is frame:
    background Solid(UI_BG_INSET)
    padding (16, 12)

# Заголовки
style twilight_title_label is label:
    xalign 0.5
    bottom_margin 8

style twilight_title_text is label_text:
    font UI_FONT_DISPLAY_BOLD
    size 42
    color UI_TEXT_PRIMARY
    text_align 0.5
    outlines [ (2, "#060e1fcc", 0, 2) ]

style modern_title_label_text is twilight_title_text

style twilight_subtitle_text is text:
    font UI_FONT_BODY
    size 18
    color UI_TEXT_SECONDARY
    text_align 0.5

style twilight_section_title is text:
    font UI_FONT_BOLD
    size 20
    color UI_ACCENT_ICE

style twilight_card_title is text:
    font UI_FONT_SEMIBOLD
    size 20
    color UI_TEXT_PRIMARY

style twilight_card_desc is text:
    font UI_FONT_BODY
    size 18
    color UI_TEXT_SECONDARY

style twilight_hint_text is text:
    font UI_FONT_MEDIUM
    size 18
    color UI_TEXT_MUTED
    outlines [ (1, "#050b18cc", 0, 1) ]

style twilight_footer_hint_text is text:
    font UI_FONT_MEDIUM
    size 18
    color UI_TEXT_SECONDARY
    outlines [ (2, "#050b18e6", 0, 1) ]

# Боковая навигация (Главное меню и Пауза)
style twilight_nav_item_btn is button:
    background None
    hover_background None
    xfill True
    ysize 58
    padding (8, 6)
    hover_sound UI_SFX_NAV_HOVER
    activate_sound UI_SFX_NAV_CLICK

style twilight_nav_item_text is text:
    font UI_FONT_DISPLAY
    size 31
    color UI_TEXT_SECONDARY
    hover_color UI_TEXT_PRIMARY
    insensitive_color UI_TEXT_DISABLED
    outlines [ (2, "#050b18dd", 0, 1) ]
    yalign 0.5

style twilight_nav_item_primary_text is twilight_nav_item_text:
    font UI_FONT_DISPLAY_BOLD
    size 33
    color UI_TEXT_PRIMARY

# Стандартные кнопки
style twilight_button is button:
    xsize 420
    ysize 64
    xalign 0.5
    yalign 0.5
    padding (24, 12)
    background UI_FRAME_BTN_IDLE
    hover_background UI_FRAME_BTN_HOVER
    selected_idle_background UI_FRAME_BTN_SEL
    selected_hover_background UI_FRAME_BTN_HOVER
    insensitive_background UI_FRAME_BTN_INSENS
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_CLICK

style twilight_button_text is button_text:
    font UI_FONT_SEMIBOLD
    size 22
    color UI_TEXT_PRIMARY
    hover_color "#ffffff"
    selected_color "#ffffff"
    insensitive_color UI_TEXT_DISABLED
    xalign 0.5
    yalign 0.5

style twilight_button_secondary is twilight_button:
    xsize 220
    ysize 50
    padding (20, 10)
    background UI_FRAME_CARD_IDLE
    hover_background UI_FRAME_BTN_HOVER
    activate_sound UI_SFX_BACK

style twilight_button_secondary_text is twilight_button_text:
    font UI_FONT_SEMIBOLD
    size 20
    color UI_TEXT_SECONDARY
    hover_color "#ffffff"

style twilight_button_danger is twilight_button:
    xsize 210
    ysize 48
    padding (18, 8)
    background UI_FRAME_BTN_DANGER
    hover_background UI_FRAME_BTN_DANGER_H
    activate_sound UI_SFX_DANGER

style twilight_button_danger_text is twilight_button_text:
    font UI_FONT_SEMIBOLD
    size 19
    color "#fff1f2"
    hover_color "#ffffff"

style twilight_button_ok is twilight_button:
    xsize 210
    ysize 48
    padding (18, 8)
    background UI_FRAME_BTN_OK
    hover_background UI_FRAME_BTN_OK_H
    activate_sound UI_SFX_CONFIRM

style twilight_button_ok_text is twilight_button_text:
    font UI_FONT_SEMIBOLD
    size 19
    color "#ecfdf5"
    hover_color "#ffffff"

# Чипы, вкладки и мини-кнопки
style twilight_tab_btn is button:
    background UI_FRAME_CARD_IDLE
    hover_background UI_FRAME_CARD_HOVER
    selected_idle_background UI_FRAME_BTN_SEL
    selected_hover_background UI_FRAME_BTN_HOVER
    insensitive_background UI_FRAME_BTN_INSENS
    ysize 48
    padding (18, 8)
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_TAB

style twilight_tab_text is text:
    font UI_FONT_SEMIBOLD
    size 19
    color UI_TEXT_SECONDARY
    hover_color "#ffffff"
    selected_color "#ffffff"
    insensitive_color UI_TEXT_DISABLED
    align (0.5, 0.5)

style twilight_chip_btn is button:
    background UI_FRAME_CARD_IDLE
    hover_background UI_FRAME_CARD_HOVER
    selected_idle_background UI_FRAME_CARD_SEL
    selected_hover_background UI_FRAME_BTN_HOVER
    insensitive_background UI_FRAME_BTN_INSENS
    padding (16, 10)
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_CLICK

style twilight_chip_text is text:
    font UI_FONT_SEMIBOLD
    size 19
    color UI_TEXT_SECONDARY
    hover_color "#ffffff"
    selected_color UI_ACCENT_ICE
    insensitive_color UI_TEXT_DISABLED
    align (0.5, 0.5)

style twilight_mini_btn is button:
    background UI_FRAME_CARD_IDLE
    hover_background UI_FRAME_BTN_HOVER
    selected_idle_background UI_FRAME_BTN_SEL
    selected_hover_background UI_FRAME_BTN_HOVER
    insensitive_background UI_FRAME_BTN_INSENS
    padding (12, 6)
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_CLICK

style twilight_mini_btn_text is text:
    font UI_FONT_SEMIBOLD
    size 18
    color UI_TEXT_SECONDARY
    hover_color "#ffffff"
    selected_color "#ffffff"
    insensitive_color UI_TEXT_DISABLED
    align (0.5, 0.5)

# Слайдеры и скроллбары
style twilight_slider_bar is bar:
    xfill True
    ysize 24
    left_bar Frame("gui/theme/slider_left.png", 6, 4)
    right_bar Frame("gui/theme/slider_right.png", 6, 4)
    thumb "gui/theme/slider_thumb.png"
    hover_thumb "gui/theme/slider_thumb_hover.png"
    thumb_offset 12
    left_gutter 8
    right_gutter 8
    hover_sound UI_SFX_QUICK_HOVER
    activate_sound UI_SFX_QUICK_CLICK

style twilight_progress_bar is bar:
    ysize 12
    left_bar Frame("gui/theme/slider_left.png", 6, 4)
    right_bar Frame("gui/theme/slider_right.png", 6, 4)
    thumb None

style twilight_vscrollbar is vscrollbar:
    xsize 10
    unscrollable "hide"
    base_bar Frame("gui/theme/vscroll_bar.png", 4, 8)
    thumb Frame("gui/theme/vscroll_thumb.png", 4, 8)
    hover_thumb Frame("gui/theme/vscroll_thumb_hover.png", 4, 8)

# Кнопка утилиты в углу главного меню
style twilight_utility_btn is button:
    xsize 54
    ysize 54
    background UI_FRAME_CARD_IDLE
    hover_background UI_FRAME_BTN_HOVER
    padding (0, 0)
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_CLICK

# Кнопки в быстром меню (иконочные и текстово-иконочные quick_action)
style twilight_quick_icon_btn is button:
    xsize 42
    ysize 36
    background None
    hover_background Solid("#74b1fd26")
    selected_background Solid("#9cd5ff33")
    insensitive_background None
    padding (0, 0)
    hover_sound UI_SFX_QUICK_HOVER
    activate_sound UI_SFX_QUICK_CLICK

style twilight_quick_action_btn is button:
    ysize 36
    background None
    hover_background Solid("#74b1fd26")
    selected_background Solid("#9cd5ff33")
    insensitive_background None
    padding (12, 0)
    hover_sound UI_SFX_QUICK_HOVER
    activate_sound UI_SFX_QUICK_CLICK

style twilight_quick_action_text is text:
    font UI_FONT_SEMIBOLD
    size 18
    color UI_TEXT_SECONDARY
    hover_color "#ffffff"
    yalign 0.5

# Тултипы
style modern_tooltip_frame is frame:
    background UI_FRAME_TOOLTIP
    padding (16, 10)
    xminimum 64
    xmaximum 480

style modern_tooltip_text is text:
    font UI_FONT_MEDIUM
    color UI_TEXT_PRIMARY
    size 18
    outlines [ (1, "#060e1fee", 0, 1) ]
