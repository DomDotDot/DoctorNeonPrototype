################################################################################
## Semitone Resonance — Базовая инфраструктура системных окон Ren'Py
## Единая дизайн-система «Сумеречная гортензия» (3 уровня визуальной плотности)
##
## Уровень 1 — Полная «Сумеречная гортензия» (пользовательские окна и pop-up'ы)
## Уровень 2 — «Сумеречный терминал» (консоль, dev-инструменты, экран ошибок)
## Уровень 3 — Стеклянные HUD-капсулы (перетаскиваемые оверлеи)
################################################################################

init offset = 5

# ==============================================================================
# 1. СТИЛИ УРОВНЯ 2 («СУМЕРЕЧНЫЙ ТЕРМИНАЛ») И УРОВНЯ 3 (HUD-КАПСУЛЫ)
# ==============================================================================

style sys_terminal_code_frame is frame:
    background Solid("#060d1ce8")
    padding (16, 12)
    xfill True

style sys_terminal_inset is frame:
    background Solid("#09142ae8")
    padding (14, 10)
    xfill True

style sys_terminal_row_btn is button:
    xfill True
    background Solid("#0e1d3acc")
    hover_background Solid("#19315ee6")
    selected_idle_background Solid("#1c3a6ef0")
    selected_hover_background Solid("#224682f5")
    insensitive_background Solid("#0a142888")
    padding (14, 9)
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_CLICK

style sys_terminal_toolbar_btn is button:
    background UI_FRAME_CARD_IDLE
    hover_background UI_FRAME_BTN_HOVER
    selected_idle_background UI_FRAME_BTN_SEL
    selected_hover_background UI_FRAME_BTN_HOVER
    insensitive_background UI_FRAME_BTN_INSENS
    ysize 38
    padding (12, 6)
    hover_sound UI_SFX_QUICK_HOVER
    activate_sound UI_SFX_QUICK_CLICK

style sys_terminal_toolbar_btn_text is text:
    font UI_FONT_SEMIBOLD
    size 16
    color UI_TEXT_SECONDARY
    hover_color "#ffffff"
    selected_color "#ffffff"
    insensitive_color UI_TEXT_DISABLED
    align (0.5, 0.5)

style sys_hscrollbar is scrollbar:
    ysize 10
    unscrollable "hide"
    base_bar Solid("#0b162ecc")
    thumb Solid("#5c87becc")
    hover_thumb Solid("#9cd5ff")

style sys_hud_capsule is frame:
    background UI_FRAME_TOOLTIP
    padding (14, 10)

style sys_hud_close_btn is button:
    xsize 26
    ysize 26
    background Solid("#0b162e99")
    hover_background Solid("#4d1527e6")
    padding (0, 0)
    hover_sound UI_SFX_QUICK_HOVER
    activate_sound UI_SFX_BACK

style sys_modal_close_btn is button:
    xsize 38
    ysize 38
    background UI_FRAME_CARD_IDLE
    hover_background UI_FRAME_BTN_DANGER_H
    padding (0, 0)
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_BACK

# Делаем гиперссылки {a=...} в системных окнах (стектрейсы, Sync, предупреждения)
# контрастными и читаемыми на тёмном стекле «Сумеречной гортензии».
style _hyperlink:
    color UI_ACCENT_ICE
    hover_color "#ffffff"
    hover_underline True

# Плавная пульсация подсветки активного элемента (калибровка геймпада и статусы)
transform sys_glow_pulse:
    alpha 1.0
    linear 0.75 alpha 0.42
    linear 0.75 alpha 1.0
    repeat

transform sys_toast_in:
    on show:
        alpha 0.0 yoffset -12
        easeout_cubic 0.20 alpha 1.0 yoffset 0
    on hide:
        easein_cubic 0.16 alpha 0.0 yoffset -8


# ==============================================================================
# 2. PYTHON-ХЕЛПЕРЫ СИСТЕМНОГО UI (БУФЕР ОБМЕНА, ТОСТЫ, SAFE-FALLBACK)
# ==============================================================================

