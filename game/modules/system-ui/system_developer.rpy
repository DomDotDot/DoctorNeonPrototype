################################################################################
## Semitone Resonance — Инструменты разработчика и инспекторы («Сумеречный терминал»)
## Переработка _developer, _variable_viewer, _image_attributes,
## _image_location_picker (+ _image), _inspector, _style_inspector
################################################################################

init offset = 5

init 5 python:
    def _sys_insp_format_style(name):
        try:
            return name[0] + "".join(["[%r]" % i for i in name[1:]])
        except Exception:
            return str(name)

    def _sys_insp_format_location(loc):
        if loc is None:
            return ""
        try:
            fn = loc[0]
            if fn.startswith("game/"):
                fn = fn[5:]
            elif fn.startswith("renpy/common"):
                fn = fn[6:]
            return "%s:%d" % (fn, loc[1])
        except Exception:
            return str(loc)

    def _sys_insp_safe_repr(val):
        try:
            s = str(repr(val))
            if len(s) > 72:
                s = s[:70] + "\u2026"
            return s
        except Exception:
            return _("<ошибка repr()>")

    def _sys_insp_repr(d):
        try:
            return _inspector_repr(d)
        except Exception:
            return type(d).__name__

    def _sys_collect_image_attributes_text():
        lines = []
        for l in renpy.display.scenelists.ordered_layers:
            if l in renpy.config.context_clear_layers:
                continue
            hidden = renpy.get_hidden_tags(l)
            showing = renpy.get_showing_tags(l, sort=True)
            if not hidden and not showing:
                continue
            lines.append("Layer {}:".format(l))
            for name in hidden:
                attrs = " ".join(renpy.get_attributes(name, layer=l))
                lines.append("  {} {} (hidden)".format(name, attrs).rstrip())
            for name in showing:
                attrs = " ".join(renpy.get_attributes(name, layer=l))
                lines.append("  {} {}".format(name, attrs).rstrip())
        return "\n".join(lines) if lines else _("Активных изображений нет.")

    def _sys_collect_style_dump(d):
        lines = ["Displayable: " + _sys_insp_repr(d)]
        try:
            styles = d.style.inspect()
        except Exception:
            styles = []
        for i, (name, props) in enumerate(styles):
            if name is None:
                lines.append("displayable:")
            else:
                lines.append("style {}:".format(_sys_insp_format_style(name)))
            if not props:
                lines.append("    (no properties)")
            elif i == len(styles) - 1:
                lines.append("    (default properties omitted)")
            else:
                for p in sorted(props):
                    lines.append("    {} {}".format(p, _sys_insp_safe_repr(props[p])))
        return "\n".join(lines)

    class _SysImageLocationPickerData(object):
        """Публичная версия состояния Image Location Picker (не зависит от __* SDK)."""

        def __init__(self):
            self.position = None
            self.rectangle = None
            self.clipboard = None

        def set_position(self, position):
            self.position = position
            renpy.restart_interaction()

        def set_rectangle(self, rectangle):
            self.rectangle = rectangle
            renpy.restart_interaction()

        def finish_rectangle(self, rectangle):
            self.rectangle = rectangle
            x, y, w, h = self.rectangle
            if w or h:
                txt = repr((x, y, w, h))
                self.clipboard = __("Прямоугольник {} скопирован в буфер").format(txt)
            else:
                txt = repr((x, y))
                self.clipboard = __("Координаты {} скопированы в буфер").format(txt)
            sys_copy_to_clipboard(txt, self.clipboard)
            renpy.restart_interaction()


# ==============================================================================
# 1. МЕНЮ РАЗРАБОТЧИКА (_developer — Shift+D)
# ==============================================================================

