################################################################################
## Semitone Resonance — Консоль «Сумеречный терминал» и Watch HUD
## Переработка _console (Shift+O) и _trace_screen
## Уровень 2 (Терминал / Нижняя шторка) + Уровень 3 (Стеклянная HUD-капсула)
################################################################################

init offset = 5

default persistent._sys_console_compact = False

style sys_console_prompt is text:
    font "DejaVuSans.woff2"
    size 18
    color UI_ACCENT_ICE
    bold True
    minwidth 28
    textalign 1.0

style sys_console_input_text is text:
    font "DejaVuSans.woff2"
    size 18
    color UI_TEXT_PRIMARY
    adjust_spacing False
    font_features { "liga": False, "clig": False }

style sys_console_cmd_text is text:
    font "DejaVuSans.woff2"
    size 17
    color UI_ACCENT_ICE

style sys_console_res_text is text:
    font "DejaVuSans.woff2"
    size 16
    color UI_TEXT_PRIMARY

style sys_console_err_text is text:
    font "DejaVuSans.woff2"
    size 16
    color UI_STATUS_DANGER

style sys_console_sys_text is text:
    font UI_FONT_BODY
    size 16
    color UI_TEXT_MUTED

init 5 python:
    def is_console_unlocked():
        """Разрешает консоль в dev-режиме или при наличии ачивки 'konami_code'."""
        if config.developer:
            return True
        try:
            if callable(getattr(store, "has_achievement", None)):
                return bool(has_achievement("konami_code"))
            ach_map = getattr(persistent, "achievements", None)
            return bool(isinstance(ach_map, dict) and "konami_code" in ach_map)
        except Exception:
            return False

    def sync_konami_console_access():
        """
        Синхронизирует config.console и экземпляр _console.console с наличием
        ачивки 'konami_code' (работает как на старте до init 1701, так и в рантайме
        сразу после ввода кода Konami без перезапуска игры).
        """
        unlocked = is_console_unlocked()
        if unlocked:
            config.console = True
            if not renpy.is_init_phase():
                try:
                    if getattr(_console, "console", None) is None:
                        _console.console = _console.DebugConsole()
                except Exception:
                    pass
        elif not config.developer:
            config.console = False
            if not renpy.is_init_phase():
                try:
                    _console.console = None
                    if getattr(_console, "traced_expressions", None):
                        _console.traced_expressions[:] = []
                    if "_trace_screen" in config.always_shown_screens:
                        config.always_shown_screens.remove("_trace_screen")
                    if renpy.get_screen("_trace_screen"):
                        renpy.hide_screen("_trace_screen")
                except Exception:
                    pass
        return unlocked

    def _sys_console_watch_after_load():
        try:
            if is_console_unlocked() and getattr(_console, "traced_expressions", None):
                renpy.show_screen("_trace_screen")
        except Exception:
            pass

    if _sys_console_watch_after_load not in config.after_load_callbacks:
        config.after_load_callbacks.append(_sys_console_watch_after_load)

    sync_konami_console_access()

    def sys_console_toggle_compact():
        persistent._sys_console_compact = not bool(getattr(persistent, "_sys_console_compact", False))
        renpy.save_persistent()
        sys_play_sfx("tab")
        renpy.restart_interaction()

    def sys_console_toggle_short():
        persistent._console_short = not bool(getattr(persistent, "_console_short", True))
        renpy.save_persistent()
        sys_play_sfx("click")
        sys_show_toast(
            _("Режим вывода: краткий (short)") if persistent._console_short else _("Режим вывода: полный (long)"),
            tone="info",
            duration=1.8
        )
        renpy.restart_interaction()

    def sys_console_toggle_escape():
        persistent._console_unicode_escaping = not bool(getattr(persistent, "_console_unicode_escaping", False))
        renpy.save_persistent()
        sys_play_sfx("click")
        sys_show_toast(
            _("Unicode-экранирование включено") if persistent._console_unicode_escaping else _("Unicode отображается напрямую (UTF-8)"),
            tone="info",
            duration=1.8
        )
        renpy.restart_interaction()

    def sys_console_insert_command(cmd):
        """Подставляет команду в поле ввода консоли без немедленного запуска."""
        c = getattr(_console, "console", None)
        if c is not None:
            c.lines = str(cmd).split("\n")
            sys_play_sfx("click")
            renpy.jump("_console")

    def sys_console_clear_history():
        c = getattr(_console, "console", None)
        if c is not None:
            c.history[:] = []
            try:
                c.backup()
            except Exception:
                pass
            sys_play_sfx("confirm")
            sys_show_toast(_("История консоли очищена"), tone="ok")
            renpy.restart_interaction()

    def sys_console_copy_history(history):
        parts = []
        for he in history:
            if he.command is not None:
                parts.append("> " + str(he.command))
            if he.result is not None:
                parts.append(str(he.result))
        full = "\n".join(parts)
        if not full.strip():
            sys_show_toast(_("История консоли пуста"), tone="muted")
            return
        sys_copy_to_clipboard(full, _("Весь лог консоли скопирован"))

    def sys_console_get_help_commands():
        out = []
        cmds = getattr(config, "console_commands", {}) or {}
        for k in sorted(cmds.keys()):
            fn = cmds[k]
            hp = getattr(fn, "help", None)
            if hp is None:
                continue
            out.append((k, __(hp)))
        return out

    def sys_console_get_snippets():
        """Готовые быстрые сниппеты для отладки Semitone Resonance."""
        mgmt_items = [
            (_("Справка по командам"), "help", _("Вывести встроенную справку Ren'Py")),
            (_("Снять все watch"), "unwatchall", _("Очистить список отслеживаемых выражений")),
        ]
        if config.developer:
            mgmt_items.insert(0, (_("Перезагрузить скрипты"), "reload", _("Мгновенный reload (Shift+R)")))

        return [
            (
                _("Состояние сцены и аудио"),
                [
                    (_("Текущий файл и строка"), "renpy.get_filename_line()", _("Показать активный скрипт и номер строки")),
                    (_("Стек вызовов (stack)"), "stack", _("Вывести стек возврата Ren'Py")),
                    (_("Показанные спрайты и фон"), "renpy.get_showing_tags('master')", _("Список активных тегов на основном слое master")),
                    (_("Текущий трек BGM"), "renpy.music.get_playing('music')", _("Узнать путь к проигрываемой музыке")),
                    (_("Рендерер и текстуры"), "renpy.get_renderer_info(), renpy.get_texture_size()", _("Вывести сводку GPU и памяти текстур")),
                ],
            ),
            (
                _("Состояние Semitone Resonance"),
                [
                    (_("Версия и прогресс"), "(config.version, getattr(persistent, 'game_finished', False), getattr(persistent, 'cursor_shattered', False))", _("Проверить флаги прохождения и курсора")),
                    (_("Текущий язык"), "_preferences.language", _("Узнать активный код локализации")),
                    (_("Список достижений"), "getattr(persistent, 'unlocked_achievements', None)", _("Проверить открытые ачивки")),
                    (_("Сезонный ивент"), "get_active_seasonal_event() if 'get_active_seasonal_event' in globals() else None", _("Проверить активный календарный режим меню")),
                ],
            ),
            (
                _("Управление и перезагрузка"),
                mgmt_items,
            ),
        ]

    def sys_console_add_watch(expr):
        s = (expr or "").strip()
        if not s:
            sys_show_toast(_("Введите Python-выражение для отслеживания"), tone="warn")
            return False
        try:
            renpy.python.py_compile(s, "eval")
        except Exception as e:
            sys_play_sfx("danger")
            sys_show_toast(__("Синтаксическая ошибка: {}").format(e), tone="danger", duration=3.5)
            return False

        if s not in _console.traced_expressions:
            _console.traced_expressions.append(s)
        if "_trace_screen" not in config.always_shown_screens:
            config.always_shown_screens.append("_trace_screen")
        renpy.show_screen("_trace_screen")
        sys_play_sfx("confirm")
        sys_show_toast(_("Выражение добавлено в Watch"), tone="ok")
        renpy.restart_interaction()
        return True

    def sys_console_remove_watch(expr):
        if expr in _console.traced_expressions:
            _console.traced_expressions.remove(expr)
        if not _console.traced_expressions:
            if "_trace_screen" in config.always_shown_screens:
                config.always_shown_screens.remove("_trace_screen")
            renpy.hide_screen("_trace_screen")
        sys_play_sfx("back")
        renpy.restart_interaction()

    def sys_console_unwatch_all():
        _console.traced_expressions[:] = []
        if "_trace_screen" in config.always_shown_screens:
            config.always_shown_screens.remove("_trace_screen")
        renpy.hide_screen("_trace_screen")
        sys_play_sfx("back")
        sys_show_toast(_("Все выражения Watch сняты"), tone="info")
        renpy.restart_interaction()

    def sys_console_open_dev_screen(screen_name):
        """Открывает вспомогательный dev-экран из консоли (строго в dev-режиме)."""
        if not config.developer:
            return
        renpy.show_screen(screen_name)
        renpy.jump("_console_return")


