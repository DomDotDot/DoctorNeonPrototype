################################################################################
## Semitone Resonance — Плавающие диагностические HUD-оверлеи (Уровень 3)
## Переработка _performance, _image_load_log, _filename_and_line,
## _translation_info, _progress, _auto_voice («Стеклянные HUD-капсулы»)
################################################################################

init offset = 5

# ==============================================================================
# 1. МОНИТОР ПРОИЗВОДИТЕЛЬНОСТИ (_performance — Shift+P)
# ==============================================================================

screen _performance():
    layer config.interface_layer
    zorder 1000

    on "show" action Function(_clear_performance)

    python:
        _ft = renpy.display.interface.frame_times
        if len(_ft) < 11:
            _fps = 0.0
            _cur_ms = 0.0
            _max_ms = 0.0
        else:
            _ift = [(j - i) for i, j in zip(_ft, _ft[1:])]
            _avg = sum(_ift[-10:]) / 10.0
            _fps = (1.0 / _avg) if _avg > 0 else 0.0
            _cur_ms = _ift[-1] * 1000.0
            _max_ms = max(_ift) * 1000.0
        try:
            _rend = renpy.get_renderer_info().get("renderer", "?")
        except Exception:
            _rend = "?"
        _fps_col = UI_STATUS_OK if _fps >= 54.0 else (UI_STATUS_WARN if _fps >= 29.0 else UI_STATUS_DANGER)
        _ps_on = bool(getattr(_preferences, "gl_powersave", False))

    drag:
        draggable True
        focus_mask None
        xpos 18
        ypos 18

        frame:
            style "sys_hud_capsule"
            xminimum 245

            hbox:
                spacing 10
                yalign 0.5

                frame:
                    xsize 4
                    ysize 84
                    yalign 0.5
                    padding (0, 0)
                    background Solid(_fps_col)

                vbox:
                    spacing 4
                    xfill True

                    hbox:
                        xfill True
                        yalign 0.5
                        spacing 8
                        text "[_fps:.1f] FPS" font UI_FONT_BOLD size 20 color _fps_col yalign 0.5
                        frame:
                            background Solid(UI_STATUS_INFO_BG)
                            padding (7, 2)
                            yalign 0.5
                            text "[_rend!q]" font UI_FONT_BOLD size 12 color UI_ACCENT_ICE
                        use sys_hud_close_btn(Hide("_performance"), _("Скрыть FPS (Shift+P)"))

                    text "[_cur_ms:.2f] ms  •  max [_max_ms:.1f] ms":
                        font "DejaVuSans.woff2"
                        size 13
                        color UI_TEXT_SECONDARY

                    button:
                        style "sys_terminal_toolbar_btn"
                        ysize 28
                        padding (10, 2)
                        action Preference("gl powersave", "toggle")
                        text (_("Энергосбережение: ВКЛ") if _ps_on else _("Макс. производительность")):
                            font UI_FONT_SEMIBOLD
                            size 13
                            color (UI_STATUS_WARN if _ps_on else UI_ACCENT_ICE)
                            align (0.5, 0.5)


# ==============================================================================
# 2. ЛОГ ЗАГРУЗКИ ИЗОБРАЖЕНИЙ И ТЕКСТУР (_image_load_log — F4)
# ==============================================================================

