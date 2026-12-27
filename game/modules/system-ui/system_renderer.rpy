################################################################################
## Semitone Resonance — Центр графики, рендерера и диагностики GPU
## Переработка _choose_renderer и _performance_warning («Сумеречная гортензия»)
##
## Совместимо с safe_mode (без обязательных шейдеров и тяжелых фонов).
################################################################################

init offset = 5

init 5 python:
    import os as _sys_ren_os

    def sys_get_renderer_diagnostics():
        """Безопасно собирает диагностику текущего рендерера и GPU."""
        info = {}
        try:
            raw = renpy.get_renderer_info()
            if isinstance(raw, dict):
                info = dict(raw)
        except Exception:
            info = {}

        try:
            phys_w, phys_h = renpy.get_physical_size()
        except Exception:
            phys_w, phys_h = config.screen_width, config.screen_height

        try:
            refresh = renpy.get_refresh_rate(precision=1)
        except Exception:
            refresh = None

        try:
            tex_bytes, tex_count = renpy.get_texture_size()
            tex_mb = tex_bytes / (1024.0 * 1024.0)
        except Exception:
            tex_count, tex_mb = 0, 0.0

        active_code = str(info.get("renderer", "unknown"))
        pref_code = str(getattr(_preferences, "renderer", "auto"))

        return {
            "active_code": active_code,
            "pref_code": pref_code,
            "gpu_vendor": str(info.get("gpu_vendor") or __("Не определено")),
            "gpu_name": str(info.get("gpu_name") or __("Стандартный адаптер")),
            "gpu_driver": str(info.get("gpu_driver_version") or __("Н/Д")),
            "resizable": bool(info.get("resizable", True)),
            "additive": bool(info.get("additive", True)),
            "model": bool(info.get("model", False)),
            "phys_w": int(phys_w),
            "phys_h": int(phys_h),
            "refresh": refresh,
            "tex_count": int(tex_count),
            "tex_mb": float(tex_mb),
            "safe_mode": sys_is_safe_mode(),
            "platform": str(getattr(renpy, "platform", "unknown")),
            "renpy_ver": str(getattr(renpy, "version_only", "8.x")),
            "game_ver": str(getattr(config, "version", "")),
        }

    def sys_renderer_human_name(code):
        names = {
            "auto": __("Автовыбор"),
            "gl2": "OpenGL 2 (GL2)",
            "angle2": "DirectX / ANGLE 2",
            "gles2": "OpenGL ES 2 (GLES2)",
            "sw": __("Программный (Software)"),
        }
        return names.get(str(code), str(code).upper())

    def sys_format_renderer_diagnostics_report():
        d = sys_get_renderer_diagnostics()
        refresh_str = __("{} Гц").format(int(round(d["refresh"]))) if d["refresh"] else "N/A"
        lines = [
            "```",
            "=== Semitone Resonance Graphics Diagnostics ===",
            "Game Version : {}".format(d["game_ver"]),
            "Ren'Py       : {} ({})".format(d["renpy_ver"], d["platform"]),
            "Safe Mode    : {}".format(d["safe_mode"]),
            "Active API   : {} ({})".format(d["active_code"], sys_renderer_human_name(d["active_code"])),
            "Selected API : {}".format(d["pref_code"]),
            "GPU Vendor   : {}".format(d["gpu_vendor"]),
            "GPU Name     : {}".format(d["gpu_name"]),
            "GPU Driver   : {}".format(d["gpu_driver"]),
            "Resolution   : {}x{} @ {}".format(d["phys_w"], d["phys_h"], refresh_str),
            "GL2 Models   : {} | Additive: {} | Resizable: {}".format(d["model"], d["additive"], d["resizable"]),
            "Textures     : {} ({:.1f} MB)".format(d["tex_count"], d["tex_mb"]),
            "FPS Cap      : {} | Powersave: {} | Tearing: {}".format(
                getattr(_preferences, "gl_framerate", None),
                getattr(_preferences, "gl_powersave", "auto"),
                getattr(_preferences, "gl_tearing", False),
            ),
            "Gamepad Mode : {}".format(getattr(_preferences, "pad_enabled", True)),
            "```",
        ]
        return "\n".join(lines)

    def sys_set_renderer_pref(code):
        _preferences.renderer = code
        renpy.save_persistent()
        sys_play_sfx("click")
        renpy.restart_interaction()

    def sys_reset_renderer_defaults():
        _preferences.renderer = "auto"
        _preferences.gl_framerate = None
        _preferences.gl_powersave = "auto"
        _preferences.gl_tearing = False
        _preferences.pad_enabled = True
        renpy.save_persistent()
        try:
            renpy.display_reset()
        except Exception:
            pass
        sys_play_sfx("confirm")
        sys_show_toast(_("Параметры графики сброшены к безопасным значениям"), tone="ok")
        renpy.restart_interaction()

    def sys_relaunch_game():
        renpy.save_persistent()
        if renpy.variant("pc"):
            renpy.quit(relaunch=True, status=0, save=False)
        else:
            renpy.quit(relaunch=False, status=0, save=False)

    def sys_read_log_tail(max_lines=36):
        candidates = []
        if getattr(config, "basedir", None):
            candidates.append(_sys_ren_os.path.join(config.basedir, "log.txt"))
        if getattr(config, "log", None):
            candidates.append(str(config.log))
        for p in candidates:
            try:
                if p and _sys_ren_os.path.isfile(p):
                    with open(p, "r", encoding="utf-8", errors="replace") as fh:
                        all_lines = fh.read().splitlines()
                    tail = all_lines[-max_lines:] if len(all_lines) > max_lines else all_lines
                    return "\n".join(tail) if tail else __("Файл log.txt пуст.")
            except Exception:
                continue
        return __("Файл log.txt пока не найден в папке игры.")