screen _developer():
    layer config.interface_layer
    zorder 1051
    modal True

    on "show" action Function(sys_play_sfx, "panel_open")
    use sys_backdrop(dim_alpha=0.72)

    fixed:
        align (0.5, 0.5)
        xsize 1380
        ysize 900
        at (twilight_panel_in if sys_gpu_anim_enabled() else None)

        fixed:
            xpos 0
            ypos 0
            xsize 1380
            ysize 834

            frame:
                background sys_safe_panel_bg()
                xfill True
                yfill True
                padding (38, 24)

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
                                    spacing 12
                                    yalign 0.5
                                    add "gui/icons/ic_bug.png" at ui_icon_tf(28, UI_ACCENT_ICE)
                                    text _("Меню разработчика"):
                                        style "twilight_title_text"
                                        size 32
                                        text_align 0.0

                            hbox:
                                xalign 1.0
                                yalign 0.5
                                spacing 8
                                $ _cur_fn, _cur_ln = renpy.get_filename_line()
                                use sys_status_pill("{}:{}".format(_cur_fn, _cur_ln), tone="info", text_size=14)
                                use sys_status_pill("v" + str(config.version), tone="muted", text_size=14)

                        use ui_section_divider()

                    # Сетка 2 колонки с 4 категориями
                    viewport:
                        xpos 0
                        ypos 74
                        xfill True
                        ysize 706
                        scrollbars "vertical"
                        mousewheel True
                        draggable True
                        side_spacing 12

                        hbox:
                            spacing 18
                            xfill True

                            # ЛЕВАЯ КОЛОНКА: Скрипт/Консоль + Инспекторы
                            vbox:
                                xsize 640
                                spacing 14

                                frame:
                                    style "twilight_card"
                                    vbox:
                                        spacing 8
                                        xfill True
                                        text _("Скрипт и выполнение") style "twilight_section_title"

                                        use _sys_dev_action_row("gui/icons/ic_terminal.png", _("Консоль Ren'Py"), "Shift+O", [Hide("_developer"), _console.enter])
                                        use _sys_dev_action_row("gui/icons/ic_refresh.png", _("Перезагрузить скрипты"), "Shift+R", renpy.reload_script)
                                        use _sys_dev_action_row("gui/icons/ic_play.png", _("Интерактивный режиссёр (Director)"), "D", [director.Start(), Hide("_developer")])
                                        if bubble.active:
                                            use _sys_dev_action_row("gui/icons/ic_text.png", _("Редактор речевых пузырей"), "Shift+B", [SetField(bubble.shown, "value", True), Hide("_developer")])

                                frame:
                                    style "twilight_card"
                                    vbox:
                                        spacing 8
                                        xfill True
                                        text _("Инспекторы и данные") style "twilight_section_title"

                                        use _sys_dev_action_row("gui/icons/ic_database.png", _("Просмотр переменных сцены"), "Vars", ui.callsinnewcontext("_variable_viewer"))
                                        use _sys_dev_action_row("gui/icons/ic_save.png", _("Просмотр Persistent-данных"), "Persistent", ui.callsinnewcontext("_persistent_viewer"))
                                        use _sys_dev_action_row("gui/icons/ic_eye.png", _("Атрибуты изображений на слоях"), "Layers", ui.callsinnewcontext("_image_attributes"))
                                        use _sys_dev_action_row("gui/icons/ic_search.png", _("Выбор координат на изображении"), "Picker", ui.callsinnewcontext("_image_location_picker"))
                                        use _sys_dev_action_row("gui/icons/ic_folder.png", _("Экспорт списка файлов (files.txt)"), "Files", ui.callsinnewcontext("_filename_list"))

                            # ПРАВАЯ КОЛОНКА: Живые HUD-оверлеи + Инструменты проекта
                            vbox:
                                xsize 640
                                spacing 14

                                frame:
                                    style "twilight_card"
                                    vbox:
                                        spacing 8
                                        xfill True
                                        text _("Живые HUD-оверлеи") style "twilight_section_title"

                                        use _sys_dev_toggle_row(_("Монитор производительности (FPS)"), "Shift+P", bool(renpy.get_screen("_performance")), ToggleScreen("_performance"))
                                        use _sys_dev_toggle_row(_("Лог загрузки изображений и текстур"), "F4", bool(renpy.get_screen("_image_load_log")), ToggleScreen("_image_load_log"))
                                        use _sys_dev_toggle_row(_("Текущий файл и строка скрипта"), "Line", bool(renpy.get_screen("_filename_and_line")), ToggleScreen("_filename_and_line"))
                                        use _sys_dev_toggle_row(_("Информация о переводе (TL Info)"), "TL", bool(renpy.get_screen("_translation_info")), ToggleScreen("_translation_info"))
                                        use _sys_dev_toggle_row(_("Счётчик прогресса прочтения"), "F2", bool(renpy.get_screen("_progress")), ToggleScreen("_progress"))
                                        use _sys_dev_toggle_row(_("Индикатор автоозвучки (Auto-Voice)"), "Voice", bool(renpy.get_screen("_auto_voice")), ToggleScreen("_auto_voice"))

                                frame:
                                    style "twilight_card"
                                    vbox:
                                        spacing 8
                                        xfill True
                                        text _("Инструменты проекта и системные окна") style "twilight_section_title"

                                        if renpy.has_screen("dev_minigame_launcher"):
                                            use _sys_dev_action_row("gui/icons/ic_gamepad.png", _("Песочница мини-игр"), "F9", [Hide("_developer"), Show("dev_minigame_launcher")])
                                        if renpy.has_screen("ui_sfx_audition_dev"):
                                            use _sys_dev_action_row("gui/icons/ic_sound.png", _("Аудитор UI-звуков (SFX)"), "SFX", [Hide("_developer"), Show("ui_sfx_audition_dev")])
                                        if renpy.has_screen("dlc_builder_tool"):
                                            use _sys_dev_action_row("gui/icons/ic_dlc.png", _("Сборщик DLC-архивов"), "DLC", [Hide("_developer"), Show("dlc_builder_tool")])

                                        hbox:
                                            spacing 8
                                            xfill True
                                            textbutton _("Рендерер (Shift+G)"):
                                                style "twilight_mini_btn"
                                                xsize 196
                                                ysize 40
                                                action [Hide("_developer"), Preference("renderer menu")]
                                            textbutton _("Геймпад"):
                                                style "twilight_mini_btn"
                                                xsize 196
                                                ysize 40
                                                action [Hide("_developer"), Function(_sys_open_gamepad_hub)]
                                            textbutton _("TTS (Shift+A)"):
                                                style "twilight_mini_btn"
                                                xsize 196
                                                ysize 40
                                                action [Hide("_developer"), Preference("accessibility menu")]

            use ui_panel_hydrangeas(tl_size=118, br_size=90)

        hbox:
            xpos 0
            ypos 852
            xsize 1380
            ysize 48
            text _("Shift+D / ESC — Закрыть  •  Shift+I — Инспектор элементов под курсором") style "twilight_footer_hint_text" yalign 0.5
            textbutton _("Закрыть"):
                style "twilight_button_secondary"
                xsize 175
                ysize 44
                xalign 1.0
                yalign 0.5
                action [Function(sys_play_sfx, "panel_close"), Hide("_developer")]

    key "developer" action [Function(sys_play_sfx, "panel_close"), Hide("_developer")]
    key "game_menu" action [Function(sys_play_sfx, "panel_close"), Hide("_developer")]

    use sys_tooltip_overlay
    use sys_inline_toast