screen _image_load_log():
    layer config.interface_layer
    zorder 1500

    default show_help = True

    python:
        _load_log = list(renpy.get_image_load_log(6))
        _tex_size, _tex_count = renpy.get_texture_size()
        _tex_mb = _tex_size / 1024.0 / 1024.0
        _cache_sz = renpy.display.im.cache.get_current_size(2)
        _cache_mb = _cache_sz * 4.0 / 1024.0 / 1024.0
        _cache_lim = max(1, renpy.display.im.cache.cache_limit)
        _cache_pct = min(100.0, 100.0 * _cache_sz / _cache_lim)

    drag:
        draggable True
        focus_mask None
        xpos 18
        ypos 140

        frame:
            style "sys_hud_capsule"
            xminimum 340
            xmaximum 560

            vbox:
                spacing 6
                xfill True

                hbox:
                    xfill True
                    yalign 0.5
                    spacing 8
                    add "gui/icons/ic_gpu.png" at ui_icon_tf(16, UI_ACCENT_ICE)
                    text _("Текстуры и кэш (F4)") font UI_FONT_BOLD size 15 color UI_ACCENT_ICE yalign 0.5
                    hbox:
                        xalign 1.0
                        yalign 0.5
                        spacing 6
                        button:
                            style "sys_hud_close_btn"
                            action ToggleScreenVariable("show_help")
                            add "gui/icons/ic_info.png" at ui_icon_interactive(12)
                        use sys_hud_close_btn(Hide("_image_load_log"), _("Скрыть (F4)"))

                hbox:
                    xfill True
                    text _("Текстуры: [_tex_count] ([_tex_mb:.1f] МБ)") font UI_FONT_MEDIUM size 14 color UI_TEXT_PRIMARY
                    text _("Кэш: [_cache_pct:.0f]% ([_cache_mb:.1f] МБ)") font UI_FONT_MEDIUM size 14 color UI_TEXT_SECONDARY xalign 1.0

                bar:
                    value _cache_pct
                    range 100.0
                    xfill True
                    ysize 6
                    style "twilight_progress_bar"

                if _load_log:
                    use ui_section_divider()
                    for _when, _fn, _preload in _load_log:
                        hbox:
                            spacing 6
                            yalign 0.5
                            if _preload:
                                text "✔" font "DejaVuSans.woff2" size 13 color UI_STATUS_OK
                                text "[_fn!q]" font "DejaVuSans.woff2" size 13 color "#bbf7d0"
                            else:
                                text "✘" font "DejaVuSans.woff2" size 13 color UI_STATUS_DANGER
                                text "[_fn!q]" font "DejaVuSans.woff2" size 13 color "#fecdd3"

                if show_help:
                    use ui_section_divider()
                    text _("✔ предзагружено  •  ✘ синхронная загрузка  •  перетаскивайте мышью"):
                        font UI_FONT_BODY
                        size 12
                        color UI_TEXT_MUTED

    timer 12.0 action SetScreenVariable("show_help", False)


# ==============================================================================
# 3. ТЕКУЩИЙ ФАЙЛ И СТРОКА (_filename_and_line)
# ==============================================================================

screen _filename_and_line():
    layer config.interface_layer
    zorder 1500

    default help = True
    $ _fn, _ln = renpy.get_filename_line()
    timer 4.0 action SetScreenVariable("help", False)

    drag:
        draggable True
        focus_mask None
        xpos 18
        ypos 360

        frame:
            style "sys_hud_capsule"
            xminimum 260

            vbox:
                spacing 4
                xfill True
                hbox:
                    xfill True
                    yalign 0.5
                    spacing 8
                    button:
                        style "empty"
                        action EditFile(_fn, _ln)
                        text "[_fn!q]:[_ln]":
                            font "DejaVuSans.woff2"
                            size 15
                            color UI_ACCENT_ICE
                            hover_color "#ffffff"
                    hbox:
                        xalign 1.0
                        yalign 0.5
                        spacing 4
                        button:
                            style "sys_hud_close_btn"
                            action Function(sys_copy_to_clipboard, "{}:{}".format(_fn, _ln), _("Путь файла скопирован"))
                            add "gui/icons/ic_copy.png" at ui_icon_interactive(12)
                        use sys_hud_close_btn(Hide("_filename_and_line"))
                if help:
                    text _("Клик по пути — открыть в редакторе") font UI_FONT_BODY size 12 color UI_TEXT_MUTED


# ==============================================================================
# 4. ИНФОРМАЦИЯ О ПЕРЕВОДЕ (_translation_info)
# ==============================================================================