# ==============================================================================
# ЭКРАН ВЫБОРА ГРАФИЧЕСКОГО РЕНДЕРЕРА (Shift+G / safe_mode / Настройки -> Экран)
# ==============================================================================

screen _choose_renderer():
    layer config.interface_layer
    zorder 1500
    modal True

    default _initial_renderer = getattr(_preferences, "renderer", "auto")
    default _popup = None

    on "show" action Function(sys_play_sfx, "panel_open")

    python:
        _diag = sys_get_renderer_diagnostics()
        _safe_mode = _diag["safe_mode"]
        _cur_pref = getattr(_preferences, "renderer", "auto")
        _active_api = _diag["active_code"]
        _needs_restart = (_cur_pref != _initial_renderer) or (
            _cur_pref != "auto" and _cur_pref != _active_api
        )

        _has_gl = False
        _has_gles = False
        _has_angle = False
        if renpy.android or renpy.ios or renpy.emscripten:
            _has_gles = True
        elif renpy.windows:
            _has_gl = True
            _has_angle = True
        elif renpy.macintosh:
            _has_gl = True
        elif renpy.linux:
            _has_gl = True
            _has_gles = True
        else:
            _has_gl = True
            _has_gles = True

        _cur_fps = getattr(_preferences, "gl_framerate", None)
        _cur_powersave = getattr(_preferences, "gl_powersave", "auto")
        _cur_tearing = bool(getattr(_preferences, "gl_tearing", False))
        _cur_pad = getattr(_preferences, "pad_enabled", True)
        _refresh_txt = (__("{} Гц").format(int(round(_diag["refresh"]))) if _diag["refresh"] else "—")

    use sys_backdrop(dim_alpha=0.74, safe_fallback=True)

    fixed:
        align (0.5, 0.5)
        xsize 1420
        ysize 920
        at (twilight_panel_in if sys_gpu_anim_enabled() else None)

        # Основная стеклянная панель
        fixed:
            xpos 0
            ypos 0
            xsize 1420
            ysize 854

            frame:
                background sys_safe_panel_bg()
                xfill True
                yfill True
                padding (40, 26)

                fixed:
                    xfill True
                    yfill True

                    # Шапка
                    vbox:
                        xpos 0
                        ypos 0
                        xfill True
                        spacing 12

                        hbox:
                            xfill True
                            yalign 0.5

                            frame:
                                background None
                                padding (UI_HEADER_FLOWER_PAD, 0, 0, 0)
                                yalign 0.5
                                hbox:
                                    spacing 14
                                    yalign 0.5
                                    add "gui/icons/ic_gpu.png" at ui_icon_tf(30, UI_ACCENT_ICE)
                                    text _("Графический рендерер и производительность"):
                                        style "twilight_title_text"
                                        size 34
                                        text_align 0.0

                            hbox:
                                xalign 1.0
                                yalign 0.5
                                spacing 10

                                if _safe_mode:
                                    use sys_status_pill(_("БЕЗОПАСНЫЙ РЕЖИМ"), tone="warn", text_size=15)

                                use sys_status_pill(sys_renderer_human_name(_active_api), tone="ok" if _active_api != "sw" else "danger", text_size=15)

                                button:
                                    style "twilight_mini_btn"
                                    ysize 38
                                    action SetScreenVariable("_popup", "diag")
                                    tooltip _("Открыть подробную сводку видеокарты, драйвера и текстур")
                                    hbox:
                                        spacing 8
                                        yalign 0.5
                                        add "gui/icons/ic_info.png" at ui_icon_interactive(17)
                                        text _("Диагностика GPU") style "twilight_mini_btn_text" size 16

                        use ui_section_divider()

                    # Контентная область
                    viewport:
                        xpos 0
                        ypos 74
                        xfill True
                        ysize 726
                        scrollbars "vertical"
                        mousewheel True
                        draggable True
                        side_spacing 12

                        vbox:
                            spacing 14
                            xfill True

                            # Компактная информационная строка адаптера
                            frame:
                                style "twilight_card"
                                padding (20, 12)
                                hbox:
                                    xfill True
                                    yalign 0.5
                                    spacing 16

                                    vbox:
                                        spacing 2
                                        yalign 0.5
                                        text "[_diag['gpu_name']!q]":
                                            font UI_FONT_SEMIBOLD
                                            size 19
                                            color UI_TEXT_PRIMARY
                                        text _("Окно: [_diag['phys_w']]×[_diag['phys_h']]  •  Частота: [_refresh_txt]  •  Текстуры: [_diag['tex_count']] ([_diag['tex_mb']:.1f] МБ)"):
                                            font UI_FONT_BODY
                                            size 16
                                            color UI_TEXT_MUTED

                                    if _needs_restart:
                                        frame:
                                            xalign 1.0
                                            yalign 0.5
                                            background Solid(UI_STATUS_WARN_BG)
                                            padding (14, 7)
                                            hbox:
                                                spacing 8
                                                yalign 0.5
                                                add "gui/icons/ic_refresh.png" at ui_icon_tf(17, UI_STATUS_WARN)
                                                text _("Требуется перезапуск для смены API"):
                                                    font UI_FONT_BOLD
                                                    size 16
                                                    color UI_STATUS_WARN

                            # Две сбалансированные колонки
                            hbox:
                                spacing 20
                                xfill True

                                # ------------------------------------------------------
                                # ЛЕВАЯ КОЛОНКА: Выбор графического API
                                # ------------------------------------------------------
                                vbox:
                                    xsize 648
                                    spacing 14

                                    frame:
                                        style "twilight_card"
                                        vbox:
                                            spacing 10
                                            xfill True

                                            hbox:
                                                xfill True
                                                yalign 0.5
                                                text _("Графический API (Рендерер)") style "twilight_section_title"
                                                text _("Применяется при запуске") style "twilight_hint_text" xalign 1.0 yalign 0.5

                                            use _sys_renderer_option_card(
                                                "auto",
                                                _("Автовыбор (Рекомендуется)"),
                                                _("Ren'Py автоматически подбирает наиболее стабильный и быстрый рендерер для вашей ОС."),
                                                _cur_pref,
                                                _active_api,
                                                is_recommended=True
                                            )

                                            if _has_gl:
                                                use _sys_renderer_option_card(
                                                    "gl2",
                                                    "OpenGL 2 (GL2)",
                                                    _("Нативный аппаратный OpenGL. Оптимален для современных видеокарт на Windows, Linux и macOS."),
                                                    _cur_pref,
                                                    _active_api
                                                )

                                            if _has_angle:
                                                use _sys_renderer_option_card(
                                                    "angle2",
                                                    "DirectX / ANGLE 2",
                                                    _("Трансляция графики через Direct3D на Windows. Решает проблемы с устаревшими OpenGL-драйверами и артефактами."),
                                                    _cur_pref,
                                                    _active_api
                                                )

                                            if _has_gles:
                                                use _sys_renderer_option_card(
                                                    "gles2",
                                                    "OpenGL ES 2 (GLES2)",
                                                    _("Облегчённый мобильный и встраиваемый профиль OpenGL ES. Полезен на некоторых Linux-драйверах и мобильных GPU."),
                                                    _cur_pref,
                                                    _active_api
                                                )

                                    # Информационная заметка о применении
                                    frame:
                                        style "twilight_inset_frame"
                                        xfill True
                                        hbox:
                                            spacing 12
                                            yalign 0.5
                                            add "gui/icons/ic_info.png" at ui_icon_tf(20, UI_ACCENT_ICE)
                                            text _("Если игра некорректно отображает шейдеры или мерцает, переключитесь между GL2 и ANGLE 2, затем перезапустите игру."):
                                                font UI_FONT_BODY
                                                size 16
                                                color UI_TEXT_SECONDARY

                                # ------------------------------------------------------
                                # ПРАВАЯ КОЛОНКА: Производительность и Геймпад
                                # ------------------------------------------------------
                                vbox:
                                    xsize 648
                                    spacing 14

                                    frame:
                                        style "twilight_card"
                                        vbox:
                                            spacing 12
                                            xfill True

                                            hbox:
                                                xfill True
                                                yalign 0.5
                                                text _("Кадры и синхронизация") style "twilight_section_title"
                                                text _("Применяется сразу") style "twilight_hint_text" xalign 1.0 yalign 0.5

                                            # Частота кадров
                                            vbox:
                                                spacing 6
                                                xfill True
                                                text _("Ограничение FPS") font UI_FONT_MEDIUM size 18 color UI_TEXT_PRIMARY
                                                hbox:
                                                    spacing 10
                                                    xfill True
                                                    button:
                                                        xsize 194
                                                        ysize 44
                                                        style "twilight_chip_btn"
                                                        selected (_cur_fps is None)
                                                        action Preference("gl framerate", None)
                                                        tooltip _("Синхронизировать частоту кадров с частотой монитора")
                                                        text _("Экран") style "twilight_chip_text" size 17
                                                    button:
                                                        xsize 194
                                                        ysize 44
                                                        style "twilight_chip_btn"
                                                        selected (_cur_fps == 60)
                                                        action Preference("gl framerate", 60)
                                                        tooltip _("Ограничить до 60 кадров в секунду")
                                                        text "60 FPS" style "twilight_chip_text" size 17
                                                    button:
                                                        xsize 194
                                                        ysize 44
                                                        style "twilight_chip_btn"
                                                        selected (_cur_fps == 30)
                                                        action Preference("gl framerate", 30)
                                                        tooltip _("Экономичный лимит 30 кадров в секунду")
                                                        text "30 FPS" style "twilight_chip_text" size 17

                                            # Энергосбережение
                                            vbox:
                                                spacing 6
                                                xfill True
                                                text _("Энергосбережение (Powersave)") font UI_FONT_MEDIUM size 18 color UI_TEXT_PRIMARY
                                                hbox:
                                                    spacing 10
                                                    xfill True
                                                    button:
                                                        xsize 194
                                                        ysize 44
                                                        style "twilight_chip_btn"
                                                        selected (_cur_powersave == "auto")
                                                        action Preference("gl powersave", "auto")
                                                        tooltip _("Автоматически экономить заряд на ноутбуках и мобильных устройствах")
                                                        text _("Авто") style "twilight_chip_text" size 17
                                                    button:
                                                        xsize 194
                                                        ysize 44
                                                        style "twilight_chip_btn"
                                                        selected (_cur_powersave is True)
                                                        action Preference("gl powersave", True)
                                                        tooltip _("Всегда снижать FPS при статичном кадре")
                                                        text _("Вкл") style "twilight_chip_text" size 17
                                                    button:
                                                        xsize 194
                                                        ysize 44
                                                        style "twilight_chip_btn"
                                                        selected (_cur_powersave is False)
                                                        action Preference("gl powersave", False)
                                                        tooltip _("Всегда удерживать максимальную частоту обновления")
                                                        text _("Выкл") style "twilight_chip_text" size 17

                                            # Разрывы кадров / VSync
                                            vbox:
                                                spacing 6
                                                xfill True
                                                text _("Разрывы кадров (Tearing / VSync)") font UI_FONT_MEDIUM size 18 color UI_TEXT_PRIMARY
                                                hbox:
                                                    spacing 10
                                                    xfill True
                                                    button:
                                                        xsize 296
                                                        ysize 44
                                                        style "twilight_chip_btn"
                                                        selected (not _cur_tearing)
                                                        action Preference("gl tearing", False)
                                                        tooltip _("Рекомендуется: вертикальная синхронизация без разрывов изображения")
                                                        text _("Выкл (VSync)") style "twilight_chip_text" size 17
                                                    button:
                                                        xsize 296
                                                        ysize 44
                                                        style "twilight_chip_btn"
                                                        selected _cur_tearing
                                                        action Preference("gl tearing", True)
                                                        tooltip _("Разрешить разрывы кадров для минимальной задержки вывода")
                                                        text _("Вкл (без VSync)") style "twilight_chip_text" size 17

                                    # Карточка контроллера / геймпада
                                    frame:
                                        style "twilight_card"
                                        vbox:
                                            spacing 12
                                            xfill True

                                            hbox:
                                                xfill True
                                                yalign 0.5
                                                text _("Контроллер и геймпад") style "twilight_section_title"
                                                text (_("Подключён") if GamepadExists(developer=False) else _("Не найден")):
                                                    font UI_FONT_BOLD
                                                    size 16
                                                    color (UI_STATUS_OK if GamepadExists(developer=False) else UI_TEXT_MUTED)
                                                    xalign 1.0
                                                    yalign 0.5

                                            hbox:
                                                spacing 10
                                                xfill True
                                                button:
                                                    xsize 194
                                                    ysize 44
                                                    style "twilight_chip_btn"
                                                    selected (_cur_pad is True)
                                                    action [SetField(_preferences, "pad_enabled", True), Function(renpy.save_persistent)]
                                                    tooltip _("Стандартная поддержка контроллеров со списком совместимости")
                                                    text _("Вкл") style "twilight_chip_text" size 17
                                                button:
                                                    xsize 226
                                                    ysize 44
                                                    style "twilight_chip_btn"
                                                    selected (_cur_pad == "all")
                                                    action [SetField(_preferences, "pad_enabled", "all"), Function(renpy.save_persistent)]
                                                    tooltip _("Разрешить все USB/Bluetooth контроллеры без фильтра блок-листа")
                                                    text _("Без блок-листа") style "twilight_chip_text" size 17
                                                button:
                                                    xsize 162
                                                    ysize 44
                                                    style "twilight_chip_btn"
                                                    selected (_cur_pad is False)
                                                    action [SetField(_preferences, "pad_enabled", False), Function(renpy.save_persistent)]
                                                    tooltip _("Полностью отключить ввод с геймпада")
                                                    text _("Выкл") style "twilight_chip_text" size 17

                                            button:
                                                xfill True
                                                ysize 46
                                                style "twilight_mini_btn"
                                                action ui.invokesinnewcontext(_gamepad.calibrate)
                                                tooltip _("Открыть мастер калибровки и live-тестер кнопок геймпада")
                                                hbox:
                                                    align (0.5, 0.5)
                                                    spacing 10
                                                    add "gui/icons/ic_gamepad.png" at ui_icon_interactive(20)
                                                    text _("Хаб и калибровка геймпада") style "twilight_mini_btn_text" size 18

            if renpy.loadable("gui/theme/hydrangea_corner_tl.png"):
                use ui_panel_hydrangeas(tl_size=132, br_size=104)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 872
            xsize 1420
            ysize 48

            hbox:
                spacing 12
                yalign 0.5
                button:
                    style "twilight_mini_btn"
                    ysize 42
                    padding (14, 6)
                    action SetScreenVariable("_popup", "reset")
                    tooltip _("Вернуть автовыбор рендерера и стандартные параметры производительности")
                    hbox:
                        spacing 8
                        yalign 0.5
                        add "gui/icons/ic_reset.png" at ui_icon_interactive(17)
                        text _("Сбросить по умолчанию") style "twilight_mini_btn_text" size 17

            hbox:
                xalign 1.0
                yalign 0.5
                spacing 12

                if _needs_restart or _safe_mode:
                    button:
                        style "twilight_button_ok"
                        xsize 280
                        ysize 44
                        action SetScreenVariable("_popup", "restart")
                        hbox:
                            align (0.5, 0.5)
                            spacing 8
                            add "gui/icons/ic_refresh.png" at ui_icon_tf(18, "#ecfdf5")
                            text _("Применить и перезапустить") style "twilight_button_ok_text" size 18

                button:
                    style "twilight_button_danger"
                    xsize 165
                    ysize 44
                    action SetScreenVariable("_popup", "quit")
                    text _("Выйти") style "twilight_button_danger_text" size 18

                if not _safe_mode:
                    button:
                        style "twilight_button_secondary"
                        xsize 180
                        ysize 44
                        action (SetScreenVariable("_popup", "unsaved_return") if _needs_restart else [Function(sys_play_sfx, "panel_close"), Return(0)])
                        text _("Вернуться") style "twilight_button_secondary_text" size 18

    # ==========================================================================
    # ВСТРОЕННЫЕ POP-UP'Ы ЦЕНТРА ГРАФИКИ
    # ==========================================================================

    if _popup == "diag":
        use sys_modal_popup(
            _("Диагностика видеокарты и системы"),
            icon="gui/icons/ic_gpu.png",
            tone="info",
            width=860,
            height=620,
            close_action=SetScreenVariable("_popup", None),
            subtitle=_("Подробные сведения о текущем бэкенде вывода для отладки и баг-репортов")
        ):
            viewport:
                xfill True
                ysize 360
                scrollbars "vertical"
                mousewheel True
                draggable True
                side_spacing 10

                vbox:
                    spacing 8
                    xfill True

                    use _sys_diag_row(_("Активный рендерер"), "{} ({})".format(sys_renderer_human_name(_diag["active_code"]), _diag["active_code"]))
                    use _sys_diag_row(_("Выбран для запуска"), sys_renderer_human_name(_diag["pref_code"]))
                    use _sys_diag_row(_("Видеокарта (GPU)"), _diag["gpu_name"])
                    use _sys_diag_row(_("Производитель GPU"), _diag["gpu_vendor"])
                    use _sys_diag_row(_("Версия драйвера"), _diag["gpu_driver"])
                    use _sys_diag_row(_("Окно и частота"), "{}×{}  •  {}".format(_diag["phys_w"], _diag["phys_h"], _refresh_txt))
                    use _sys_diag_row(_("Текстуры в памяти"), __("{} шт. ({:.1f} МБ)").format(_diag["tex_count"], _diag["tex_mb"]))
                    use _sys_diag_row(_("Возможности GL2"), __("Модели: {}  •  Аддитивный бленд: {}  •  Ресайз: {}").format(
                        __("Да") if _diag["model"] else __("Нет"),
                        __("Да") if _diag["additive"] else __("Нет"),
                        __("Да") if _diag["resizable"] else __("Нет")
                    ))
                    use _sys_diag_row(_("Версия игры / Ren'Py"), "{}  •  Ren'Py {} ({})".format(_diag["game_ver"], _diag["renpy_ver"], _diag["platform"]))

            hbox:
                xalign 0.5
                spacing 16
                button:
                    style "twilight_button"
                    xsize 290
                    ysize 48
                    action Function(sys_copy_to_clipboard, sys_format_renderer_diagnostics_report(), _("Тех-отчёт GPU скопирован в буфер обмена"))
                    hbox:
                        align (0.5, 0.5)
                        spacing 10
                        add "gui/icons/ic_copy.png" at ui_icon_tf(19, "#ffffff")
                        text _("Копировать отчёт") style "twilight_button_text" size 19

                textbutton _("Закрыть"):
                    style "twilight_button_secondary"
                    xsize 180
                    ysize 48
                    action SetScreenVariable("_popup", None)

    elif _popup == "reset":
        use sys_modal_popup(
            _("Сбросить настройки графики?"),
            icon="gui/icons/ic_reset.png",
            tone="warn",
            width=720,
            close_action=SetScreenVariable("_popup", None)
        ):
            text _("Рендерер будет возвращён на «Автовыбор», ограничение FPS — на частоту экрана, энергосбережение — на «Авто», VSync — включён, геймпад — включён."):
                font UI_FONT_BODY
                size 19
                color UI_TEXT_SECONDARY
                text_align 0.5
                xalign 0.5

            null height 6

            hbox:
                xalign 0.5
                spacing 18
                textbutton _("Да, сбросить"):
                    style "twilight_button_ok"
                    xsize 220
                    ysize 48
                    action [Function(sys_reset_renderer_defaults), SetScreenVariable("_popup", None)]
                textbutton _("Отмена"):
                    style "twilight_button_secondary"
                    xsize 180
                    ysize 48
                    action SetScreenVariable("_popup", None)

    elif _popup == "restart":
        use sys_modal_popup(
            _("Перезапустить игру сейчас?"),
            icon="gui/icons/ic_refresh.png",
            tone="ok",
            width=740,
            close_action=SetScreenVariable("_popup", None)
        ):
            $ _target_api_name = sys_renderer_human_name(_cur_pref)
            text _("Новый графический API ([_target_api_name!q]) вступит в силу после перезапуска. Несохранённый игровой прогресс будет потерян."):
                font UI_FONT_BODY
                size 19
                color UI_TEXT_SECONDARY
                text_align 0.5
                xalign 0.5

            null height 6

            hbox:
                xalign 0.5
                spacing 16
                textbutton _("Перезапустить сейчас"):
                    style "twilight_button_ok"
                    xsize 260
                    ysize 48
                    action Function(sys_relaunch_game)
                textbutton _("Просто выйти"):
                    style "twilight_button_danger"
                    xsize 180
                    ysize 48
                    action [Function(renpy.save_persistent), Quit(confirm=False)]
                textbutton _("Отмена"):
                    style "twilight_button_secondary"
                    xsize 150
                    ysize 48
                    action SetScreenVariable("_popup", None)

    elif _popup == "quit":
        use sys_modal_popup(
            _("Выход из игры"),
            icon="gui/icons/ic_warning.png",
            tone="danger",
            width=680,
            close_action=SetScreenVariable("_popup", None)
        ):
            text _("Закрыть игру сейчас? Выбранные настройки графики будут сохранены для следующего запуска."):
                font UI_FONT_BODY
                size 19
                color UI_TEXT_SECONDARY
                text_align 0.5
                xalign 0.5

            null height 6

            hbox:
                xalign 0.5
                spacing 18
                textbutton _("Да, выйти"):
                    style "twilight_button_danger"
                    xsize 210
                    ysize 48
                    action [Function(renpy.save_persistent), Quit(confirm=False)]
                textbutton _("Отмена"):
                    style "twilight_button_secondary"
                    xsize 180
                    ysize 48
                    action SetScreenVariable("_popup", None)

    elif _popup == "unsaved_return":
        use sys_modal_popup(
            _("Рендерер ещё не применён"),
            icon="gui/icons/ic_info.png",
            tone="warn",
            width=760,
            close_action=SetScreenVariable("_popup", None)
        ):
            $ _target_api_name = sys_renderer_human_name(_cur_pref)
            text _("Вы выбрали «[_target_api_name!q]». Настройка уже сохранена, но активируется только после перезапуска игры."):
                font UI_FONT_BODY
                size 19
                color UI_TEXT_SECONDARY
                text_align 0.5
                xalign 0.5

            null height 6

            hbox:
                xalign 0.5
                spacing 14
                textbutton _("Перезапустить сейчас"):
                    style "twilight_button_ok"
                    xsize 245
                    ysize 48
                    action Function(sys_relaunch_game)
                textbutton _("Применить позже"):
                    style "twilight_button"
                    xsize 220
                    ysize 48
                    action [Function(renpy.save_persistent), Return(0)]
                textbutton _("Остаться"):
                    style "twilight_button_secondary"
                    xsize 145
                    ysize 48
                    action SetScreenVariable("_popup", None)

    if _popup is None and not _safe_mode:
        key "game_menu" action (SetScreenVariable("_popup", "unsaved_return") if _needs_restart else [Function(sys_play_sfx, "panel_close"), Return(0)])

    use sys_tooltip_overlay
    use sys_inline_toast