screen _sys_dev_action_row(icon_path, title, badge, act):
    button:
        style "sys_terminal_row_btn"
        action act
        hbox:
            xfill True
            yalign 0.5
            spacing 12
            if icon_path and renpy.loadable(icon_path):
                add icon_path at ui_icon_interactive(18)
            text title font UI_FONT_MEDIUM size 17 color UI_TEXT_PRIMARY yalign 0.5
            frame:
                xalign 1.0
                yalign 0.5
                background Solid("#091326dd")
                padding (10, 3)
                text badge substitute False font UI_FONT_BOLD size 14 color UI_ACCENT_ICE


screen _sys_dev_toggle_row(title, badge, is_on, act):
    button:
        style "sys_terminal_row_btn"
        selected is_on
        activate_sound (UI_SFX_TOGGLE_OFF if is_on else UI_SFX_TOGGLE_ON)
        action act
        hbox:
            xfill True
            yalign 0.5
            spacing 12
            frame:
                xsize 4
                ysize 24
                yalign 0.5
                padding (0, 0)
                background (Solid(UI_STATUS_OK) if is_on else Solid("#3d5a8044"))
            text title font UI_FONT_MEDIUM size 17 color (UI_TEXT_PRIMARY if is_on else UI_TEXT_SECONDARY) yalign 0.5
            hbox:
                xalign 1.0
                yalign 0.5
                spacing 8
                frame:
                    background Solid("#091326dd")
                    padding (8, 3)
                    text badge substitute False font UI_FONT_BOLD size 13 color UI_TEXT_MUTED
                use sys_status_pill(_("ВКЛ") if is_on else _("ВЫКЛ"), tone=("ok" if is_on else "muted"), text_size=13)


# ==============================================================================
# 2. ПРОСМОТР ПЕРЕМЕННЫХ И PERSISTENT (_variable_viewer)
# ==============================================================================