# ==============================================================================
# ГЛАВНЫЙ ЭКРАН КОНСОЛИ (_console)
# ==============================================================================

screen _console(lines, default, history):
    layer config.interface_layer
    zorder 1500
    modal True

    default _c_popup = None         # "help" | "snippets" | "watch" | "clear"
    default _help_q = ""
    default _watch_in = ""

    $ _can_renpy = _console.console.can_renpy() if _console.console else False
    $ _is_compact = bool(getattr(persistent, "_sys_console_compact", False))
    $ _is_short = bool(getattr(persistent, "_console_short", True))
    $ _is_esc = bool(getattr(persistent, "_console_unicode_escaping", False))
    $ _watch_cnt = len(_console.traced_expressions)

    # В полном режиме затемняем фон; в режиме нижней шторки сцена сверху остаётся открытой
    if not _is_compact:
        add Solid("#050b18cc")
    elif not _can_renpy:
        add Solid("#050b1866")

    $ _win_w = 1880 if _is_compact else 1560
    $ _win_h = 430 if _is_compact else 900
    $ _hist_h = 250 if _is_compact else 700

    fixed:
        xalign 0.5
        if _is_compact:
            yalign 1.0
            yoffset -14
        else:
            yalign 0.5
        xsize _win_w
        ysize _win_h

        frame:
            background sys_safe_panel_bg()
            xfill True
            yfill True
            padding (28, 18)

            vbox:
                spacing 10
                xfill True
                yfill True

                # --------------------------------------------------------------
                # ВЕРХНИЙ ТУЛБАР КОНСОЛИ
                # --------------------------------------------------------------
                hbox:
                    xfill True
                    yalign 0.5
                    spacing 10

                    hbox:
                        spacing 10
                        yalign 0.5
                        if not _is_compact:
                            null width 28
                        add "gui/icons/ic_terminal.png" at ui_icon_tf(24, UI_ACCENT_ICE)
                        text _("Консоль Ren'Py") font UI_FONT_DISPLAY_BOLD size 26 color UI_TEXT_PRIMARY yalign 0.5

                        if _can_renpy:
                            use sys_status_pill(_("Ren'Py Script: ВКЛ"), tone="ok", text_size=13)
                        else:
                            use sys_status_pill(_("Только Python"), tone="warn", text_size=13)

                    hbox:
                        xalign 1.0
                        yalign 0.5
                        spacing 6

                        button:
                            style "sys_terminal_toolbar_btn"
                            selected _is_compact
                            action Function(sys_console_toggle_compact)
                            tooltip _("Переключить между полным окном и компактной нижней шторкой (чтобы видеть сцену)")
                            text (_("Полное окно") if _is_compact else _("Шторка")) style "sys_terminal_toolbar_btn_text"

                        button:
                            style "sys_terminal_toolbar_btn"
                            selected (not _is_short)
                            action Function(sys_console_toggle_short)
                            tooltip _("Переключить краткий (short) / полный (long) вывод объектов")
                            text ("Short" if _is_short else "Long") style "sys_terminal_toolbar_btn_text"

                        button:
                            style "sys_terminal_toolbar_btn"
                            selected _is_esc
                            action Function(sys_console_toggle_escape)
                            tooltip _("Переключить отображение Unicode (UTF-8) и экранирование (\\uXXXX)")
                            text ("Esc" if _is_esc else "UTF-8") style "sys_terminal_toolbar_btn_text"

                        button:
                            style "sys_terminal_toolbar_btn"
                            selected (_watch_cnt > 0)
                            action SetScreenVariable("_c_popup", "watch")
                            tooltip _("Управление отслеживаемыми выражениями (watch)")
                            hbox:
                                spacing 6
                                yalign 0.5
                                add "gui/icons/ic_eye.png" at ui_icon_interactive(15)
                                text "Watch ({})".format(_watch_cnt) style "sys_terminal_toolbar_btn_text"

                        button:
                            style "sys_terminal_toolbar_btn"
                            action SetScreenVariable("_c_popup", "snippets")
                            tooltip _("Готовые быстрые команды и сниппеты Semitone Resonance")
                            text _("Сниппеты") style "sys_terminal_toolbar_btn_text"

                        button:
                            style "sys_terminal_toolbar_btn"
                            action SetScreenVariable("_c_popup", "help")
                            tooltip _("Интерактивный справочник всех команд консоли")
                            hbox:
                                spacing 5
                                yalign 0.5
                                add "gui/icons/ic_info.png" at ui_icon_interactive(15)
                                text _("Справка") style "sys_terminal_toolbar_btn_text"

                        button:
                            style "sys_terminal_toolbar_btn"
                            action Function(sys_console_copy_history, history)
                            tooltip _("Скопировать всю историю консоли в буфер обмена")
                            add "gui/icons/ic_copy.png" at ui_icon_interactive(16)

                        button:
                            style "sys_terminal_toolbar_btn"
                            action (SetScreenVariable("_c_popup", "clear") if len(history) > 5 else Function(sys_console_clear_history))
                            tooltip _("Очистить историю консоли")
                            add "gui/icons/ic_trash.png" at ui_icon_interactive(16)

                        button:
                            style "sys_terminal_toolbar_btn"
                            action Jump("_console_return")
                            tooltip _("Закрыть консоль (Esc)")
                            hbox:
                                spacing 5
                                yalign 0.5
                                add "gui/icons/ic_close.png" at ui_icon_interactive(14)
                                text "Esc" style "sys_terminal_toolbar_btn_text"

                use ui_section_divider()

                # --------------------------------------------------------------
                # ЖУРНАЛ ИСТОРИИ КОМАНД И ВЫВОДА
                # --------------------------------------------------------------
                frame:
                    style "sys_terminal_code_frame"
                    xfill True
                    ysize _hist_h
                    padding (14, 10)

                    viewport:
                        xfill True
                        yfill True
                        mousewheel True
                        draggable True
                        scrollbars "vertical"
                        yinitial 1.0
                        side_spacing 10

                        vbox:
                            xfill True
                            spacing 8

                            if not history:
                                text _("История пуста. Введите Python-выражение, оператор Ren'Py или команду (например, help)."):
                                    style "sys_console_sys_text"

                            for he in history:
                                frame:
                                    xfill True
                                    padding (12, 8)
                                    background (
                                        Solid("#2e0f1dcc") if he.is_error
                                        else (Solid("#0e1d38bb") if he.command is not None else Solid("#0a1428aa"))
                                    )

                                    vbox:
                                        xfill True
                                        spacing 5

                                        if he.command is not None:
                                            hbox:
                                                xfill True
                                                spacing 8
                                                yalign 0.5

                                                text ">" style "sys_console_prompt" minwidth 18 yalign 0.0
                                                text "[he.command!q]" style "sys_console_cmd_text" safe True xfill True

                                                hbox:
                                                    xalign 1.0
                                                    yalign 0.0
                                                    spacing 4

                                                    button:
                                                        style "sys_hud_close_btn"
                                                        background Solid("#152c54cc")
                                                        hover_background Solid("#224682f0")
                                                        action Function(sys_console_insert_command, he.command)
                                                        tooltip _("Вставить команду в поле ввода")
                                                        add "gui/icons/ic_left.png" at ui_icon_interactive(12)

                                                    button:
                                                        style "sys_hud_close_btn"
                                                        background Solid("#152c54cc")
                                                        hover_background Solid("#1c4a3be6")
                                                        action Return(he.command)
                                                        tooltip _("Выполнить команду повторно")
                                                        add "gui/icons/ic_play.png" at ui_icon_interactive(12)

                                                    button:
                                                        style "sys_hud_close_btn"
                                                        background Solid("#152c54cc")
                                                        hover_background Solid("#224682f0")
                                                        action Function(
                                                            sys_copy_to_clipboard,
                                                            (str(he.result) if he.result is not None else str(he.command)),
                                                            _("Запись скопирована")
                                                        )
                                                        tooltip _("Копировать вывод или команду")
                                                        add "gui/icons/ic_copy.png" at ui_icon_interactive(12)

                                        if he.result is not None:
                                            if he.is_error:
                                                text "[he.result]" style "sys_console_err_text" safe True
                                            elif he.command is None:
                                                text "[he.result!q]" style "sys_console_sys_text" safe True
                                            else:
                                                text "[he.result!q]" style "sys_console_res_text" safe True

                # --------------------------------------------------------------
                # СТРОКА ВВОДА (закреплена внизу терминала)
                # --------------------------------------------------------------
                frame:
                    background Solid("#060d1cf5")
                    xfill True
                    padding (14, 10)

                    vbox:
                        xfill True
                        spacing 4

                        $ _last_line = ""
                        for line in lines:
                            hbox:
                                spacing 6
                                if (line[:1] != " ") and (_last_line[:1] != "@") and (_last_line[-1:] != "\\"):
                                    text ">" style "sys_console_prompt"
                                else:
                                    text "..." style "sys_console_prompt"
                                text "[line!q]" style "sys_console_input_text"
                            $ _last_line = line

                        hbox:
                            spacing 6
                            xfill True
                            yalign 0.5

                            if (default[:1] != " ") and (_last_line[:1] != "@") and (_last_line[-1:] != "\\"):
                                text ">" style "sys_console_prompt" yalign 0.5
                            else:
                                text "..." style "sys_console_prompt" yalign 0.5

                            if _c_popup is None:
                                input default default style "sys_console_input_text" exclude "" copypaste True xfill True
                            else:
                                text "[default!q]" style "sys_console_input_text" color UI_TEXT_MUTED

        if not _is_compact and renpy.loadable("gui/theme/hydrangea_corner_tl.png"):
            use ui_panel_hydrangeas(tl_size=92, br_size=72)

    # ==========================================================================
    # ВСТРОЕННЫЕ POP-UP'Ы КОНСОЛИ
    # ==========================================================================

    if _c_popup == "help":
        $ _cmds = sys_console_get_help_commands()
        $ _hq = _help_q.strip().lower()
        $ _filtered_cmds = [(k, d) for k, d in _cmds if (not _hq) or (_hq in k.lower()) or (_hq in d.lower())]

        use sys_modal_popup(
            _("Справочник команд консоли"),
            icon="gui/icons/ic_info.png",
            tone="info",
            width=960,
            height=660,
            close_action=SetScreenVariable("_c_popup", None),
            subtitle=_("Нажмите «Вставить» или «Запустить», чтобы не набирать команду вручную")
        ):
            hbox:
                xfill True
                spacing 10
                frame:
                    style "sys_terminal_inset"
                    xfill True
                    padding (12, 8)
                    hbox:
                        spacing 10
                        yalign 0.5
                        add "gui/icons/ic_search.png" at ui_icon_tf(18, UI_ACCENT_ICE)
                        input value ScreenVariableInputValue("_help_q") length 40 font UI_FONT_BODY size 18 color UI_TEXT_PRIMARY copypaste True
                if _help_q:
                    textbutton _("Сброс") style "twilight_mini_btn" ysize 40 action SetScreenVariable("_help_q", "")

            viewport:
                xfill True
                ysize 395
                scrollbars "vertical"
                mousewheel True
                draggable True
                side_spacing 10

                vbox:
                    spacing 8
                    xfill True
                    for _ck, _cdesc in _filtered_cmds:
                        frame:
                            style "sys_terminal_inset"
                            padding (14, 10)
                            hbox:
                                xfill True
                                yalign 0.5
                                spacing 12
                                vbox:
                                    spacing 3
                                    xfill True
                                    text "[_ck!q]" font "DejaVuSans.woff2" size 17 bold True color UI_ACCENT_ICE
                                    text "[_cdesc!q]" font UI_FONT_BODY size 15 color UI_TEXT_SECONDARY
                                hbox:
                                    xalign 1.0
                                    yalign 0.5
                                    spacing 8
                                    textbutton _("Вставить"):
                                        style "twilight_mini_btn"
                                        ysize 34
                                        action Function(sys_console_insert_command, _ck + " ")
                                    if _ck in ("help", "clear", "stack", "reload", "short", "long", "escape", "unescape", "unwatchall"):
                                        textbutton _("Запуск"):
                                            style "twilight_button_ok"
                                            xsize 100
                                            ysize 34
                                            action Return(_ck)

            hbox:
                xalign 0.5
                textbutton _("Закрыть") style "twilight_button_secondary" xsize 170 ysize 44 action SetScreenVariable("_c_popup", None)

    elif _c_popup == "snippets":
        use sys_modal_popup(
            _("Быстрые сниппеты проекта"),
            icon="gui/icons/ic_terminal.png",
            tone="info",
            width=1020,
            height=680,
            close_action=SetScreenVariable("_c_popup", None),
            subtitle=_("Частые диагностические выражения для Semitone Resonance")
        ):
            viewport:
                xfill True
                ysize 455
                scrollbars "vertical"
                mousewheel True
                draggable True
                side_spacing 10

                vbox:
                    spacing 14
                    xfill True

                    for _cat_name, _cat_items in sys_console_get_snippets():
                        vbox:
                            spacing 6
                            xfill True
                            text _cat_name style "twilight_section_title" size 18

                            for _sn_title, _sn_code, _sn_desc in _cat_items:
                                frame:
                                    style "sys_terminal_inset"
                                    padding (14, 10)
                                    hbox:
                                        xfill True
                                        yalign 0.5
                                        spacing 12
                                        vbox:
                                            spacing 2
                                            xfill True
                                            text _sn_title font UI_FONT_SEMIBOLD size 17 color UI_TEXT_PRIMARY
                                            text "[_sn_code!q]" font "DejaVuSans.woff2" size 14 color UI_ACCENT_ICE
                                            text _sn_desc font UI_FONT_BODY size 14 color UI_TEXT_MUTED
                                        hbox:
                                            xalign 1.0
                                            yalign 0.5
                                            spacing 8
                                            textbutton _("Вставить"):
                                                style "twilight_mini_btn"
                                                ysize 34
                                                action Function(sys_console_insert_command, _sn_code)
                                            textbutton _("Выполнить"):
                                                style "twilight_button_ok"
                                                xsize 125
                                                ysize 34
                                                action Return(_sn_code)

            hbox:
                xalign 0.5
                spacing 12
                if config.developer:
                    textbutton _("Меню разработчика"):
                        style "twilight_mini_btn"
                        ysize 42
                        action Function(sys_console_open_dev_screen, "_developer")
                textbutton _("Закрыть"):
                    style "twilight_button_secondary"
                    xsize 160
                    ysize 42
                    action SetScreenVariable("_c_popup", None)

    elif _c_popup == "watch":
        $ _traced_short = bool(getattr(persistent, "_console_traced_short", True))
        use sys_modal_popup(
            _("Watch-менеджер (отслеживаемые выражения)"),
            icon="gui/icons/ic_eye.png",
            tone="info",
            width=880,
            height=600,
            close_action=SetScreenVariable("_c_popup", None),
            subtitle=_("Выражения отображаются в реальном времени поверх экрана в капсуле Watch")
        ):
            hbox:
                xfill True
                spacing 10
                yalign 0.5
                frame:
                    style "sys_terminal_inset"
                    xfill True
                    padding (12, 8)
                    input value ScreenVariableInputValue("_watch_in") length 80 font "DejaVuSans.woff2" size 17 color UI_TEXT_PRIMARY copypaste True
                textbutton _("Добавить"):
                    style "twilight_button_ok"
                    xsize 145
                    ysize 42
                    action [Function(sys_console_add_watch, _watch_in), SetScreenVariable("_watch_in", "")]

            hbox:
                xfill True
                yalign 0.5
                spacing 10
                text __("Активные выражения ({})").format(len(_console.traced_expressions)) style "twilight_section_title" size 17
                hbox:
                    xalign 1.0
                    spacing 8
                    button:
                        style "twilight_mini_btn"
                        ysize 34
                        action [ToggleField(persistent, "_console_traced_short"), Function(renpy.save_persistent)]
                        text (_("Формат: Short") if _traced_short else _("Формат: Long")) style "twilight_mini_btn_text" size 15
                    if _console.traced_expressions:
                        textbutton _("Снять все"):
                            style "twilight_button_danger"
                            xsize 120
                            ysize 34
                            action Function(sys_console_unwatch_all)

            viewport:
                xfill True
                ysize 275
                scrollbars "vertical"
                mousewheel True
                draggable True
                side_spacing 8

                vbox:
                    spacing 6
                    xfill True
                    if not _console.traced_expressions:
                        frame:
                            style "twilight_inset_frame"
                            padding (18, 28)
                            text _("Список пуст. Введите выше любое Python-выражение (например, persistent.game_finished или renpy.get_filename_line())."):
                                font UI_FONT_BODY
                                size 16
                                color UI_TEXT_MUTED
                                text_align 0.5
                                xalign 0.5
                    else:
                        for _w_expr in list(_console.traced_expressions):
                            frame:
                                style "sys_terminal_inset"
                                padding (12, 8)
                                hbox:
                                    xfill True
                                    yalign 0.5
                                    spacing 10
                                    text "[_w_expr!q]" font "DejaVuSans.woff2" size 16 color UI_ACCENT_ICE yalign 0.5
                                    button:
                                        style "sys_hud_close_btn"
                                        xalign 1.0
                                        yalign 0.5
                                        action Function(sys_console_remove_watch, _w_expr)
                                        tooltip _("Прекратить отслеживание")
                                        add "gui/icons/ic_close.png" at ui_icon_interactive(13)

            hbox:
                xalign 0.5
                textbutton _("Готово") style "twilight_button_secondary" xsize 160 ysize 42 action SetScreenVariable("_c_popup", None)

    elif _c_popup == "clear":
        use sys_modal_popup(
            _("Очистить историю консоли?"),
            icon="gui/icons/ic_trash.png",
            tone="warn",
            width=660,
            close_action=SetScreenVariable("_c_popup", None)
        ):
            text __("В журнале сейчас {} записей. Очистить историю вывода? История введённых команд (стрелки ↑ / ↓) сохранится.").format(len(history)):
                font UI_FONT_BODY
                size 18
                color UI_TEXT_SECONDARY
                text_align 0.5
                xalign 0.5
            null height 4
            hbox:
                xalign 0.5
                spacing 16
                textbutton _("Очистить"):
                    style "twilight_button_danger"
                    xsize 180
                    ysize 46
                    action [Function(sys_console_clear_history), SetScreenVariable("_c_popup", None)]
                textbutton _("Отмена"):
                    style "twilight_button_secondary"
                    xsize 160
                    ysize 46
                    action SetScreenVariable("_c_popup", None)

    # Горячие клавиши консоли активны только когда нет открытого pop-up'а
    if _c_popup is None:
        key "console_exit" action Jump("_console_return")
        key "console_older" action _console.console.older
        key "console_newer" action _console.console.newer

    use sys_tooltip_overlay
    use sys_inline_toast