screen _sys_renderer_option_card(code, title, desc, selected_code, active_code, is_recommended=False):
    $ _is_sel = (selected_code == code)
    $ _is_active = (active_code == code)
    button:
        xfill True
        style "twilight_chip_btn"
        selected _is_sel
        padding (16, 12)
        action Function(sys_set_renderer_pref, code)

        hbox:
            xfill True
            yalign 0.5
            spacing 14

            frame:
                xsize 4
                ysize 44
                yalign 0.5
                padding (0, 0)
                background (Solid(UI_ACCENT_ICE) if _is_sel else Solid("#3d5a8044"))

            vbox:
                xfill True
                yalign 0.5
                spacing 3

                hbox:
                    xfill True
                    yalign 0.5
                    spacing 10
                    text title:
                        font UI_FONT_SEMIBOLD
                        size 19
                        color (UI_TEXT_PRIMARY if _is_sel else UI_TEXT_SECONDARY)
                    hbox:
                        xalign 1.0
                        yalign 0.5
                        spacing 6
                        if _is_active:
                            use sys_status_pill(_("Активен сейчас"), tone="ok", text_size=13)
                        elif _is_sel:
                            use sys_status_pill(_("Выбран"), tone="info", text_size=13)

                text desc:
                    font UI_FONT_BODY
                    size 15
                    color UI_TEXT_MUTED