screen _variable_viewer(title, all_entries, deleted_entries):
    layer config.interface_layer
    zorder 1010
    modal True

    default show_deleted = True
    default _var_filter = ""
    default _detail_entry = None    # (vn, value)

    python:
        _del_set = deleted_entries or set()
        _base = all_entries if show_deleted else [(n, v) for n, v in all_entries if n not in _del_set]
        _fq = _var_filter.strip().lower()
        if _fq:
            _entries = [(n, v) for n, v in _base if (_fq in str(n).lower()) or (_fq in str(v).lower())]
        else:
            _entries = _base

    use sys_backdrop(dim_alpha=0.76)

    fixed:
        align (0.5, 0.5)
        xsize 1480
        ysize 900

        fixed:
            xpos 0
            ypos 0
            xsize 1480
            ysize 834

            frame:
                background sys_safe_panel_bg()
                xfill True
                yfill True
                padding (36, 24)

                vbox:
                    spacing 12
                    xfill True
                    yfill True

                    hbox:
                        xfill True
                        yalign 0.5
                        hbox:
                            spacing 12
                            yalign 0.5
                            null width 34
                            add "gui/icons/ic_database.png" at ui_icon_tf(26, UI_ACCENT_ICE)
                            text "[title!tq]" style "twilight_title_text" size 30 text_align 0.0
                        hbox:
                            xalign 1.0
                            yalign 0.5
                            spacing 10
                            use sys_status_pill(__("Показано: {} из {}").format(len(_entries), len(all_entries)), tone="info", text_size=14)
                            if all_entries and _del_set:
                                button:
                                    style "sys_terminal_toolbar_btn"
                                    selected show_deleted
                                    action ToggleScreenVariable("show_deleted")
                                    text (_("Скрыть удалённые") if show_deleted else _("Показать удалённые")) style "sys_terminal_toolbar_btn_text"

                    # Панель фильтра
                    hbox:
                        xfill True
                        spacing 10
                        yalign 0.5
                        frame:
                            style "sys_terminal_inset"
                            xfill True
                            padding (12, 8)
                            hbox:
                                spacing 10
                                yalign 0.5
                                add "gui/icons/ic_search.png" at ui_icon_tf(18, UI_ACCENT_ICE)
                                if _detail_entry is None:
                                    input value ScreenVariableInputValue("_var_filter") length 64 font UI_FONT_BODY size 18 color UI_TEXT_PRIMARY copypaste True
                                else:
                                    text "[_var_filter!q]" font UI_FONT_BODY size 18 color UI_TEXT_MUTED
                        if _var_filter:
                            textbutton _("Сбросить фильтр") style "twilight_mini_btn" ysize 40 action SetScreenVariable("_var_filter", "")

                    use ui_section_divider()

                    # Список переменных
                    frame:
                        style "sys_terminal_code_frame"
                        xfill True
                        yfill True
                        padding (12, 10)

                        viewport:
                            xfill True
                            yfill True
                            scrollbars "both"
                            mousewheel True
                            draggable True
                            side_spacing 10

                            vbox:
                                spacing 5
                                xfill True

                                if not _entries:
                                    text _("Нет переменных, соответствующих фильтру.") font UI_FONT_BODY size 18 color UI_TEXT_MUTED xalign 0.5
                                else:
                                    for vn, val in _entries:
                                        $ _is_del = (vn in _del_set)
                                        button:
                                            style "sys_terminal_row_btn"
                                            padding (12, 7)
                                            action SetScreenVariable("_detail_entry", (vn, val))
                                            hbox:
                                                xfill True
                                                spacing 12
                                                yalign 0.5
                                                text "[vn!q]" font "DejaVuSans.woff2" size 15 bold True color (UI_STATUS_DANGER if _is_del else UI_ACCENT_ICE) xminimum 340
                                                text "=" font "DejaVuSans.woff2" size 15 color UI_TEXT_MUTED
                                                text "[val!q]" font "DejaVuSans.woff2" size 15 color (UI_TEXT_MUTED if _is_del else UI_TEXT_PRIMARY)

            use ui_panel_hydrangeas(tl_size=100, br_size=76)

        hbox:
            xpos 0
            ypos 852
            xsize 1480
            ysize 48
            text _("Нажмите на любую строку для полного просмотра и копирования значения") style "twilight_footer_hint_text" yalign 0.5
            textbutton _("Назад") style "twilight_button_secondary" xsize 170 ysize 44 xalign 1.0 yalign 0.5 action Return(True)

    # Pop-up детального просмотра переменной
    if _detail_entry is not None:
        $ _dn, _dv = _detail_entry
        use sys_modal_popup(
            _("Просмотр значения переменной"),
            icon="gui/icons/ic_database.png",
            tone="info",
            width=920,
            height=520,
            close_action=SetScreenVariable("_detail_entry", None),
            subtitle=_dn
        ):
            frame:
                style "sys_terminal_code_frame"
                ysize 270
                viewport:
                    xfill True
                    yfill True
                    scrollbars "both"
                    mousewheel True
                    draggable True
                    text _dv substitute False safe True font "DejaVuSans.woff2" size 16 color UI_TEXT_PRIMARY

            hbox:
                xalign 0.5
                spacing 14
                button:
                    style "twilight_button"
                    xsize 260
                    ysize 46
                    action Function(sys_copy_to_clipboard, "{} = {}".format(_dn, _dv), _("Переменная скопирована"))
                    hbox:
                        align (0.5, 0.5)
                        spacing 8
                        add "gui/icons/ic_copy.png" at ui_icon_tf(18, "#ffffff")
                        text _("Копировать строку") style "twilight_button_text" size 17
                textbutton _("Копировать значение"):
                    style "twilight_mini_btn"
                    ysize 46
                    action Function(sys_copy_to_clipboard, _dv, _("Значение скопировано"))
                textbutton _("Закрыть"):
                    style "twilight_button_secondary"
                    xsize 150
                    ysize 46
                    action SetScreenVariable("_detail_entry", None)

    if _detail_entry is None:
        key "game_menu" action Return(True)

    use sys_tooltip_overlay
    use sys_inline_toast


# ==============================================================================
# 3. АТРИБУТЫ ИЗОБРАЖЕНИЙ НА СЛОЯХ (_image_attributes)
# ==============================================================================

