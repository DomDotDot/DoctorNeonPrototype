################################################################################
## Semitone Resonance — Отказоустойчивый экран ошибок (_exception, _exception_actions)
## «Сумеречный терминал» с безопасным fallback (не зависит от приватных __* SDK)
################################################################################

init offset = 5

init 5 python:
    def _sys_simple_traceback(te):
        if te is None:
            return (
                "File \"game/example_preview.rpy\", line 42, in script\n"
                "  $ preview_exception_screen()\n"
                "RuntimeError: Это безопасный предпросмотр экрана ошибок (_exception)."
            )
        try:
            return te.format(_ExceptionPrintContext(filter_private=True, emit_context=False))
        except Exception:
            try:
                return str(te)
            except Exception:
                return _("Не удалось отформатировать краткий отчёт об ошибке.")

    def _sys_full_traceback(te):
        if te is None:
            return (
                "Full traceback (Preview Mode):\n"
                "  File \"game/modules/main-menu/sub-menus/settings/tab_data.rpy\", line 460\n"
                "  File \"game/modules/system-ui/system_error.rpy\", line 1\n"
                "RuntimeError: Безопасный предпросмотр — игра не повреждена."
            )
        try:
            return te.format(_ExceptionPrintContext(filter_private=False, emit_context=False))
        except Exception:
            try:
                return str(te)
            except Exception:
                return _("Не удалось отформатировать полный стек вызовов.")

    class _SysErrorQuit(Action):
        """Безопасный выход из экрана ошибок без вызова label quit."""

        def __call__(self):
            raise renpy.game.QuitException(status=1)

    class _SysEnterConsole(Action):
        """Открывает консоль отладки с экрана ошибок."""

        def __call__(self):
            try:
                return _console.enter()
            except Exception:
                return None

    class _SysEditTracebackFile(Action):
        def __init__(self, filename, line=1):
            self.filename = filename
            self.line = line

        def __call__(self):
            if not self.filename:
                sys_show_toast(_("Файл traceback.txt отсутствует в режиме предпросмотра"), tone="muted")
                return
            try:
                renpy.launch_editor([self.filename], self.line, transient=1)
            except Exception:
                sys_show_toast(_("Не удалось открыть traceback.txt в редакторе"), tone="warn")

    class _SysCopyTraceback(Action):
        def __init__(self, filename, template, fallback_text="", toast_msg=None):
            self.filename = filename
            self.template = template
            self.fallback_text = fallback_text
            self.toast_msg = toast_msg

        def __call__(self):
            content = None
            if self.filename:
                try:
                    with open(self.filename, "r", encoding="utf-8-sig", errors="replace") as fh:
                        content = fh.read()
                except Exception:
                    content = None
            if content is None:
                content = self.fallback_text or ""
            formatted = self.template.format(content)
            sys_copy_to_clipboard(formatted, self.toast_msg or _("Отчёт об ошибке скопирован"))


# ==============================================================================
# ДОПОЛНИТЕЛЬНЫЕ ДЕЙСТВИЯ ЭКРАНА ОШИБОК (_exception_actions)
# ==============================================================================

screen _exception_actions(traceback_fn, tt=None, *args):
    $ _fb_txt = args[0] if args else ""

    if not any([renpy.ios, renpy.emscripten]):
        button:
            style "twilight_mini_btn"
            ysize 44
            padding (14, 6)
            action _SysEditTracebackFile(traceback_fn)
            tooltip _("Открыть файл traceback.txt в текстовом редакторе")
            hbox:
                spacing 7
                yalign 0.5
                add "gui/icons/ic_folder.png" at ui_icon_interactive(17)
                text _("Открыть файл") style "twilight_mini_btn_text" size 16

    button:
        style "twilight_mini_btn"
        ysize 44
        padding (14, 6)
        action _SysCopyTraceback(traceback_fn, "```\n{}\n```\n", _fb_txt, _("Отчёт скопирован в формате Markdown (Discord)"))
        tooltip _("Скопировать traceback.txt как Markdown-блок для Discord / GitHub")
        hbox:
            spacing 7
            yalign 0.5
            add "gui/icons/ic_copy.png" at ui_icon_interactive(17)
            text _("Копировать Markdown") style "twilight_mini_btn_text" size 16

    button:
        style "twilight_mini_btn"
        ysize 44
        padding (14, 6)
        action _SysCopyTraceback(traceback_fn, "[code]\n{}[/code]\n", _fb_txt, _("Отчёт скопирован в формате BBCode"))
        tooltip _("Скопировать traceback.txt как BBCode для форумов")
        hbox:
            spacing 7
            yalign 0.5
            add "gui/icons/ic_copy.png" at ui_icon_interactive(17)
            text _("Копировать BBCode") style "twilight_mini_btn_text" size 16


# ==============================================================================
# ЭКРАН КРИТИЧЕСКОЙ ОШИБКИ ВЫПОЛНЕНИЯ (_exception)
# ==============================================================================