# ==============================================================================
# ПЛАВАЮЩАЯ HUD-КАПСУЛА ОТСЛЕЖИВАЕМЫХ ВЫРАЖЕНИЙ (_trace_screen)
# ==============================================================================

screen _trace_screen():
    layer config.interface_layer
    zorder 1501

    if _console.traced_expressions:
        drag:
            draggable True
            focus_mask None
            xpos 1420
            ypos 24

            frame:
                style "sys_hud_capsule"
                xminimum 360
                xmaximum 560

                vbox:
                    spacing 6
                    xfill True

                    hbox:
                        xfill True
                        yalign 0.5
                        spacing 8
                        add "gui/icons/ic_eye.png" at ui_icon_tf(16, UI_ACCENT_ICE)
                        text "Watch" font UI_FONT_BOLD size 15 color UI_ACCENT_ICE yalign 0.5
                        hbox:
                            xalign 1.0
                            yalign 0.5
                            spacing 6
                            button:
                                style "sys_hud_close_btn"
                                xsize 54
                                background Solid("#152c54cc")
                                hover_background Solid("#224682f0")
                                action [ToggleField(persistent, "_console_traced_short"), Function(renpy.save_persistent)]
                                text ("Short" if getattr(persistent, "_console_traced_short", True) else "Long") font UI_FONT_BOLD size 12 color UI_ACCENT_ICE align (0.5, 0.5)
                            use sys_hud_close_btn(Function(sys_console_unwatch_all), _("Снять все watch"))

                    use ui_section_divider()

                    for expr in list(_console.traced_expressions):
                        python:
                            if getattr(persistent, "_console_traced_short", True):
                                _repr_fn = _console.traced_aRepr.repr
                            else:
                                _repr_fn = repr
                            _eval_err = False
                            try:
                                _val_str = _repr_fn(eval(expr))
                            except Exception:
                                _val_str = "eval failed"
                                _eval_err = True
                            del _repr_fn

                        hbox:
                            xfill True
                            spacing 8
                            yalign 0.5
                            text "[expr!q]:" font "DejaVuSans.woff2" size 14 bold True color UI_ACCENT_ICE yalign 0.5
                            text "[_val_str!q]" font "DejaVuSans.woff2" size 14 color (UI_STATUS_DANGER if _eval_err else UI_TEXT_PRIMARY) yalign 0.5 xfill True
                            button:
                                style "sys_hud_close_btn"
                                xsize 22
                                ysize 22
                                action Function(sys_console_remove_watch, expr)
                                add "gui/icons/ic_close.png" at ui_icon_interactive(10)