screen _image_attributes():
    layer config.interface_layer
    zorder 1010
    modal True

    use sys_backdrop(dim_alpha=0.76)

    fixed:
        align (0.5, 0.5)
        xsize 1340
        ysize 880

        fixed:
            xpos 0
            ypos 0
            xsize 1340
            ysize 814

            frame:
                background sys_safe_panel_bg()
                xfill True
                yfill True
                padding (36, 24)

                vbox:
                    spacing 12
                    xfill True
                    yfill True

                    hbox:
                        xfill True
                        yalign 0.5
                        hbox:
                            spacing 12
                            yalign 0.5
                            null width 34
                            add "gui/icons/ic_eye.png" at ui_icon_tf(26, UI_ACCENT_ICE)
                            text _("Атрибуты изображений на слоях") style "twilight_title_text" size 30 text_align 0.0
                        button:
                            style "twilight_mini_btn"
                            xalign 1.0
                            yalign 0.5
                            ysize 38
                            action Function(sys_copy_to_clipboard, _sys_collect_image_attributes_text(), _("Список слоёв скопирован"))
                            hbox:
                                spacing 6
                                yalign 0.5
                                add "gui/icons/ic_copy.png" at ui_icon_interactive(15)
                                text _("Копировать") style "twilight_mini_btn_text" size 16

                    use ui_section_divider()

                    viewport:
                        xfill True
                        yfill True
                        scrollbars "vertical"
                        mousewheel True
                        draggable True
                        side_spacing 10

                        vbox:
                            spacing 12
                            xfill True

                            for l in renpy.display.scenelists.ordered_layers:
                                python:
                                    _hid = renpy.get_hidden_tags(l)
                                    _shw = renpy.get_showing_tags(l, sort=True)
                                    _tr = renpy.layer_has_transforms(l)
                                    _tr_list = []
                                    if _tr.at_list:
                                        _tr_list.append("show layer")
                                    if _tr.camera:
                                        _tr_list.append("camera")
                                    if _tr.config_layer_transforms:
                                        _tr_list.append("config.layer_transforms")

                                if (not _hid and not _shw) or (l in renpy.config.context_clear_layers):
                                    continue

                                frame:
                                    style "twilight_card"
                                    padding (18, 12)
                                    vbox:
                                        spacing 8
                                        xfill True

                                        hbox:
                                            xfill True
                                            yalign 0.5
                                            spacing 10
                                            text _("Слой: [l]") style "twilight_section_title" size 19
                                            if _tr_list:
                                                $ _tr_str = ", ".join(_tr_list)
                                                use sys_status_pill("transforms: " + _tr_str, tone="warn", text_size=13)

                                        for _nm in _shw:
                                            $ _attrs = " ".join(renpy.get_attributes(_nm, layer=l))
                                            frame:
                                                style "sys_terminal_inset"
                                                padding (12, 6)
                                                hbox:
                                                    spacing 8
                                                    text "[_nm!q]" font "DejaVuSans.woff2" size 16 bold True color UI_ACCENT_ICE
                                                    if _attrs:
                                                        text "[_attrs!q]" font "DejaVuSans.woff2" size 16 color UI_TEXT_PRIMARY

                                        for _nm in _hid:
                                            $ _attrs = " ".join(renpy.get_attributes(_nm, layer=l))
                                            frame:
                                                style "sys_terminal_inset"
                                                padding (12, 6)
                                                hbox:
                                                    spacing 8
                                                    text "[_nm!q]" font "DejaVuSans.woff2" size 16 color UI_TEXT_MUTED
                                                    if _attrs:
                                                        text "[_attrs!q]" font "DejaVuSans.woff2" size 16 color UI_TEXT_MUTED
                                                    use sys_status_pill(_("скрыто"), tone="muted", text_size=12)

            use ui_panel_hydrangeas(tl_size=100, br_size=76)

        hbox:
            xpos 0
            ypos 832
            xsize 1340
            ysize 48
            text _("ESC — Вернуться") style "twilight_footer_hint_text" yalign 0.5
            textbutton _("Назад") style "twilight_button_secondary" xsize 170 ysize 44 xalign 1.0 yalign 0.5 action Return(True)

    key "game_menu" action Return(True)
    use sys_tooltip_overlay
    use sys_inline_toast


# ==============================================================================
# 4. ВЫБОР КООРДИНАТ НА ИЗОБРАЖЕНИИ (_image_location_picker + _image)
# ==============================================================================

screen _image_location_picker(image_files):
    layer config.interface_layer
    zorder 1010
    modal True

    default filter = ""
    $ _matched = [i for i in image_files if filter.lower() in i.lower()]

    use sys_backdrop(dim_alpha=0.76)

    fixed:
        align (0.5, 0.5)
        xsize 1380
        ysize 880

        fixed:
            xpos 0
            ypos 0
            xsize 1380
            ysize 814

            frame:
                background sys_safe_panel_bg()
                xfill True
                yfill True
                padding (36, 24)

                vbox:
                    spacing 12
                    xfill True
                    yfill True

                    hbox:
                        xfill True
                        yalign 0.5
                        hbox:
                            spacing 12
                            yalign 0.5
                            null width 34
                            add "gui/icons/ic_search.png" at ui_icon_tf(26, UI_ACCENT_ICE)
                            text _("Выбор координат на изображении") style "twilight_title_text" size 30 text_align 0.0
                        use sys_status_pill(__("Файлов: {} из {}").format(len(_matched), len(image_files)), tone="info", text_size=14)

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
                                input value ScreenVariableInputValue("filter") length 64 font UI_FONT_BODY size 18 color UI_TEXT_PRIMARY copypaste True
                        if filter:
                            textbutton _("Очистить") style "twilight_mini_btn" ysize 40 action SetScreenVariable("filter", "")

                    use ui_section_divider()

                    frame:
                        style "sys_terminal_code_frame"
                        xfill True
                        yfill True
                        padding (12, 10)

                        viewport:
                            xfill True
                            yfill True
                            scrollbars "both"
                            mousewheel True
                            draggable True
                            side_spacing 10

                            vbox:
                                spacing 4
                                xfill True
                                if not _matched:
                                    text _("Файлы не найдены.") font UI_FONT_BODY size 18 color UI_TEXT_MUTED xalign 0.5
                                else:
                                    for fn in _matched:
                                        button:
                                            style "sys_terminal_row_btn"
                                            padding (12, 7)
                                            action Return(fn)
                                            text "[fn!q]" font "DejaVuSans.woff2" size 16 color UI_TEXT_PRIMARY

            use ui_panel_hydrangeas(tl_size=100, br_size=76)

        hbox:
            xpos 0
            ypos 832
            xsize 1380
            ysize 48
            text _("Выберите изображение для замера координат точки или прямоугольника") style "twilight_footer_hint_text" yalign 0.5
            textbutton _("Назад") style "twilight_button_secondary" xsize 170 ysize 44 xalign 1.0 yalign 0.5 action Return(False)

    key "game_menu" action Return(False)
    use sys_tooltip_overlay
    use sys_inline_toast