screen _exception(
    traceback_exception=None,
    rollback_action=None,
    reload_action=None,
    ignore_action=None,
    preview_mode=False
):
    modal True
    layer config.interface_layer
    zorder 1090

    default _tab = "short"          # "short" | "full"
    default _err_popup = None       # "report"

    python:
        _fmt_short = _sys_simple_traceback(traceback_exception)
        _fmt_full = _sys_full_traceback(traceback_exception)
        _tb_fn = getattr(traceback_exception, "traceback_fn", None) if traceback_exception is not None else None
        _exc_info = ""
        try:
            _exc_info = str(getattr(renpy.game, "exception_info", "") or "")
        except Exception:
            _exc_info = ""
        if preview_mode and not _exc_info:
            _exc_info = _("Демонстрация обновлённого экрана ошибок (Preview Mode)")

        _allow_rb = bool(getattr(_errorhandling, "rollback", True))
        _allow_ig = bool(getattr(_errorhandling, "ignore", True))
        _allow_rl = bool(getattr(_errorhandling, "reload", True))
        _allow_cn = bool(getattr(_errorhandling, "console", True))

    use sys_backdrop(dim_alpha=0.84, safe_fallback=True)

    fixed:
        align (0.5, 0.5)
        xsize 1480
        ysize 920

        fixed:
            xpos 0
            ypos 0
            xsize 1480
            ysize 854

            frame:
                background sys_safe_panel_bg()
                xfill True
                yfill True
                padding (38, 24)

                vbox:
                    spacing 12
                    xfill True
                    yfill True

                    # Шапка ошибки
                    hbox:
                        xfill True
                        yalign 0.5
                        spacing 14

                        hbox:
                            spacing 14
                            yalign 0.5
                            null width 34
                            if renpy.loadable("gui/icons/ic_bug.png"):
                                add "gui/icons/ic_bug.png" at ui_icon_tf(30, UI_STATUS_DANGER)
                            vbox:
                                spacing 2
                                text _("Произошла ошибка выполнения"):
                                    font UI_FONT_DISPLAY_BOLD
                                    size 32
                                    color UI_STATUS_DANGER
                                if _exc_info:
                                    text "[_exc_info!q]":
                                        font UI_FONT_BODY
                                        size 16
                                        color UI_TEXT_SECONDARY

                        hbox:
                            xalign 1.0
                            yalign 0.5
                            spacing 8
                            if preview_mode:
                                use sys_status_pill(_("ПРЕДПРОСМОТР"), tone="warn", text_size=14)
                            use sys_status_pill("v" + str(config.version), tone="info", text_size=14)
                            use sys_status_pill("Ren'Py " + str(renpy.version_only), tone="muted", text_size=14)
                            use sys_status_pill(str(renpy.platform), tone="muted", text_size=14)

                    # Дружелюбная подсказка игроку + переключатель Краткий / Полный стек
                    frame:
                        background sys_safe_card_bg("danger")
                        xfill True
                        padding (18, 12)
                        hbox:
                            xfill True
                            yalign 0.5
                            spacing 14

                            text _("Не переживайте: попробуйте «Откатить» на шаг назад или скопируйте отчёт и передайте разработчику."):
                                font UI_FONT_MEDIUM
                                size 17
                                color "#ffe4e6"
                                yalign 0.5

                            hbox:
                                xalign 1.0
                                yalign 0.5
                                spacing 8
                                button:
                                    style "sys_terminal_toolbar_btn"
                                    selected (_tab == "short")
                                    action SetScreenVariable("_tab", "short")
                                    text _("Краткий отчёт") style "sys_terminal_toolbar_btn_text"
                                button:
                                    style "sys_terminal_toolbar_btn"
                                    selected (_tab == "full")
                                    action SetScreenVariable("_tab", "full")
                                    text _("Полный стек") style "sys_terminal_toolbar_btn_text"
                                button:
                                    style "sys_terminal_toolbar_btn"
                                    action SetScreenVariable("_err_popup", "report")
                                    tooltip _("Краткая памятка о том, как отправить отчёт об ошибке")
                                    hbox:
                                        spacing 6
                                        yalign 0.5
                                        if renpy.loadable("gui/icons/ic_info.png"):
                                            add "gui/icons/ic_info.png" at ui_icon_interactive(15)
                                        text _("Как сообщить?") style "sys_terminal_toolbar_btn_text"

                    # Область стектрейса
                    frame:
                        style "sys_terminal_code_frame"
                        xfill True
                        yfill True
                        padding (16, 12)

                        viewport:
                            id "viewport"
                            xfill True
                            yfill True
                            scrollbars "both"
                            mousewheel True
                            draggable True
                            side_spacing 10

                            vbox:
                                spacing 10
                                if _tab == "short":
                                    text _fmt_short substitute False safe True font "DejaVuSans.woff2" size 17 color "#ffe4e6"
                                else:
                                    text _fmt_full substitute False safe True font "DejaVuSans.woff2" size 15 color UI_TEXT_PRIMARY

                    # Панель действий
                    hbox:
                        xfill True
                        yalign 0.5
                        spacing 10

                        hbox:
                            spacing 8
                            yalign 0.5
                            box_wrap True
                            box_wrap_spacing 8

                            if rollback_action and _allow_rb:
                                textbutton _("Откатить"):
                                    style "twilight_button_ok"
                                    xsize 155
                                    ysize 44
                                    action rollback_action
                                    tooltip _("Вернуться к предыдущему состоянию игры, чтобы сохраниться или выбрать другой вариант")

                            if ignore_action and _allow_ig:
                                textbutton _("Игнорировать"):
                                    style "twilight_button_secondary"
                                    xsize 175
                                    ysize 44
                                    action ignore_action
                                    tooltip _("Попытаться продолжить игру, пропустив сбойный шаг (может вызвать новые ошибки)")

                            if config.developer and not renpy.mobile:
                                if reload_action and _allow_rl:
                                    button:
                                        style "twilight_mini_btn"
                                        ysize 44
                                        padding (14, 6)
                                        action reload_action
                                        tooltip _("Перезагрузить скрипты с диска (Shift+R)")
                                        hbox:
                                            spacing 7
                                            yalign 0.5
                                            if renpy.loadable("gui/icons/ic_refresh.png"):
                                                add "gui/icons/ic_refresh.png" at ui_icon_interactive(17)
                                            text _("Reload") style "twilight_mini_btn_text" size 16

                                if _allow_cn:
                                    button:
                                        style "twilight_mini_btn"
                                        ysize 44
                                        padding (14, 6)
                                        action _SysEnterConsole()
                                        tooltip _("Открыть консоль отладки (Shift+O)")
                                        hbox:
                                            spacing 7
                                            yalign 0.5
                                            if renpy.loadable("gui/icons/ic_terminal.png"):
                                                add "gui/icons/ic_terminal.png" at ui_icon_interactive(17)
                                            text _("Консоль") style "twilight_mini_btn_text" size 16

                            use _exception_actions(_tb_fn, None, _fmt_full)

                        if preview_mode:
                            textbutton _("Закрыть превью"):
                                style "twilight_button_secondary"
                                xsize 210
                                ysize 44
                                xalign 1.0
                                yalign 0.5
                                action Hide("_exception")
                        else:
                            textbutton _("Выйти из игры"):
                                style "twilight_button_danger"
                                xsize 190
                                ysize 44
                                xalign 1.0
                                yalign 0.5
                                action _SysErrorQuit()
                                tooltip _("Немедленно завершить работу игры")

            if renpy.loadable("gui/theme/hydrangea_corner_tl.png"):
                use ui_panel_hydrangeas(tl_size=108, br_size=82)

        hbox:
            xpos 0
            ypos 872
            xsize 1480
            ysize 48
            text _("Подробный журнал ошибки автоматически сохранён в traceback.txt в папке игры."):
                style "twilight_footer_hint_text"
                yalign 0.5

    # Pop-up инструкции «Как сообщить об ошибке»
    if _err_popup == "report":
        use sys_modal_popup(
            _("Как сообщить об ошибке разработчику"),
            icon="gui/icons/ic_info.png",
            tone="info",
            width=780,
            close_action=SetScreenVariable("_err_popup", None)
        ):
            vbox:
                spacing 10
                xfill True
                text _("1. Нажмите «Копировать Markdown» — отчёт уже отформатирован для Discord, GitHub или Telegram.") font UI_FONT_BODY size 18 color UI_TEXT_PRIMARY
                text _("2. Кратко опишите, в какой главе и после какого действия возникла ошибка.") font UI_FONT_BODY size 18 color UI_TEXT_PRIMARY
                text _("3. Если у вас включены сторонние моды, укажите их список — они часто вызывают конфликты.") font UI_FONT_BODY size 18 color UI_TEXT_SECONDARY

            null height 6

            hbox:
                xalign 0.5
                spacing 16
                button:
                    style "twilight_button"
                    xsize 280
                    ysize 46
                    action _SysCopyTraceback(_tb_fn, "```\n{}\n```\n", _fmt_full, _("Отчёт скопирован в формате Markdown"))
                    hbox:
                        align (0.5, 0.5)
                        spacing 8
                        if renpy.loadable("gui/icons/ic_copy.png"):
                            add "gui/icons/ic_copy.png" at ui_icon_tf(18, "#ffffff")
                        text _("Копировать Markdown") style "twilight_button_text" size 17
                textbutton _("Понятно"):
                    style "twilight_button_secondary"
                    xsize 160
                    ysize 46
                    action SetScreenVariable("_err_popup", None)

    if config.developer and reload_action and _err_popup is None:
        key "reload_game" action reload_action

    if _err_popup is None and not preview_mode:
        key "console" action _SysEnterConsole()
    elif _err_popup is None and preview_mode:
        key "game_menu" action Hide("_exception")

    use sys_tooltip_overlay
    use sys_inline_toast