screen _sys_diag_row(k, v):
    frame:
        style "sys_terminal_inset"
        padding (14, 9)
        hbox:
            xfill True
            yalign 0.5
            spacing 16
            text k font UI_FONT_SEMIBOLD size 17 color UI_ACCENT_ICE xminimum 250
            text "[v!q]" font UI_FONT_BODY size 17 color UI_TEXT_PRIMARY xalign 1.0 text_align 1.0


# ==============================================================================
# ЭКРАН ПРЕДУПРЕЖДЕНИЯ О ПРОИЗВОДИТЕЛЬНОСТИ ГРАФИКИ (_performance_warning)
# ==============================================================================

screen _performance_warning(problem="sw", allow_continue=True, url=None, preview_mode=False):
    layer config.interface_layer
    zorder 1520
    modal True

    default _pw_popup = None

    on "show" action Function(sys_play_sfx, "panel_open")
    use sys_backdrop(dim_alpha=0.80, safe_fallback=True)

    fixed:
        align (0.5, 0.5)
        xsize 960
        ysize 660
        at (twilight_panel_in if sys_gpu_anim_enabled() else None)

        frame:
            background sys_safe_panel_bg()
            xfill True
            yfill True
            padding (44, 32)

            vbox:
                spacing 16
                xfill True
                yalign 0.5

                hbox:
                    xalign 0.5
                    yalign 0.5
                    spacing 14
                    add "gui/icons/ic_warning.png" at ui_icon_tf(32, UI_STATUS_WARN)
                    text _("Предупреждение о графике и производительности"):
                        font UI_FONT_DISPLAY_BOLD
                        size 32
                        color UI_STATUS_WARN
                        yalign 0.5

                use ui_section_divider(width=680)

                frame:
                    style "twilight_card_danger"
                    padding (22, 16)
                    vbox:
                        spacing 8
                        xfill True
                        if problem == "sw":
                            text _("Игра запущена в программном режиме рендеринга (Software).") font UI_FONT_BOLD size 20 color "#ffe4e6"
                        elif problem == "gl2":
                            text _("Для этой игры требуется аппаратное ускорение GL2, которое не удалось инициализировать.") font UI_FONT_BOLD size 20 color "#ffe4e6"
                        else:
                            text _("Обнаружена проблема с отображением графики: [problem!q].") font UI_FONT_BOLD size 20 color "#ffe4e6"

                        text _("Возможно, графические драйверы устарели или работают некорректно. Это может вызывать низкий FPS, мерцание или сбои шейдеров."):
                            font UI_FONT_BODY
                            size 18
                            color UI_TEXT_SECONDARY

                frame:
                    style "twilight_inset_frame"
                    xfill True
                    hbox:
                        xfill True
                        yalign 0.5
                        spacing 14
                        vbox:
                            spacing 4
                            text _("Подробности диагностики записаны в файл log.txt.") font UI_FONT_MEDIUM size 17 color UI_TEXT_PRIMARY
                            if url:
                                text _("Инструкции по решению проблем доступны в {a=[url]}документации Ren'Py{/a}."):
                                    font UI_FONT_BODY
                                    size 16
                                    color UI_TEXT_SECONDARY
                        button:
                            style "twilight_mini_btn"
                            xalign 1.0
                            yalign 0.5
                            action SetScreenVariable("_pw_popup", "log")
                            hbox:
                                spacing 8
                                yalign 0.5
                                add "gui/icons/ic_eye.png" at ui_icon_interactive(17)
                                text _("Просмотр log.txt") style "twilight_mini_btn_text" size 16

                vbox:
                    spacing 10
                    xfill True

                    button:
                        style "twilight_button"
                        xfill True
                        ysize 50
                        action (SetScreenVariable("_pw_popup", None) if preview_mode else Jump("_choose_renderer"))
                        hbox:
                            align (0.5, 0.5)
                            spacing 10
                            add "gui/icons/ic_gpu.png" at ui_icon_tf(20, "#ffffff")
                            text _("Изменить параметры рендерера") style "twilight_button_text" size 19

                    if allow_continue:
                        hbox:
                            spacing 14
                            xfill True
                            textbutton _("Продолжить (напоминать снова)"):
                                style "twilight_button_secondary"
                                xsize 430
                                ysize 48
                                action (Hide("_performance_warning") if preview_mode else Return(True))
                            textbutton _("Продолжить (больше не показывать)"):
                                style "twilight_button_secondary"
                                xsize 428
                                ysize 48
                                action (Hide("_performance_warning") if preview_mode else Return(False))

                    hbox:
                        xalign 0.5
                        spacing 16
                        if preview_mode:
                            textbutton _("Закрыть предпросмотр"):
                                style "twilight_button_secondary"
                                xsize 280
                                ysize 46
                                action Hide("_performance_warning")
                        else:
                            textbutton _("Выйти из игры"):
                                style "twilight_button_danger"
                                xsize 240
                                ysize 46
                                action Quit(confirm=False)

        if renpy.loadable("gui/theme/hydrangea_corner_tl.png"):
            use ui_panel_hydrangeas(tl_size=128, br_size=98)

    if _pw_popup == "log":
        $ _log_tail = sys_read_log_tail(36)
        use sys_modal_popup(
            _("Фрагмент log.txt (последние строки)"),
            icon="gui/icons/ic_terminal.png",
            tone="info",
            width=1020,
            height=640,
            close_action=SetScreenVariable("_pw_popup", None)
        ):
            frame:
                style "sys_terminal_code_frame"
                ysize 410
                viewport:
                    xfill True
                    yfill True
                    scrollbars "both"
                    mousewheel True
                    draggable True
                    yinitial 1.0
                    text _log_tail substitute False safe True font UI_FONT_BODY size 15 color UI_TEXT_SECONDARY

            hbox:
                xalign 0.5
                spacing 16
                button:
                    style "twilight_button"
                    xsize 260
                    ysize 46
                    action Function(sys_copy_to_clipboard, _log_tail, _("Фрагмент log.txt скопирован"))
                    hbox:
                        align (0.5, 0.5)
                        spacing 8
                        add "gui/icons/ic_copy.png" at ui_icon_tf(18, "#ffffff")
                        text _("Копировать лог") style "twilight_button_text" size 18
                textbutton _("Закрыть"):
                    style "twilight_button_secondary"
                    xsize 160
                    ysize 46
                    action SetScreenVariable("_pw_popup", None)

    if preview_mode and _pw_popup is None:
        key "game_menu" action Hide("_performance_warning")

    use sys_tooltip_overlay
    use sys_inline_toast