screen _image_location_picker_image(image_name):
    layer config.interface_layer
    zorder 1015

    default ilpd = _SysImageLocationPickerData()

    viewport:
        edgescroll (40, 400)
        fixed:
            fit_first True
            add image_name
            areapicker:
                persist True
                add Solid("#74b1fd55")
                position ilpd.set_position
                changed ilpd.set_rectangle
                finished ilpd.finish_rectangle

    frame:
        style "sys_hud_capsule"
        align (0.01, 0.98)
        padding (16, 12)
        vbox:
            spacing 4
            text "[image_name!q]" font UI_FONT_BOLD size 15 color UI_ACCENT_ICE
            if ilpd.position:
                text __("Курсор: {}").format(repr(ilpd.position)) font "DejaVuSans.woff2" size 14 color UI_TEXT_PRIMARY
            if ilpd.rectangle and (ilpd.rectangle[2] or ilpd.rectangle[3]):
                text __("Прямоугольник (x, y, w, h): {}").format(repr(ilpd.rectangle)) font "DejaVuSans.woff2" size 14 color UI_STATUS_OK
            if ilpd.clipboard:
                text "[ilpd.clipboard!q]" font UI_FONT_MEDIUM size 14 color UI_STATUS_OK
            text _("ЛКМ / выделение — копировать  •  ПКМ / ESC — назад") font UI_FONT_BODY size 13 color UI_TEXT_MUTED

    key "game_menu" action Return(True)
    use sys_inline_toast


# ==============================================================================
# 5. ИНСПЕКТОР DISPLAYABLES И СТИЛЕЙ (_inspector, _style_inspector — Shift+I)
# ==============================================================================

screen _inspector(tree=None):
    layer config.interface_layer
    zorder 1010
    modal True

    default _insp_q = ""
    $ _tree_list = tree or []
    $ _iq = _insp_q.strip().lower()

    use sys_backdrop(dim_alpha=0.76)

    fixed:
        align (0.5, 0.5)
        xsize 1520
        ysize 900

        fixed:
            xpos 0
            ypos 0
            xsize 1520
            ysize 834

            frame:
                background sys_safe_panel_bg()
                xfill True
                yfill True
                padding (36, 24)

                vbox:
                    spacing 12
                    xfill True
                    yfill True

                    hbox:
                        xfill True
                        yalign 0.5
                        hbox:
                            spacing 12
                            yalign 0.5
                            null width 34
                            add "gui/icons/ic_eye.png" at ui_icon_tf(26, UI_ACCENT_ICE)
                            text _("Инспектор отображаемых элементов (Displayables)") style "twilight_title_text" size 28 text_align 0.0
                        use sys_status_pill(__("Узлов: {}").format(len(_tree_list)), tone="info", text_size=14)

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
                                input value ScreenVariableInputValue("_insp_q") length 48 font UI_FONT_BODY size 18 color UI_TEXT_PRIMARY copypaste True
                        if _insp_q:
                            textbutton _("Сброс") style "twilight_mini_btn" ysize 40 action SetScreenVariable("_insp_q", "")

                    use ui_section_divider()

                    if not _tree_list:
                        frame:
                            style "twilight_card"
                            padding (30, 40)
                            text _("Под курсором нет элементов для инспекции.") font UI_FONT_BODY size 19 color UI_TEXT_MUTED xalign 0.5
                    else:
                        frame:
                            style "sys_terminal_code_frame"
                            xfill True
                            yfill True
                            padding (12, 10)

                            viewport:
                                xfill True
                                yfill True
                                scrollbars "both"
                                mousewheel True
                                draggable True
                                side_spacing 10

                                vbox:
                                    spacing 5

                                    # Заголовки колонок
                                    hbox:
                                        spacing 12
                                        text _("Элемент дерева") font UI_FONT_BOLD size 15 color UI_ACCENT_ICE xminimum 460
                                        text _("Размер") font UI_FONT_BOLD size 15 color UI_ACCENT_ICE xminimum 120
                                        text _("Стиль (клик для инспекции)") font UI_FONT_BOLD size 15 color UI_ACCENT_ICE xminimum 300
                                        text _("Исходник") font UI_FONT_BOLD size 15 color UI_ACCENT_ICE

                                    use ui_section_divider()

                                    for depth, width, height, d in _tree_list:
                                        $ _repr_t = _sys_insp_repr(d)
                                        $ _sty_t = _sys_insp_format_style(d.style.parent)
                                        $ _loc_t = _sys_insp_format_location(d._location) if d._location else ""
                                        if _iq and (_iq not in _repr_t.lower()) and (_iq not in _sty_t.lower()) and (_iq not in _loc_t.lower()):
                                            continue

                                        $ _indent_t = ("  " * depth) + "\u2022 " + _repr_t
                                        frame:
                                            background Solid("#0e1d3abb")
                                            padding (10, 6)
                                            hbox:
                                                spacing 12
                                                yalign 0.5
                                                text "[_indent_t!q]" font "DejaVuSans.woff2" size 15 color UI_TEXT_PRIMARY xminimum 460
                                                text "[width:.0f]×[height:.0f]" font "DejaVuSans.woff2" size 15 color UI_TEXT_SECONDARY xminimum 120
                                                button:
                                                    style "sys_terminal_toolbar_btn"
                                                    ysize 30
                                                    xminimum 290
                                                    padding (10, 2)
                                                    action Show("_style_inspector", d=d)
                                                    text "[_sty_t!q]" font "DejaVuSans.woff2" size 14 color UI_ACCENT_ICE hover_color "#ffffff" yalign 0.5
                                                if d._location:
                                                    button:
                                                        style "sys_terminal_toolbar_btn"
                                                        ysize 30
                                                        padding (10, 2)
                                                        action _EditFile(d._location[0], d._location[1])
                                                        text "[_loc_t!q]" font "DejaVuSans.woff2" size 14 color UI_STATUS_OK hover_color "#ffffff" yalign 0.5

            use ui_panel_hydrangeas(tl_size=100, br_size=76)

        hbox:
            xpos 0
            ypos 852
            xsize 1520
            ysize 48
            text _("Нажмите на имя стиля для подробного разбора наследования  •  ESC — Закрыть") style "twilight_footer_hint_text" yalign 0.5
            textbutton _("Закрыть") style "twilight_button_secondary" xsize 170 ysize 44 xalign 1.0 yalign 0.5 action Return(True)

    key "game_menu" action Return(True)
    use sys_tooltip_overlay
    use sys_inline_toast