screen _translation_info():
    layer config.interface_layer
    zorder 1500

    default show_copy = False

    python:
        _tl_id = renpy.get_translation_identifier()
        _tl = renpy.get_translation_info()
        _fn, _ln = renpy.get_filename_line()

    drag:
        draggable True
        focus_mask None
        xpos 18
        ypos 450

        frame:
            style "sys_hud_capsule"
            xminimum 340
            xmaximum 680

            vbox:
                spacing 6
                xfill True

                hbox:
                    xfill True
                    yalign 0.5
                    spacing 8
                    add "gui/icons/ic_globe.png" at ui_icon_tf(16, UI_ACCENT_ICE)
                    text _("Локализация (TL Info)") font UI_FONT_BOLD size 15 color UI_ACCENT_ICE yalign 0.5
                    use sys_hud_close_btn(Hide("_translation_info"))

                if _tl_id:
                    button:
                        style "sys_terminal_row_btn"
                        padding (10, 5)
                        action [SetScreenVariable("show_copy", True), Function(sys_copy_to_clipboard, _tl_id, _("ID перевода скопирован"))]
                        text _("ID: [_tl_id!q]") font "DejaVuSans.woff2" size 14 color UI_TEXT_PRIMARY
                else:
                    text _("ID перевода: нет") font UI_FONT_BODY size 14 color UI_TEXT_MUTED

                hbox:
                    spacing 10
                    button:
                        style "empty"
                        action EditFile(_fn, _ln)
                        text "[_fn!q]:[_ln]" font "DejaVuSans.woff2" size 13 color UI_ACCENT_ICE hover_color "#ffffff"
                    if _tl and preferences.language:
                        button:
                            style "empty"
                            action EditFile(_tl.filename, _tl.linenumber)
                            text "→ [_tl.filename!q]:[_tl.linenumber]" font "DejaVuSans.woff2" size 13 color UI_STATUS_OK hover_color "#ffffff"

                if _tl and preferences.language and _tl.source:
                    use ui_section_divider()
                    for _src in _tl.source:
                        text "[_src!q]" font UI_FONT_BODY size 14 color UI_TEXT_SECONDARY

                if show_copy:
                    text _("ID скопирован в буфер обмена.") font UI_FONT_MEDIUM size 13 color UI_STATUS_OK


# ==============================================================================
# 5. СЧЁТЧИК ПРОГРЕССА ПРОЧТЕНИЯ (_progress — F2 / Shift+Alt+P)
# ==============================================================================

screen _progress():
    layer config.interface_layer
    zorder 1000

    $ _p_new = renpy.count_newly_seen_dialogue_blocks()
    $ _p_seen = renpy.count_seen_dialogue_blocks()
    $ _p_tot = max(1, renpy.count_dialogue_blocks())
    $ _p_pct = min(100.0, (float(_p_seen) / float(_p_tot)) * 100.0)

    drag:
        draggable True
        focus_mask None
        xpos 18
        ypos 680

        frame:
            style "sys_hud_capsule"
            xminimum 240

            vbox:
                spacing 5
                xfill True
                hbox:
                    xfill True
                    yalign 0.5
                    spacing 8
                    text _("Прогресс: [_p_seen]/[_p_tot]") font UI_FONT_BOLD size 15 color UI_TEXT_PRIMARY
                    text "(+[_p_new])" font UI_FONT_BOLD size 14 color UI_STATUS_OK
                    use sys_hud_close_btn(Hide("_progress"))
                bar:
                    value _p_seen
                    range _p_tot
                    xfill True
                    ysize 6
                    style "twilight_progress_bar"
                text "{:.1f}%".format(_p_pct) font UI_FONT_BODY size 13 color UI_ACCENT_ICE xalign 1.0


# ==============================================================================
# 6. ИНДИКАТОР АВТООЗВУЧКИ (_auto_voice)
# ==============================================================================

screen _auto_voice():
    layer config.interface_layer
    zorder 1500

    if _voice.auto_file:
        $ _av_ok = renpy.loadable(_voice.auto_file, directory="audio")
        frame:
            style "sys_hud_capsule"
            xalign 0.5
            ypos 12
            padding (14, 7)

            hbox:
                spacing 8
                yalign 0.5
                frame:
                    xsize 8
                    ysize 8
                    yalign 0.5
                    padding (0, 0)
                    background Solid(UI_STATUS_OK if _av_ok else UI_STATUS_DANGER)
                text "auto voice: [_voice.auto_file!sq]":
                    font "DejaVuSans.woff2"
                    size 14
                    color (UI_TEXT_PRIMARY if _av_ok else UI_STATUS_DANGER)