init 5 python:
    import time as _sys_time

    # Временное состояние тоста на interface_layer (вне rollback-хранилища)
    _sys_toast_rt = {
        "text": None,
        "tone": "info",
        "until": 0.0,
    }

    def sys_is_safe_mode():
        try:
            return bool(getattr(renpy.display.interface, "safe_mode", False))
        except Exception:
            return False

    def sys_gpu_anim_enabled():
        if sys_is_safe_mode():
            return False
        return not bool(getattr(persistent, "disable_gpu_animations", False))

    def sys_safe_panel_bg():
        try:
            if renpy.loadable("gui/theme/panel_glass.png"):
                return UI_FRAME_PANEL
        except Exception:
            pass
        return Solid("#101f40f5")

    def sys_safe_card_bg(tone="idle"):
        mapping = {
            "idle": ("gui/theme/card_idle.png", UI_FRAME_CARD_IDLE, "#122344cc"),
            "hover": ("gui/theme/card_hover.png", UI_FRAME_CARD_HOVER, "#1c3563e0"),
            "sel": ("gui/theme/card_selected.png", UI_FRAME_CARD_SEL, "#1e3c72e8"),
            "danger": ("gui/theme/card_danger.png", UI_FRAME_CARD_DANGER, "#4d1527e6"),
            "ok": ("gui/theme/card_ok.png", UI_FRAME_CARD_OK, "#133a3ce6"),
            "tooltip": ("gui/theme/tooltip_glass.png", UI_FRAME_TOOLTIP, "#0b162ef2"),
        }
        path, frame_obj, fallback = mapping.get(tone, mapping["idle"])
        try:
            if renpy.loadable(path):
                return frame_obj
        except Exception:
            pass
        return Solid(fallback)

    def sys_tone_colors(tone="info"):
        if tone == "ok":
            return UI_STATUS_OK, UI_STATUS_OK_BG
        if tone == "warn":
            return UI_STATUS_WARN, UI_STATUS_WARN_BG
        if tone == "danger":
            return UI_STATUS_DANGER, UI_STATUS_DANGER_BG
        if tone == "muted":
            return UI_TEXT_MUTED, "#0e1d3acc"
        return UI_STATUS_INFO, UI_STATUS_INFO_BG

    def sys_play_sfx(event_id):
        try:
            fn = getattr(store, "ui_sfx_play", None)
            if callable(fn):
                fn(event_id)
        except Exception:
            pass

    def sys_show_toast(message, tone="info", duration=2.6):
        _sys_toast_rt["text"] = str(message)
        _sys_toast_rt["tone"] = tone
        _sys_toast_rt["until"] = _sys_time.monotonic() + float(duration)
        renpy.restart_interaction()

    def sys_clear_toast():
        _sys_toast_rt["text"] = None
        _sys_toast_rt["until"] = 0.0
        renpy.restart_interaction()

    def sys_get_active_toast():
        txt = _sys_toast_rt.get("text")
        if not txt:
            return None, "info"
        if _sys_time.monotonic() >= _sys_toast_rt.get("until", 0.0):
            _sys_toast_rt["text"] = None
            return None, "info"
        return txt, _sys_toast_rt.get("tone", "info")

    def sys_tick_toast():
        txt = _sys_toast_rt.get("text")
        if txt and _sys_time.monotonic() >= _sys_toast_rt.get("until", 0.0):
            _sys_toast_rt["text"] = None
            renpy.restart_interaction()

    def sys_copy_to_clipboard(text, feedback_msg=None):
        if text is None:
            return False
        s = str(text)
        normalized = s.replace("\r\n", "\n").replace("\n", "\r\n")
        copied = False
        try:
            if hasattr(renpy, "put_clipboard_text"):
                renpy.put_clipboard_text(normalized)
                copied = True
        except Exception:
            copied = False

        if not copied:
            try:
                import renpy.pygame as _pg
                scrap_type = getattr(_pg.scrap, "SCRAP_TEXT", None) or getattr(_pg, "SCRAP_TEXT", None)
                _pg.scrap.put(scrap_type, normalized.encode("utf-8"))
                copied = True
            except Exception:
                copied = False

        if copied:
            sys_play_sfx("confirm")
            sys_show_toast(feedback_msg or _("Скопировано в буфер обмена"), tone="ok")
            return True
        else:
            sys_play_sfx("locked")
            sys_show_toast(_("Буфер обмена недоступен на этой платформе"), tone="warn")
            return False


# ==============================================================================
# 3. ПЕРЕИСПОЛЬЗУЕМЫЕ КОМПОНЕНТЫ СИСТЕМНЫХ ОКОН (INTERFACE LAYER)
# ==============================================================================

screen sys_backdrop(dim_alpha=0.72, safe_fallback=False):
    if safe_fallback or sys_is_safe_mode():
        add Solid("#060e1f")
        add Solid("#10244a44")
    elif main_menu and renpy.has_screen("main_menu_background"):
        use main_menu_background
        add Solid("#050b18") alpha dim_alpha
    else:
        add FileCurrentScreenshot(empty=Solid("#071022")):
            xsize config.screen_width
            ysize config.screen_height
        add Solid("#050b18") alpha max(0.74, dim_alpha)


screen sys_tooltip_overlay():
    if getattr(persistent, "show_tooltips", True):
        $ _sys_tt = GetTooltip()
        if _sys_tt:
            nearrect:
                focus "tooltip"
                prefer_top True
                frame:
                    style "modern_tooltip_frame"
                    text _sys_tt style "modern_tooltip_text"