screen _style_inspector(d):
    layer config.interface_layer
    zorder 1020
    modal True

    $ _d_name = _sys_insp_repr(d)
    $ _styles = d.style.inspect()

    use sys_modal_popup(
        _("Инспектор стилей"),
        icon="gui/icons/ic_eye.png",
        tone="info",
        width=1180,
        height=780,
        close_action=Hide("_style_inspector"),
        subtitle=_d_name
    ):
        frame:
            style "sys_terminal_code_frame"
            xfill True
            ysize 540
            padding (14, 10)

            viewport:
                xfill True
                yfill True
                scrollbars "both"
                mousewheel True
                draggable True
                side_spacing 10

                vbox:
                    spacing 10
                    xfill True

                    for idx, (s_name, s_props) in enumerate(_styles):
                        frame:
                            style "sys_terminal_inset"
                            padding (14, 10)
                            vbox:
                                spacing 4
                                xfill True
                                if s_name is None:
                                    text "displayable:" font "DejaVuSans.woff2" size 16 bold True color UI_STATUS_OK
                                else:
                                    $ _sn = _sys_insp_format_style(s_name)
                                    text "style [_sn!q]:" font "DejaVuSans.woff2" size 16 bold True color UI_ACCENT_ICE

                                if not s_props:
                                    text _("    (нет влияющих свойств)") font UI_FONT_BODY size 15 color UI_TEXT_MUTED
                                elif idx == (len(_styles) - 1):
                                    text _("    (стандартные свойства по умолчанию опущены)") font UI_FONT_BODY size 15 color UI_TEXT_MUTED
                                else:
                                    for propname in sorted(s_props):
                                        $ _pv = _sys_insp_safe_repr(s_props[propname])
                                        hbox:
                                            spacing 10
                                            text "    [propname!q]" font "DejaVuSans.woff2" size 15 color UI_TEXT_SECONDARY xminimum 280
                                            text "[_pv!q]" font "DejaVuSans.woff2" size 15 color UI_TEXT_PRIMARY

        hbox:
            xalign 0.5
            spacing 14
            button:
                style "twilight_button"
                xsize 260
                ysize 44
                action Function(sys_copy_to_clipboard, _sys_collect_style_dump(d), _("Свойства стилей скопированы"))
                hbox:
                    align (0.5, 0.5)
                    spacing 8
                    add "gui/icons/ic_copy.png" at ui_icon_tf(17, "#ffffff")
                    text _("Копировать стили") style "twilight_button_text" size 17
            textbutton _("Закрыть") style "twilight_button_secondary" xsize 160 ysize 44 action Hide("_style_inspector")

    use sys_tooltip_overlay
    use sys_inline_toast


################################################################################
## 8. Dev-просмотрщик всех сюжетных стадий CTC-сердец (Серафина и Нари)
################################################################################

screen _sys_heart_ctc_preview():
    modal True
    zorder 250

    default _shatter_gen = 0

    if not config.developer:
        on "show" action Hide("_sys_heart_ctc_preview")
    else:
        $ _sera_cards = [
            ("ctc_seraphina_intact", _("Флешбэки / Гл. 8"), _("Целое светлое сердце")),
            ("ctc_seraphina_crack1", _("Гл. 4.0 Сад"), _("Стадия 1 — нить сверху")),
            ("ctc_seraphina_crack2", _("Гл. 4.5 Концерт"), _("Стадия 2 — ветвление 1/3")),
            ("ctc_seraphina_crack3", _("Пентхаус / 10"), _("Стадия 3 — разлом 2/3")),
            ("ctc_seraphina_crack4", _("11-deadwall бой"), _("Стадия 4 — крит. раскол")),
            ("ctc_seraphina_bandaged", _("6-ayame.rpy"), _("Белый бинт и покой")),
            ("ctc_seraphina_shatter", _("Гибель лже-Серафины"), _("Разрыв и потеря цвета")),
        ]
        $ _nari_cards = [
            ("ctc_nari_intact", _("1-nari / начало Гл. 8"), _("Целое тёмное сердце")),
            ("ctc_nari_cracked", _("3-lily / 5-sera / Гл. 8"), _("Надтреснутое с дрожью")),
            ("ctc_nari_shatter", _("11-deadwall / Гл. 8.16"), _("Разрыв и потеря цвета")),
        ]

        use sys_modal_popup(
            title=_("Предпросмотр CTC-сердец (Developer)"),
            subtitle=_("Живой тест всех сюжетных стадий Серафины и Нари в масштабе 2× (68 px) и игровом 1:1 (34 px)"),
            icon="gui/icons/ic_eye.png",
            tone="info",
            width=1420,
            height=840,
            close_action=[Function(_ctc_clear_preview_cache), Hide("_sys_heart_ctc_preview")],
            hydrangeas=True,
        ):
            viewport:
                xfill True
                ysize 610
                scrollbars "vertical"
                mousewheel True
                draggable True

                vbox:
                    spacing 18
                    xfill True

                    # --- Блок 1: Серафина (7 стадий) ---
                    hbox:
                        spacing 12
                        yalign 0.5
                        text _("Серафина") font UI_FONT_DISPLAY_BOLD size 24 color c_seraphina
                        use sys_status_pill(_("7 стадий"), tone="info", text_size=14)

                    hbox:
                        spacing 12
                        xfill True
                        for _img, _title, _desc in _sera_cards[:4]:
                            frame:
                                style "twilight_card"
                                xsize 318
                                ysize 216
                                padding (14, 12)
                                vbox:
                                    xfill True
                                    spacing 6
                                    fixed:
                                        xysize (76, 76)
                                        xalign 0.5
                                        add _ctc_get_preview_displayable(_img, 68, _shatter_gen) align (0.5, 0.5)
                                    hbox:
                                        xalign 0.5
                                        spacing 10
                                        yalign 0.5
                                        text _("Серафина") font gui.name_text_font size 32 color c_seraphina outlines [(2, "#060e1fcc", 0, 1)] yalign 0.5
                                        fixed:
                                            xysize (34, 34)
                                            yalign 0.5
                                            add _ctc_get_preview_displayable(_img, 34, _shatter_gen) xalign 0.0 yalign 0.5
                                    text _title font UI_FONT_SEMIBOLD size 16 color UI_TEXT_PRIMARY xalign 0.5
                                    text _desc font UI_FONT_BODY size 14 color UI_TEXT_MUTED xalign 0.5

                    hbox:
                        spacing 12
                        xalign 0.5
                        for _img, _title, _desc in _sera_cards[4:]:
                            frame:
                                style "twilight_card"
                                xsize 356
                                ysize 216
                                padding (14, 12)
                                vbox:
                                    xfill True
                                    spacing 6
                                    fixed:
                                        xysize (76, 76)
                                        xalign 0.5
                                        add _ctc_get_preview_displayable(_img, 68, _shatter_gen) align (0.5, 0.5)
                                    hbox:
                                        xalign 0.5
                                        spacing 10
                                        yalign 0.5
                                        text _("Серафина") font gui.name_text_font size 32 color c_seraphina outlines [(2, "#060e1fcc", 0, 1)] yalign 0.5
                                        fixed:
                                            xysize (34, 34)
                                            yalign 0.5
                                            add _ctc_get_preview_displayable(_img, 34, _shatter_gen) xalign 0.0 yalign 0.5
                                    text _title font UI_FONT_SEMIBOLD size 16 color UI_TEXT_PRIMARY xalign 0.5
                                    text _desc font UI_FONT_BODY size 14 color UI_TEXT_MUTED xalign 0.5

                    use ui_section_divider()

                    # --- Блок 2: Нари (3 стадии) ---
                    hbox:
                        spacing 12
                        yalign 0.5
                        text _("Нари") font UI_FONT_DISPLAY_BOLD size 24 color "#c070e0"
                        use sys_status_pill(_("3 стадии"), tone="info", text_size=14)

                    hbox:
                        spacing 12
                        xalign 0.5
                        for _img, _title, _desc in _nari_cards:
                            frame:
                                style "twilight_card"
                                xsize 356
                                ysize 216
                                padding (14, 12)
                                vbox:
                                    xfill True
                                    spacing 6
                                    fixed:
                                        xysize (76, 76)
                                        xalign 0.5
                                        add _ctc_get_preview_displayable(_img, 68, _shatter_gen) align (0.5, 0.5)
                                    hbox:
                                        xalign 0.5
                                        spacing 10
                                        yalign 0.5
                                        text _("Нари") font gui.name_text_font size 32 color "#c070e0" outlines [(2, "#060e1fcc", 0, 1)] yalign 0.5
                                        fixed:
                                            xysize (34, 34)
                                            yalign 0.5
                                            add _ctc_get_preview_displayable(_img, 34, _shatter_gen) xalign 0.0 yalign 0.5
                                    text _title font UI_FONT_SEMIBOLD size 16 color UI_TEXT_PRIMARY xalign 0.5
                                    text _desc font UI_FONT_BODY size 14 color UI_TEXT_MUTED xalign 0.5

            hbox:
                xalign 0.5
                spacing 16
                button:
                    style "twilight_button"
                    xsize 280
                    ysize 46
                    action SetScreenVariable("_shatter_gen", _shatter_gen + 1)
                    hbox:
                        align (0.5, 0.5)
                        spacing 8
                        add "gui/icons/ic_refresh.png" at ui_icon_tf(18, "#ffffff")
                        text _("Повторить разрыв") style "twilight_button_text" size 17
                textbutton _("Закрыть") style "twilight_button_secondary" xsize 180 ysize 46 action [Function(_ctc_clear_preview_cache), Hide("_sys_heart_ctc_preview")]

        use sys_tooltip_overlay