screen sys_inline_toast():
    $ _toast_txt, _toast_tone = sys_get_active_toast()
    if _toast_txt:
        $ _t_fg, _t_bg = sys_tone_colors(_toast_tone)
        timer 0.35 repeat True action Function(sys_tick_toast)

        frame at (sys_toast_in if sys_gpu_anim_enabled() else None):
            background sys_safe_card_bg("tooltip")
            padding (18, 12)
            xalign 0.98
            yalign 0.03
            xmaximum 620

            hbox:
                spacing 12
                yalign 0.5

                frame:
                    xsize 4
                    ysize 24
                    yalign 0.5
                    padding (0, 0)
                    background Solid(_t_fg)

                if _toast_tone == "ok":
                    add "gui/icons/ic_check.png" at ui_icon_tf(18, _t_fg)
                elif _toast_tone in ("warn", "danger"):
                    add "gui/icons/ic_warning.png" at ui_icon_tf(18, _t_fg)
                else:
                    add "gui/icons/ic_info.png" at ui_icon_tf(18, _t_fg)

                text "[_toast_txt!tq]":
                    font UI_FONT_MEDIUM
                    size 18
                    color UI_TEXT_PRIMARY
                    yalign 0.5


screen sys_status_pill(label_text, tone="info", text_size=16):
    $ _p_fg, _p_bg = sys_tone_colors(tone)
    frame:
        background Solid(_p_bg)
        padding (12, 5)
        yalign 0.5
        text __(label_text) substitute False:
            font UI_FONT_BOLD
            size text_size
            color _p_fg
            yalign 0.5


screen sys_hud_close_btn(close_action, tooltip_text=None):
    button:
        style "sys_hud_close_btn"
        xalign 1.0
        yalign 0.5
        action close_action
        if tooltip_text:
            tooltip tooltip_text
        add "gui/icons/ic_close.png" at ui_icon_interactive(13, idle_tint="#9ab8dc", hover_tint="#ffffff")


# Универсальный внутренний pop-up (работает прямо внутри экрана на interface_layer
# без нарушения жизненного цикла ui.interact() и _transient=True)
screen sys_modal_popup(
    title,
    icon="gui/icons/ic_info.png",
    tone="info",
    width=760,
    height=None,
    close_action=None,
    hydrangeas=True,
    subtitle=None
):
    $ _mp_fg, _mp_bg = sys_tone_colors(tone)
    $ _mp_close = close_action if close_action is not None else NullAction()

    # Тёмная подложка pop-up'а + перехват кликов по фону (строго с mouse "default")
    button:
        style "empty"
        xfill True
        yfill True
        mouse "default"
        background Solid("#040914d6")
        action _mp_close

    fixed:
        align (0.5, 0.5)
        xsize width
        if height is not None:
            ysize height
        else:
            fit_first True
        at (twilight_panel_in if sys_gpu_anim_enabled() else None)

        frame:
            background sys_safe_panel_bg()
            xfill True
            if height is not None:
                yfill True
            padding (38, 28)

            vbox:
                spacing 14
                xfill True
                if height is not None:
                    yfill True

                # Шапка pop-up'а
                hbox:
                    xfill True
                    yalign 0.5
                    spacing 12

                    hbox:
                        spacing 12
                        yalign 0.5
                        if hydrangeas:
                            null width 24
                        if icon and renpy.loadable(icon):
                            add icon at ui_icon_tf(26, _mp_fg)
                        vbox:
                            spacing 2
                            yalign 0.5
                            text __(title) substitute False:
                                font UI_FONT_DISPLAY_BOLD
                                size 28
                                color (_mp_fg if tone in ("warn", "danger") else UI_TEXT_PRIMARY)
                            if subtitle:
                                text __(subtitle) substitute False:
                                    font UI_FONT_BODY
                                    size 16
                                    color UI_TEXT_MUTED

                    if close_action is not None:
                        button:
                            style "sys_modal_close_btn"
                            xalign 1.0
                            yalign 0.5
                            action close_action
                            tooltip _("Закрыть (Esc)")
                            add "gui/icons/ic_close.png" at ui_icon_interactive(18)

                use ui_section_divider()

                transclude

        if hydrangeas and renpy.loadable("gui/theme/hydrangea_corner_tl.png"):
            use ui_panel_hydrangeas(tl_size=110, br_size=84)

    if close_action is not None:
        key "game_menu" action [Function(sys_play_sfx, "panel_close"), close_action]


# ==============================================================================
# 4. POST-INIT ПЕРЕПРИВЯЗКА DEV-ЭКРАНОВ (после init 1700 в 00library.rpy)
# ==============================================================================

init 10 python:
    _SYS_POST_INIT_DEV_SCREENS = {}
    for _sys_sname in (
        "_developer",
        "_variable_viewer",
        "_image_attributes",
        "_image_location_picker",
        "_image_location_picker_image",
        "_inspector",
        "_style_inspector",
        "_image_load_log",
        "_filename_and_line",
    ):
        _sys_scr = renpy.display.screen.screens.get((_sys_sname, None))
        if _sys_scr is not None:
            _SYS_POST_INIT_DEV_SCREENS[_sys_sname] = _sys_scr

    def _sys_reapply_dev_screens():
        for _sname, _scr in _SYS_POST_INIT_DEV_SCREENS.items():
            renpy.display.screen.screens[(_sname, None)] = _scr
            renpy.display.screen.screens_by_name[_sname][None] = _scr

    if _sys_reapply_dev_screens not in renpy.game.post_init:
        renpy.game.post_init.append(_sys_reapply_dev_screens)
