################################################################################
## Semitone Resonance — Хаб калибровки и тестирования геймпада
## Переработка _gamepad_select, _gamepad_control + live-тестер (_sys_gamepad_tester)
## Единая дизайн-система «Сумеречная гортензия»
################################################################################

init offset = 5

default persistent.gamepad_glyph_style = "xbox"

init 5 python:
    import os as _sys_gp_os

    # Временное состояние калибровки и тестера (не сохраняется в сейвах)
    _sys_gp_rt = {
        "conflict": None,
        "tester_buttons": set(),
        "tester_raw_buttons": [],
        "tester_axes": {},
        "tester_hats": {},
        "tester_last_event": "",
        "tester_drift": False,
        "tester_is_mapped": False,
    }

    # Справочник всех 21 шагов калибровки Ren'Py
    SYS_GP_STEPS = {
        "a": {
            "glow": "gui/controls/gp_glow_a.png",
            "dir": None,
            "glyphs": {"xbox": "A", "playstation": _("× (Крест)"), "switch": _("B (Нижняя)")},
            "title": _("Нижняя кнопка действия"),
            "desc": _("Подтверждение выбора и продвижение диалога."),
        },
        "b": {
            "glow": "gui/controls/gp_glow_b.png",
            "dir": None,
            "glyphs": {"xbox": "B", "playstation": _("○ (Круг)"), "switch": _("A (Правая)")},
            "title": _("Правая кнопка действия"),
            "desc": _("Отмена, возврат назад и открытие игрового меню."),
        },
        "x": {
            "glow": "gui/controls/gp_glow_x.png",
            "dir": None,
            "glyphs": {"xbox": "X", "playstation": _("□ (Квадрат)"), "switch": _("Y (Левая)")},
            "title": _("Левая кнопка действия"),
            "desc": _("Удержание для быстрого пропуска прочитанных реплик."),
        },
        "y": {
            "glow": "gui/controls/gp_glow_y.png",
            "dir": None,
            "glyphs": {"xbox": "Y", "playstation": _("△ (Треугольник)"), "switch": _("X (Верхняя)")},
            "title": _("Верхняя кнопка действия"),
            "desc": _("Скрытие интерфейса для чистого просмотра арта."),
        },
        "back": {
            "glow": "gui/controls/gp_glow_back.png",
            "dir": None,
            "glyphs": {"xbox": "View / Back", "playstation": "Create / Share", "switch": "− (Minus)"},
            "title": _("Левая системная кнопка"),
            "desc": _("Вспомогательная кнопка контроллера."),
        },
        "guide": {
            "glow": None,
            "dir": "HOME",
            "glyphs": {"xbox": "Xbox / Guide", "playstation": "PS Button", "switch": "Home"},
            "title": _("Центральная кнопка (Guide / Home)"),
            "desc": _("Если кнопка не определяется ОС или открывает оверлей, нажмите «Пропустить»."),
        },
        "start": {
            "glow": "gui/controls/gp_glow_start.png",
            "dir": None,
            "glyphs": {"xbox": "Menu / Start", "playstation": "Options", "switch": "+ (Plus)"},
            "title": _("Правая системная кнопка"),
            "desc": _("Открытие меню паузы и сохранений."),
        },
        "leftstick": {
            "glow": "gui/controls/gp_glow_lstick.png",
            "dir": "L3",
            "glyphs": {"xbox": _("L3 (Нажатие LS)"), "playstation": "L3", "switch": _("Нажатие L-Stick")},
            "title": _("Нажатие левого стика (L3)"),
            "desc": _("Нажмите на левый аналоговый стик до щелчка."),
        },
        "rightstick": {
            "glow": "gui/controls/gp_glow_rstick.png",
            "dir": "R3",
            "glyphs": {"xbox": _("R3 (Нажатие RS)"), "playstation": "R3", "switch": _("Нажатие R-Stick")},
            "title": _("Нажатие правого стика (R3)"),
            "desc": _("Нажмите на правый аналоговый стик до щелчка."),
        },
        "leftshoulder": {
            "glow": "gui/controls/gp_glow_lb.png",
            "dir": None,
            "glyphs": {"xbox": "LB", "playstation": "L1", "switch": "L"},
            "title": _("Левый бампер"),
            "desc": _("Откат диалога на предыдущую реплику."),
        },
        "rightshoulder": {
            "glow": "gui/controls/gp_glow_rb.png",
            "dir": None,
            "glyphs": {"xbox": "RB", "playstation": "R1", "switch": "R"},
            "title": _("Правый бампер"),
            "desc": _("Переход вперёд после отката диалога."),
        },
        "dpup": {
            "glow": "gui/controls/gp_glow_dpad.png",
            "dir": "▲",
            "glyphs": {"xbox": "D-Pad ▲", "playstation": _("Крестовина ▲"), "switch": "D-Pad ▲"},
            "title": _("Крестовина: Вверх"),
            "desc": _("Нажмите верхнее направление на крестовине."),
        },
        "dpdown": {
            "glow": "gui/controls/gp_glow_dpad.png",
            "dir": "▼",
            "glyphs": {"xbox": "D-Pad ▼", "playstation": _("Крестовина ▼"), "switch": "D-Pad ▼"},
            "title": _("Крестовина: Вниз"),
            "desc": _("Нажмите нижнее направление на крестовине."),
        },
        "dpleft": {
            "glow": "gui/controls/gp_glow_dpad.png",
            "dir": "◀",
            "glyphs": {"xbox": "D-Pad ◀", "playstation": _("Крестовина ◀"), "switch": "D-Pad ◀"},
            "title": _("Крестовина: Влево"),
            "desc": _("Нажмите левое направление на крестовине."),
        },
        "dpright": {
            "glow": "gui/controls/gp_glow_dpad.png",
            "dir": "▶",
            "glyphs": {"xbox": "D-Pad ▶", "playstation": _("Крестовина ▶"), "switch": "D-Pad ▶"},
            "title": _("Крестовина: Вправо"),
            "desc": _("Нажмите правое направление на крестовине."),
        },
        "leftx": {
            "glow": "gui/controls/gp_glow_lstick.png",
            "dir": "← →",
            "glyphs": {"xbox": _("L-Stick (Ось X)"), "playstation": _("Левый стик (← →)"), "switch": "L-Stick (← →)"},
            "title": _("Левый стик: Влево / Вправо"),
            "desc": _("Отклоните левый стик до упора вправо или влево."),
        },
        "lefty": {
            "glow": "gui/controls/gp_glow_lstick.png",
            "dir": "↑ ↓",
            "glyphs": {"xbox": _("L-Stick (Ось Y)"), "playstation": _("Левый стик (↑ ↓)"), "switch": "L-Stick (↑ ↓)"},
            "title": _("Левый стик: Вверх / Вниз"),
            "desc": _("Отклоните левый стик до упора вверх или вниз."),
        },
        "rightx": {
            "glow": "gui/controls/gp_glow_rstick.png",
            "dir": "← →",
            "glyphs": {"xbox": _("R-Stick (Ось X)"), "playstation": _("Правый стик (← →)"), "switch": "R-Stick (← →)"},
            "title": _("Правый стик: Влево / Вправо"),
            "desc": _("Отклоните правый стик до упора вправо или влево."),
        },
        "righty": {
            "glow": "gui/controls/gp_glow_rstick.png",
            "dir": "↑ ↓",
            "glyphs": {"xbox": _("R-Stick (Ось Y)"), "playstation": _("Правый стик (↑ ↓)"), "switch": "R-Stick (↑ ↓)"},
            "title": _("Правый стик: Вверх / Вниз"),
            "desc": _("Отклоните правый стик до упора вверх или вниз."),
        },
        "lefttrigger": {
            "glow": "gui/controls/gp_glow_lt.png",
            "dir": "LT",
            "glyphs": {"xbox": _("LT (Триггер)"), "playstation": _("L2 (Триггер)"), "switch": "ZL"},
            "title": _("Левый триггер"),
            "desc": _("Нажмите левый аналоговый курок до конца."),
        },
        "righttrigger": {
            "glow": "gui/controls/gp_glow_rt.png",
            "dir": "RT",
            "glyphs": {"xbox": _("RT (Триггер)"), "playstation": _("R2 (Триггер)"), "switch": "ZR"},
            "title": _("Правый триггер"),
            "desc": _("Нажмите правый аналоговый курок до конца."),
        },
    }

    SYS_GP_ORDERED_CONTROLS = [
        "a", "b", "x", "y",
        "back", "guide", "start",
        "leftstick", "rightstick",
        "leftshoulder", "rightshoulder",
        "dpup", "dpdown", "dpleft", "dpright",
        "leftx", "lefty", "rightx", "righty",
        "lefttrigger", "righttrigger",
    ]

    def sys_gp_get_glyph_style():
        st = getattr(persistent, "gamepad_glyph_style", "xbox")
        return st if st in ("xbox", "playstation", "switch") else "xbox"

    def sys_gp_set_glyph_style(style_id):
        if style_id not in ("xbox", "playstation", "switch"):
            style_id = "xbox"
        persistent.gamepad_glyph_style = style_id
        renpy.save_persistent()
        sys_play_sfx("tab")
        renpy.restart_interaction()

    def sys_gp_glyph(control):
        meta = SYS_GP_STEPS.get(control)
        if not meta:
            return str(control).upper()
        return __(meta["glyphs"].get(sys_gp_get_glyph_style(), str(control).upper()))

    def sys_gp_db_path():
        return _sys_gp_os.path.join(renpy.config.renpy_base, "gamecontrollerdb.txt")

    def sys_gp_get_guid(index):
        try:
            import renpy.pygame as _pg
            g = _pg.controller.Controller(index).get_guid_string()
            return str(g) if g else None
        except Exception:
            return None

    def sys_gp_is_controller(index):
        try:
            import renpy.pygame as _pg
            return bool(_pg.controller.Controller(index).is_controller())
        except Exception:
            return False

    def sys_gp_has_custom_mapping(guid):
        if not guid:
            return False
        path = sys_gp_db_path()
        try:
            if not _sys_gp_os.path.isfile(path):
                return False
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                for line in fh:
                    if line.startswith(guid + ","):
                        return True
        except Exception:
            return False
        return False

    def sys_gp_delete_custom_mapping(guid):
        if not guid:
            return False
        path = sys_gp_db_path()
        try:
            if not _sys_gp_os.path.isfile(path):
                return False
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                lines = fh.readlines()
            kept = [ln for ln in lines if not ln.startswith(guid + ",")]
            if len(kept) == len(lines):
                return False
            with open(path, "w", encoding="utf-8") as fh:
                fh.writelines(kept)
            renpy.display.controller.load_mappings()
            sys_play_sfx("confirm")
            sys_show_toast(_("Пользовательская калибровка удалена"), tone="ok")
            return True
        except Exception as e:
            sys_play_sfx("danger")
            sys_show_toast(__("Не удалось обновить gamecontrollerdb.txt: {}").format(e), tone="danger")
            return False

    def sys_gp_scan_joysticks():
        import renpy.pygame as _pg
        found = []
        try:
            cnt = renpy.display.joystick.count()
        except Exception:
            cnt = 0
        for i in range(cnt):
            try:
                j = _pg.joystick.Joystick(i)
                j.init()
                name = j.get_name()
                j.quit()
            except Exception:
                continue
            if name is None:
                continue
            found.append((i, name))
        return found

    class _SysGamepadEventWatcher(renpy.Displayable):
        """Улучшенный перехватчик калибровки с отчётом о конфликте дубликата."""

        def __init__(self, mappings):
            super(_SysGamepadEventWatcher, self).__init__()
            self.mappings = dict(mappings)
            self.reverse_map = {v: k for k, v in self.mappings.items()}

        def render(self, width, height, st, at):
            return renpy.Render(0, 0)

        def event(self, ev, x, y, st):
            import renpy.pygame as _pg
            binding = None
            if ev.type == _pg.JOYBUTTONDOWN:
                binding = "b{}".format(ev.button)
            elif ev.type == _pg.JOYAXISMOTION and abs(ev.value) > 0.6:
                binding = "a{}".format(ev.axis)
            elif ev.type == _pg.JOYHATMOTION and (ev.value != 0):
                binding = "h{}.{}".format(ev.hat, ev.value)

            if binding is None:
                return None

            if binding not in self.reverse_map:
                _sys_gp_rt["conflict"] = None
                sys_play_sfx("confirm")
                return binding

            if len(self.mappings) >= 2 and self.mappings.get("a") == binding:
                _sys_gp_rt["conflict"] = None
                sys_play_sfx("click")
                return "skip"

            if len(self.mappings) >= 3 and self.mappings.get("b") == binding:
                _sys_gp_rt["conflict"] = None
                sys_play_sfx("back")
                return "back"

            owner = self.reverse_map.get(binding, "?")
            owner_lbl = sys_gp_glyph(owner)
            _sys_gp_rt["conflict"] = __("Ввод {} уже привязан к «{}» — нажмите другую кнопку или «Пропустить».").format(binding, owner_lbl)
            sys_play_sfx("locked")
            renpy.restart_interaction()
            return None

    class _SysGamepadTesterSession(object):
        """Читает состояние подключённого контроллера/джойстика в реальном времени."""

        def __init__(self, index):
            import renpy.pygame as _pg
            self.index = index
            self.ctrl = None
            self.joy = None
            self.name = __("Геймпад #{}").format(index)
            self.is_mapped = False
            self._pg = _pg

        def start(self):
            renpy.display.controller.quit(self.index)
            try:
                c = self._pg.controller.Controller(self.index)
                if c.is_controller():
                    c.init()
                    self.ctrl = c
                    self.name = c.get_name() or self.name
                    self.is_mapped = True
            except Exception:
                self.ctrl = None

            if self.ctrl is None:
                try:
                    j = self._pg.joystick.Joystick(self.index)
                    j.init()
                    self.joy = j
                    self.name = j.get_name() or self.name
                except Exception:
                    self.joy = None

            _sys_gp_rt["tester_is_mapped"] = self.is_mapped
            _sys_gp_rt["tester_last_event"] = __("Нажимайте кнопки и двигайте стики для проверки")
            self.poll()

        def poll(self):
            active_glows = set()
            raw_btns = []
            axes = {"lx": 0.0, "ly": 0.0, "rx": 0.0, "ry": 0.0, "lt": 0.0, "rt": 0.0}
            drift = False

            if self.ctrl is not None:
                btn_map = {
                    "a": "gp_a",
                    "b": "gp_b",
                    "x": "gp_x",
                    "y": "gp_y",
                    "back": "gp_back",
                    "start": "gp_start",
                    "leftshoulder": "gp_lb",
                    "rightshoulder": "gp_rb",
                    "leftstick": "gp_lstick",
                    "rightstick": "gp_rstick",
                    "dpup": "gp_dpad",
                    "dpdown": "gp_dpad",
                    "dpleft": "gp_dpad",
                    "dpright": "gp_dpad",
                }
                for b_idx in range(15):
                    try:
                        if self.ctrl.get_button(b_idx):
                            b_name = self._pg.controller.get_string_for_button(b_idx)
                            raw_btns.append(sys_gp_glyph(b_name))
                            g = btn_map.get(b_name)
                            if g:
                                active_glows.add(g)
                    except Exception:
                        pass

                axis_map = {
                    "leftx": "lx",
                    "lefty": "ly",
                    "rightx": "rx",
                    "righty": "ry",
                    "lefttrigger": "lt",
                    "righttrigger": "rt",
                }
                for a_idx in range(6):
                    try:
                        a_name = self._pg.controller.get_string_for_axis(a_idx)
                        val = self.ctrl.get_axis(a_idx) / 32767.0
                        val = max(-1.0, min(1.0, val))
                        k = axis_map.get(a_name)
                        if k:
                            axes[k] = val
                    except Exception:
                        pass

                if abs(axes["lx"]) > 0.25 or abs(axes["ly"]) > 0.25:
                    active_glows.add("gp_lstick")
                if abs(axes["rx"]) > 0.25 or abs(axes["ry"]) > 0.25:
                    active_glows.add("gp_rstick")
                if axes["lt"] > 0.15:
                    active_glows.add("gp_lt")
                if axes["rt"] > 0.15:
                    active_glows.add("gp_rt")

                # Детекция потенциального дрифта (малое паразитное отклонение)
                for k in ("lx", "ly", "rx", "ry"):
                    if 0.12 < abs(axes[k]) < 0.35:
                        drift = True

            elif self.joy is not None:
                try:
                    for b_idx in range(self.joy.get_numbuttons()):
                        if self.joy.get_button(b_idx):
                            raw_btns.append("b{}".format(b_idx))
                    num_ax = self.joy.get_numaxes()
                    keys = ("lx", "ly", "rx", "ry", "lt", "rt")
                    for a_idx in range(min(num_ax, len(keys))):
                        axes[keys[a_idx]] = max(-1.0, min(1.0, float(self.joy.get_axis(a_idx))))
                except Exception:
                    pass

            _sys_gp_rt["tester_buttons"] = active_glows
            _sys_gp_rt["tester_raw_buttons"] = raw_btns
            _sys_gp_rt["tester_axes"] = axes
            _sys_gp_rt["tester_drift"] = drift
            if raw_btns:
                _sys_gp_rt["tester_last_event"] = __("Активные кнопки: {}").format(", ".join(raw_btns))
            renpy.restart_interaction()

        def stop(self):
            try:
                if self.ctrl is not None:
                    self.ctrl.quit()
            except Exception:
                pass
            try:
                if self.joy is not None:
                    self.joy.quit()
            except Exception:
                pass
            renpy.display.controller.start(self.index)

    def _sys_gamepad_calibrate_flow(index=None):
        """Улучшенный мастер калибровки и тестирования геймпада (совместим с _gamepad.calibrate)."""
        import renpy.pygame as _pg

        while index is None:
            joysticks = sys_gp_scan_joysticks()
            choice = renpy.call_screen("_gamepad_select", joysticks)

            if choice == "cancel" or choice is None:
                return
            elif choice == "rescan":
                sys_play_sfx("tab")
                sys_show_toast(_("Список устройств обновлён"), tone="info", duration=1.8)
                continue
            elif isinstance(choice, tuple) and len(choice) == 2 and choice[0] == "test":
                test_idx = choice[1]
                sess = _SysGamepadTesterSession(test_idx)
                sess.start()
                try:
                    t_res = renpy.call_screen("_sys_gamepad_tester", sess)
                finally:
                    sess.stop()
                if t_res == "calibrate":
                    index = test_idx
                    break
                continue
            elif isinstance(choice, tuple) and len(choice) == 2 and choice[0] == "reset_guid":
                sys_gp_delete_custom_mapping(choice[1])
                continue
            else:
                index = choice
                break

        renpy.display.controller.quit(index)

        platform = _pg.get_platform()
        guid = sys_gp_get_guid(index)
        if guid is None:
            renpy.display.controller.start(index)
            sys_show_toast(_("Не удалось получить GUID контроллера"), tone="danger")
            return

        joy = renpy.display.joystick.get(index)
        if joy is None:
            renpy.display.controller.start(index)
            return

        joy.init()
        name = joy.get_name() or __("Геймпад #{}").format(index)
        renpy.config.pass_joystick_events = True
        _sys_gp_rt["conflict"] = None

        renpy.pause(0.20)

        buttons = [
            "a", "b", "x", "y", "back", "guide", "start",
            "leftstick", "rightstick", "leftshoulder", "rightshoulder",
            "dpup", "dpdown", "dpleft", "dpright",
        ]
        axes = ["leftx", "lefty", "rightx", "righty", "lefttrigger", "righttrigger"]
        controls = [(c, "button") for c in buttons] + [(c, "axis") for c in axes]

        i = 0
        mappings = {}
        fail = False

        try:
            while i < len(controls):
                control, kind = controls[i]
                if control in mappings:
                    del mappings[control]

                result = renpy.call_screen(
                    "_gamepad_control",
                    name,
                    control,
                    kind,
                    mappings,
                    "back" if i else None,
                    i + 1,
                    len(controls),
                )

                if result == "skip":
                    _sys_gp_rt["conflict"] = None
                    i += 1
                elif result == "back":
                    _sys_gp_rt["conflict"] = None
                    i = max(0, i - 1)
                elif result == "cancel":
                    fail = True
                    break
                else:
                    mappings[control] = result
                    _sys_gp_rt["conflict"] = None
                    i += 1
        finally:
            try:
                joy.quit()
            except Exception:
                pass
            renpy.config.pass_joystick_events = False

        if fail:
            renpy.display.controller.start(index)
            return

        mapping = guid + "," + name + ",platform:" + platform
        for k, v in sorted(mappings.items()):
            mapping += ",{}:{}".format(k, v)

        save_err = None
        try:
            with open(sys_gp_db_path(), "a", encoding="utf-8") as fh:
                fh.write(mapping + "\n")
        except Exception as e:
            save_err = str(e)
        finally:
            renpy.display.controller.load_mappings()
            renpy.display.controller.start(index)

        post_action = renpy.call_screen(
            "_sys_gamepad_result",
            name=name,
            bound_count=len(mappings),
            total_count=len(controls),
            mapping_str=mapping,
            error_msg=save_err,
        )

        if post_action == "test":
            sess = _SysGamepadTesterSession(index)
            sess.start()
            try:
                renpy.call_screen("_sys_gamepad_tester", sess)
            finally:
                sess.stop()

    # Подменяем штатную функцию калибровки на улучшенный мастер с 100% совместимостью
    _gamepad.calibrate = _sys_gamepad_calibrate_flow

    def _sys_open_gamepad_hub():
        renpy.invoke_in_new_context(_gamepad.calibrate)


transform sys_gp_preview_scale:
    zoom 0.80
    align (0.5, 0.5)

transform sys_gp_tester_scale:
    zoom 0.80
    align (0.5, 0.45)

# ==============================================================================
# ЭКРАН 1: ВЫБОР ГЕЙМПАДА И ХАБ УПРАВЛЕНИЯ (_gamepad_select)
# ==============================================================================

screen _gamepad_select(joysticks):
    layer config.interface_layer
    zorder 1510
    modal True

    default _confirm_reset = None   # (guid, name)
    $ _glyph_st = sys_gp_get_glyph_style()
    $ _pad_mode = getattr(_preferences, "pad_enabled", True)

    on "show" action Function(sys_play_sfx, "panel_open")
    use sys_backdrop(dim_alpha=0.72)

    fixed:
        align (0.5, 0.5)
        xsize 1360
        ysize 880
        at (twilight_panel_in if sys_gpu_anim_enabled() else None)

        fixed:
            xpos 0
            ypos 0
            xsize 1360
            ysize 814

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
                                    add "gui/icons/ic_gamepad.png" at ui_icon_tf(30, UI_ACCENT_ICE)
                                    text _("Хаб и калибровка геймпада"):
                                        style "twilight_title_text"
                                        size 34
                                        text_align 0.0

                            hbox:
                                xalign 1.0
                                yalign 0.5
                                spacing 8

                                button:
                                    style "twilight_mini_btn"
                                    ysize 40
                                    padding (14, 6)
                                    action Return("rescan")
                                    tooltip _("Пересканировать подключённые USB и Bluetooth контроллеры")
                                    hbox:
                                        spacing 8
                                        yalign 0.5
                                        add "gui/icons/ic_refresh.png" at ui_icon_interactive(17)
                                        text _("Обновить список") style "twilight_mini_btn_text" size 17

                        use ui_section_divider()

                    # Основное содержимое
                    vbox:
                        xpos 0
                        ypos 74
                        xfill True
                        ysize 686
                        spacing 14

                        # Верхняя полоса: раскладка обозначений + статус поддержки
                        frame:
                            style "twilight_card"
                            padding (20, 14)
                            hbox:
                                xfill True
                                yalign 0.5
                                spacing 18

                                vbox:
                                    spacing 2
                                    yalign 0.5
                                    text _("Стиль обозначений кнопок") style "twilight_card_title" size 19
                                    text _("Используется в подсказках калибровки и тестере контроллера.") style "twilight_hint_text" size 16

                                hbox:
                                    xalign 1.0
                                    yalign 0.5
                                    spacing 8

                                    button:
                                        style "twilight_chip_btn"
                                        xsize 150
                                        ysize 42
                                        selected (_glyph_st == "xbox")
                                        action Function(sys_gp_set_glyph_style, "xbox")
                                        text "Xbox" style "twilight_chip_text" size 17

                                    button:
                                        style "twilight_chip_btn"
                                        xsize 170
                                        ysize 42
                                        selected (_glyph_st == "playstation")
                                        action Function(sys_gp_set_glyph_style, "playstation")
                                        text "PlayStation" style "twilight_chip_text" size 17

                                    button:
                                        style "twilight_chip_btn"
                                        xsize 150
                                        ysize 42
                                        selected (_glyph_st == "switch")
                                        action Function(sys_gp_set_glyph_style, "switch")
                                        text "Switch" style "twilight_chip_text" size 17

                        # Предупреждение если геймпады отключены в настройках
                        if _pad_mode is False:
                            frame:
                                style "twilight_card_danger"
                                padding (20, 12)
                                hbox:
                                    xfill True
                                    yalign 0.5
                                    spacing 14
                                    add "gui/icons/ic_warning.png" at ui_icon_tf(24, UI_STATUS_DANGER)
                                    text _("Поддержка геймпадов сейчас отключена в системных параметрах Ren'Py.") font UI_FONT_MEDIUM size 18 color "#ffe4e6" yalign 0.5
                                    textbutton _("Включить сейчас"):
                                        style "twilight_button_ok"
                                        xsize 200
                                        ysize 40
                                        xalign 1.0
                                        action [SetField(_preferences, "pad_enabled", True), Function(renpy.save_persistent), Return("rescan")]

                        # Список подключённых геймпадов
                        viewport:
                            xfill True
                            yfill True
                            scrollbars "vertical"
                            mousewheel True
                            draggable True
                            side_spacing 12

                            vbox:
                                spacing 12
                                xfill True

                                if not joysticks:
                                    frame:
                                        style "twilight_card"
                                        padding (32, 46)
                                        vbox:
                                            xalign 0.5
                                            spacing 14
                                            add "gui/icons/ic_gamepad.png" at ui_icon_tf(56, UI_TEXT_MUTED):
                                                xalign 0.5
                                            text _("Подключённые геймпады не обнаружены"):
                                                font UI_FONT_DISPLAY_BOLD
                                                size 28
                                                color UI_TEXT_PRIMARY
                                                xalign 0.5
                                            text _("Подключите контроллер Xbox, PlayStation, Switch или совместимый USB/Bluetooth геймпад, затем нажмите «Обновить список»."):
                                                font UI_FONT_BODY
                                                size 18
                                                color UI_TEXT_SECONDARY
                                                text_align 0.5
                                                xalign 0.5
                                                xmaximum 760
                                            null height 6
                                            button:
                                                style "twilight_button"
                                                xsize 260
                                                ysize 48
                                                xalign 0.5
                                                action Return("rescan")
                                                hbox:
                                                    align (0.5, 0.5)
                                                    spacing 10
                                                    add "gui/icons/ic_refresh.png" at ui_icon_tf(19, "#ffffff")
                                                    text _("Обновить список") style "twilight_button_text" size 19
                                else:
                                    text __("Обнаруженные устройства ({})").format(len(joysticks)) style "twilight_section_title"

                                    for idx, jname in joysticks:
                                        $ _guid = sys_gp_get_guid(idx)
                                        $ _is_ctrl = sys_gp_is_controller(idx)
                                        $ _has_custom = sys_gp_has_custom_mapping(_guid)

                                        frame:
                                            style "twilight_card"
                                            padding (22, 16)
                                            hbox:
                                                xfill True
                                                yalign 0.5
                                                spacing 16

                                                frame:
                                                    xsize 54
                                                    ysize 54
                                                    padding (0, 0)
                                                    yalign 0.5
                                                    background Solid(UI_STATUS_OK_BG if _is_ctrl else UI_STATUS_WARN_BG)
                                                    add "gui/icons/ic_gamepad.png" at ui_icon_tf(28, UI_STATUS_OK if _is_ctrl else UI_STATUS_WARN)

                                                vbox:
                                                    spacing 4
                                                    yalign 0.5
                                                    xfill True

                                                    hbox:
                                                        spacing 10
                                                        yalign 0.5
                                                        text "#[idx]: [jname!q]":
                                                            font UI_FONT_BOLD
                                                            size 21
                                                            color UI_TEXT_PRIMARY
                                                        if _is_ctrl:
                                                            use sys_status_pill(_("Распознан"), tone="ok", text_size=13)
                                                        else:
                                                            use sys_status_pill(_("Нужна калибровка"), tone="warn", text_size=13)
                                                        if _has_custom:
                                                            use sys_status_pill(_("Свой профиль"), tone="info", text_size=13)

                                                    if _guid:
                                                        text _("GUID: [_guid!q]") font UI_FONT_BODY size 15 color UI_TEXT_MUTED

                                                hbox:
                                                    xalign 1.0
                                                    yalign 0.5
                                                    spacing 10

                                                    button:
                                                        style "twilight_button"
                                                        xsize 175
                                                        ysize 44
                                                        action Return(idx)
                                                        tooltip _("Запустить пошаговую калибровку 21 элемента управления")
                                                        text _("Калибровать") style "twilight_button_text" size 17

                                                    button:
                                                        style "twilight_mini_btn"
                                                        ysize 44
                                                        padding (16, 6)
                                                        action Return(("test", idx))
                                                        tooltip _("Проверить отклик кнопок, стиков, триггеров и дрифт в реальном времени")
                                                        hbox:
                                                            spacing 8
                                                            yalign 0.5
                                                            add "gui/icons/ic_eye.png" at ui_icon_interactive(17)
                                                            text _("Тестер") style "twilight_mini_btn_text" size 17

                                                    if _has_custom and _guid:
                                                        button:
                                                            style "twilight_button_danger"
                                                            xsize 46
                                                            ysize 44
                                                            padding (0, 0)
                                                            action SetScreenVariable("_confirm_reset", (_guid, jname))
                                                            tooltip _("Удалить пользовательский профиль калибровки для этого геймпада")
                                                            add "gui/icons/ic_trash.png" at ui_icon_tf(18, "#fff1f2")

            use ui_panel_hydrangeas(tl_size=130, br_size=102)

        # Внешний футер
        hbox:
            xpos 0
            ypos 832
            xsize 1360
            ysize 48

            text _("ESC — Закрыть  •  Калибровка сохраняется в gamecontrollerdb.txt"):
                style "twilight_footer_hint_text"
                yalign 0.5

            textbutton _("Закрыть"):
                style "twilight_button_secondary"
                xsize 180
                ysize 44
                xalign 1.0
                yalign 0.5
                action [Function(sys_play_sfx, "panel_close"), Return("cancel")]

    # Pop-up подтверждения сброса профиля
    if _confirm_reset is not None:
        $ _rst_guid, _rst_name = _confirm_reset
        use sys_modal_popup(
            _("Сбросить калибровку геймпада?"),
            icon="gui/icons/ic_trash.png",
            tone="danger",
            width=720,
            close_action=SetScreenVariable("_confirm_reset", None)
        ):
            text _("Удалить сохранённый пользовательский профиль для «[_rst_name!q]» из gamecontrollerdb.txt и вернуть стандартную раскладку?"):
                font UI_FONT_BODY
                size 19
                color UI_TEXT_SECONDARY
                text_align 0.5
                xalign 0.5

            null height 6

            hbox:
                xalign 0.5
                spacing 18
                textbutton _("Удалить профиль"):
                    style "twilight_button_danger"
                    xsize 220
                    ysize 48
                    action [SetScreenVariable("_confirm_reset", None), Return(("reset_guid", _rst_guid))]
                textbutton _("Отмена"):
                    style "twilight_button_secondary"
                    xsize 170
                    ysize 48
                    action SetScreenVariable("_confirm_reset", None)

    if _confirm_reset is None:
        key "game_menu" action [Function(sys_play_sfx, "panel_close"), Return("cancel")]

    use sys_tooltip_overlay
    use sys_inline_toast


# ==============================================================================
# ЭКРАН 2: ПОШАГОВАЯ КАЛИБРОВКА ГЕЙМПАДА (_gamepad_control)
# ==============================================================================

screen _gamepad_control(name, control, kind, mappings, back, i, total):
    layer config.interface_layer
    zorder 1515
    modal True

    default _confirm_cancel = False

    $ _meta = SYS_GP_STEPS.get(control, {})
    $ _glyph = sys_gp_glyph(control)
    $ _step_title = _meta.get("title", str(control))
    $ _step_desc = _meta.get("desc", _("Нажмите или отклоните указанный элемент."))
    $ _glow_img = _meta.get("glow", None)
    $ _dir_hint = _meta.get("dir", None)
    $ _conflict = _sys_gp_rt.get("conflict", None)
    $ _pct = int(round((float(i - 1) / float(max(1, total))) * 100.0))

    use sys_backdrop(dim_alpha=0.76)

    fixed:
        align (0.5, 0.5)
        xsize 1440
        ysize 900

        fixed:
            xpos 0
            ypos 0
            xsize 1440
            ysize 834

            frame:
                background sys_safe_panel_bg()
                xfill True
                yfill True
                padding (38, 24)

                fixed:
                    xfill True
                    yfill True

                    # Шапка с прогресс-баром
                    vbox:
                        xpos 0
                        ypos 0
                        xfill True
                        spacing 10

                        hbox:
                            xfill True
                            yalign 0.5

                            frame:
                                background None
                                padding (UI_HEADER_FLOWER_PAD, 0, 0, 0)
                                yalign 0.5
                                vbox:
                                    spacing 2
                                    text _("Калибровка геймпада"):
                                        style "twilight_title_text"
                                        size 32
                                        text_align 0.0
                                    text "[name!q]":
                                        font UI_FONT_BODY
                                        size 16
                                        color UI_TEXT_MUTED

                            hbox:
                                xalign 1.0
                                yalign 0.5
                                spacing 12
                                use sys_status_pill(__("Шаг {} из {}").format(i, total), tone="info", text_size=16)
                                use sys_status_pill(__("Назначено: {}").format(len(mappings)), tone="ok", text_size=16)

                        bar:
                            value (i - 1)
                            range max(1, total)
                            xfill True
                            ysize 10
                            style "twilight_progress_bar"

                    # Основная 2-колоночная область
                    hbox:
                        xpos 0
                        ypos 96
                        xfill True
                        ysize 684
                        spacing 20

                        # Левая колонка: интерактивный корпус геймпада + активная инструкция
                        vbox:
                            xsize 830
                            yfill True
                            spacing 12

                            # Интерактивная карточка текущего шага
                            frame:
                                style "twilight_card"
                                padding (20, 14)
                                hbox:
                                    xfill True
                                    yalign 0.5
                                    spacing 16

                                    frame:
                                        background Solid(UI_STATUS_INFO_BG)
                                        padding (16, 10)
                                        xminimum 140
                                        text "[_glyph!q]":
                                            font UI_FONT_BOLD
                                            size 22
                                            color UI_ACCENT_ICE
                                            align (0.5, 0.5)

                                    vbox:
                                        spacing 3
                                        yalign 0.5
                                        xfill True
                                        hbox:
                                            spacing 10
                                            yalign 0.5
                                            text _step_title font UI_FONT_BOLD size 21 color UI_TEXT_PRIMARY
                                            if kind == "axis":
                                                use sys_status_pill(_("Ось"), tone="warn", text_size=13)
                                            else:
                                                use sys_status_pill(_("Кнопка"), tone="info", text_size=13)
                                        text _step_desc font UI_FONT_BODY size 17 color UI_TEXT_SECONDARY

                            # Корпус геймпада с пульсирующей подсветкой
                            frame:
                                style "twilight_card"
                                xfill True
                                ysize 462
                                padding (12, 10)

                                fixed:
                                    xfill True
                                    yfill True

                                    fixed at sys_gp_preview_scale:
                                        xsize 980
                                        ysize 476

                                        add "gui/controls/gamepad_base.png"

                                        if _glow_img and renpy.loadable(_glow_img):
                                            add _glow_img at (sys_glow_pulse if sys_gpu_anim_enabled() else None)

                                    if _dir_hint:
                                        frame:
                                            align (0.5, 0.06)
                                            background Solid(UI_STATUS_INFO_BG)
                                            padding (16, 6)
                                            text "[_dir_hint!q]":
                                                font UI_FONT_BOLD
                                                size 20
                                                color UI_ACCENT_ICE

                                    frame:
                                        align (0.5, 0.96)
                                        background Solid("#071022dd")
                                        padding (18, 7)
                                        if kind == "axis":
                                            text _("Отклоните элемент «[_glyph!q]» до упора"):
                                                font UI_FONT_SEMIBOLD
                                                size 17
                                                color UI_ACCENT_ICE
                                        else:
                                            text _("Нажмите кнопку «[_glyph!q]» на геймпаде"):
                                                font UI_FONT_SEMIBOLD
                                                size 17
                                                color UI_ACCENT_ICE

                            # Плашка конфликта / подсказки
                            if _conflict:
                                frame:
                                    style "twilight_card_danger"
                                    padding (16, 10)
                                    hbox:
                                        spacing 10
                                        yalign 0.5
                                        add "gui/icons/ic_warning.png" at ui_icon_tf(20, UI_STATUS_DANGER)
                                        text "[_conflict!q]" font UI_FONT_MEDIUM size 16 color "#ffe4e6" yalign 0.5
                            else:
                                frame:
                                    style "twilight_inset_frame"
                                    padding (16, 10)
                                    text _("Совет: если на вашем контроллере нет этой кнопки, нажмите «Пропустить» — калибровка перейдёт дальше."):
                                        font UI_FONT_BODY
                                        size 16
                                        color UI_TEXT_MUTED

                        # Правая колонка: живой чек-лист всех 21 контролов
                        frame:
                            style "twilight_card"
                            xsize 514
                            yfill True
                            padding (18, 14)

                            vbox:
                                spacing 10
                                xfill True
                                yfill True

                                hbox:
                                    xfill True
                                    yalign 0.5
                                    text _("Карта назначений") style "twilight_section_title" size 19
                                    text "[_pct]%" font UI_FONT_BOLD size 17 color UI_ACCENT_ICE xalign 1.0 yalign 0.5

                                use ui_section_divider()

                                viewport:
                                    xfill True
                                    yfill True
                                    scrollbars "vertical"
                                    mousewheel True
                                    draggable True
                                    side_spacing 8

                                    vbox:
                                        spacing 5
                                        xfill True

                                        for _s_idx, _ctrl_key in enumerate(SYS_GP_ORDERED_CONTROLS):
                                            $ _is_cur = (_ctrl_key == control)
                                            $ _bound_val = mappings.get(_ctrl_key, None)
                                            $ _is_past = (_s_idx < (i - 1))
                                            frame:
                                                xfill True
                                                padding (12, 7)
                                                background (
                                                    Solid("#1d3b70f0") if _is_cur
                                                    else (Solid("#102c32cc") if _bound_val else Solid("#0b162ecc"))
                                                )
                                                hbox:
                                                    xfill True
                                                    yalign 0.5
                                                    spacing 10

                                                    if _is_cur:
                                                        text "◉" font "DejaVuSans.woff2" size 15 color UI_ACCENT_ICE yalign 0.5
                                                    elif _bound_val:
                                                        text "✓" font "DejaVuSans.woff2" size 15 color UI_STATUS_OK yalign 0.5
                                                    elif _is_past:
                                                        text "—" font UI_FONT_BOLD size 15 color UI_TEXT_MUTED yalign 0.5
                                                    else:
                                                        text "○" font "DejaVuSans.woff2" size 15 color UI_TEXT_DISABLED yalign 0.5

                                                    text sys_gp_glyph(_ctrl_key):
                                                        font (UI_FONT_BOLD if _is_cur else UI_FONT_MEDIUM)
                                                        size 16
                                                        color (UI_TEXT_PRIMARY if (_is_cur or _bound_val) else UI_TEXT_MUTED)
                                                        yalign 0.5

                                                    if _is_cur:
                                                        text _("Ожидание...") font UI_FONT_SEMIBOLD size 15 color UI_ACCENT_ICE xalign 1.0 yalign 0.5
                                                    elif _bound_val:
                                                        text "[_bound_val!q]" font UI_FONT_BOLD size 15 color UI_STATUS_OK xalign 1.0 yalign 0.5
                                                    elif _is_past:
                                                        text _("Пропущено") font UI_FONT_BODY size 14 color UI_TEXT_MUTED xalign 1.0 yalign 0.5
                                                    else:
                                                        text "" xalign 1.0

            use ui_panel_hydrangeas(tl_size=126, br_size=96)

        # Внешний футер
        hbox:
            xpos 0
            ypos 852
            xsize 1440
            ysize 48

            textbutton _("Отменить"):
                style "twilight_button_danger"
                xsize 175
                ysize 44
                action (SetScreenVariable("_confirm_cancel", True) if len(mappings) > 0 else Return("cancel"))

            hbox:
                xalign 1.0
                yalign 0.5
                spacing 12

                if back:
                    textbutton (_("Назад (B)") if len(mappings) >= 3 else _("Назад")):
                        style "twilight_button_secondary"
                        xsize 175
                        ysize 44
                        action Return(back)

                textbutton (_("Пропустить (A)") if len(mappings) >= 2 else _("Пропустить")):
                    style "twilight_button"
                    xsize 220
                    ysize 44
                    action Return("skip")

    # Перехватчик сырых событий геймпада (выключен пока открыт pop-up отмены)
    if not _confirm_cancel:
        add _SysGamepadEventWatcher(mappings)
        key "game_menu" action (SetScreenVariable("_confirm_cancel", True) if len(mappings) > 0 else Return("cancel"))
    else:
        use sys_modal_popup(
            _("Прервать калибровку?"),
            icon="gui/icons/ic_warning.png",
            tone="warn",
            width=680,
            close_action=SetScreenVariable("_confirm_cancel", False)
        ):
            $ _done_cnt = len(mappings)
            text _("Уже настроено [_done_cnt] из [total] элементов. Если прервать сейчас, несохранённый прогресс калибровки будет сброшен."):
                font UI_FONT_BODY
                size 19
                color UI_TEXT_SECONDARY
                text_align 0.5
                xalign 0.5

            null height 6

            hbox:
                xalign 0.5
                spacing 18
                textbutton _("Да, прервать"):
                    style "twilight_button_danger"
                    xsize 210
                    ysize 48
                    action Return("cancel")
                textbutton _("Продолжить калибровку"):
                    style "twilight_button"
                    xsize 260
                    ysize 48
                    action SetScreenVariable("_confirm_cancel", False)

    use sys_tooltip_overlay
    use sys_inline_toast


# ==============================================================================
# ЭКРАН 3: LIVE-ТЕСТЕР ГЕЙМПАДА (_sys_gamepad_tester)
# ==============================================================================

screen _sys_gamepad_tester(session):
    layer config.interface_layer
    zorder 1515
    modal True

    timer 0.06 repeat True action Function(session.poll)

    $ _active_glows = _sys_gp_rt.get("tester_buttons", set())
    $ _axes = _sys_gp_rt.get("tester_axes", {})
    $ _raw_btns = _sys_gp_rt.get("tester_raw_buttons", [])
    $ _drift = _sys_gp_rt.get("tester_drift", False)
    $ _is_mapped = _sys_gp_rt.get("tester_is_mapped", False)
    $ _last_ev = _sys_gp_rt.get("tester_last_event", "")

    use sys_backdrop(dim_alpha=0.74)

    fixed:
        align (0.5, 0.5)
        xsize 1400
        ysize 880

        fixed:
            xpos 0
            ypos 0
            xsize 1400
            ysize 814

            frame:
                background sys_safe_panel_bg()
                xfill True
                yfill True
                padding (38, 24)

                fixed:
                    xfill True
                    yfill True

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
                                vbox:
                                    spacing 2
                                    text _("Live-тестер геймпада"):
                                        style "twilight_title_text"
                                        size 32
                                        text_align 0.0
                                    text "[session.name!q]":
                                        font UI_FONT_BODY
                                        size 16
                                        color UI_TEXT_MUTED

                            hbox:
                                xalign 1.0
                                yalign 0.5
                                spacing 10
                                if _is_mapped:
                                    use sys_status_pill(_("Режим GameController"), tone="ok", text_size=15)
                                else:
                                    use sys_status_pill(_("Сырой ввод (без профиля)"), tone="warn", text_size=15)
                                if _drift:
                                    use sys_status_pill(_("Возможный дрифт стика"), tone="warn", text_size=15)

                        use ui_section_divider()

                    hbox:
                        xpos 0
                        ypos 82
                        xfill True
                        ysize 678
                        spacing 20

                        # Схема геймпада с живой подсветкой всех нажатых элементов
                        frame:
                            style "twilight_card"
                            xsize 820
                            yfill True
                            padding (14, 14)

                            fixed:
                                xfill True
                                yfill True

                                fixed at sys_gp_tester_scale:
                                    xsize 980
                                    ysize 476

                                    add "gui/controls/gamepad_base.png"

                                    for _gk, _gpath in (
                                        ("gp_a", "gui/controls/gp_glow_a.png"),
                                        ("gp_b", "gui/controls/gp_glow_b.png"),
                                        ("gp_x", "gui/controls/gp_glow_x.png"),
                                        ("gp_y", "gui/controls/gp_glow_y.png"),
                                        ("gp_lb", "gui/controls/gp_glow_lb.png"),
                                        ("gp_rb", "gui/controls/gp_glow_rb.png"),
                                        ("gp_lt", "gui/controls/gp_glow_lt.png"),
                                        ("gp_rt", "gui/controls/gp_glow_rt.png"),
                                        ("gp_back", "gui/controls/gp_glow_back.png"),
                                        ("gp_start", "gui/controls/gp_glow_start.png"),
                                        ("gp_dpad", "gui/controls/gp_glow_dpad.png"),
                                        ("gp_lstick", "gui/controls/gp_glow_lstick.png"),
                                        ("gp_rstick", "gui/controls/gp_glow_rstick.png"),
                                    ):
                                        if _gk in _active_glows:
                                            add _gpath

                                frame:
                                    align (0.5, 0.96)
                                    background Solid("#071022e0")
                                    padding (18, 8)
                                    text "[_last_ev!tq]" font UI_FONT_MEDIUM size 17 color UI_ACCENT_ICE

                        # Правая колонка: живые оси, триггеры и кнопки
                        vbox:
                            xsize 484
                            yfill True
                            spacing 12

                            frame:
                                style "twilight_card"
                                vbox:
                                    spacing 10
                                    xfill True
                                    text _("Аналоговые стики") style "twilight_section_title" size 19
                                    use _sys_gp_axis_bar("L-Stick X", _axes.get("lx", 0.0), bipolar=True)
                                    use _sys_gp_axis_bar("L-Stick Y", _axes.get("ly", 0.0), bipolar=True)
                                    use ui_section_divider()
                                    use _sys_gp_axis_bar("R-Stick X", _axes.get("rx", 0.0), bipolar=True)
                                    use _sys_gp_axis_bar("R-Stick Y", _axes.get("ry", 0.0), bipolar=True)

                            frame:
                                style "twilight_card"
                                vbox:
                                    spacing 10
                                    xfill True
                                    text _("Аналоговые триггеры") style "twilight_section_title" size 19
                                    use _sys_gp_axis_bar(sys_gp_glyph("lefttrigger"), max(0.0, _axes.get("lt", 0.0)), bipolar=False)
                                    use _sys_gp_axis_bar(sys_gp_glyph("righttrigger"), max(0.0, _axes.get("rt", 0.0)), bipolar=False)

                            frame:
                                style "twilight_card"
                                yfill True
                                vbox:
                                    spacing 8
                                    xfill True
                                    text _("Удерживаемые кнопки") style "twilight_section_title" size 19
                                    if _raw_btns:
                                        text ", ".join(_raw_btns) substitute False font UI_FONT_BOLD size 19 color UI_STATUS_OK
                                    else:
                                        text _("Нет активных нажатий") font UI_FONT_BODY size 17 color UI_TEXT_MUTED

            use ui_panel_hydrangeas(tl_size=126, br_size=96)

        hbox:
            xpos 0
            ypos 832
            xsize 1400
            ysize 48

            text _("ESC — Вернуться к выбору контроллера") style "twilight_footer_hint_text" yalign 0.5

            hbox:
                xalign 1.0
                yalign 0.5
                spacing 12
                textbutton _("Калибровать этот геймпад"):
                    style "twilight_button"
                    xsize 280
                    ysize 44
                    action Return("calibrate")
                textbutton _("Готово"):
                    style "twilight_button_secondary"
                    xsize 160
                    ysize 44
                    action Return("done")

    key "game_menu" action Return("done")
    use sys_tooltip_overlay
    use sys_inline_toast


screen _sys_gp_axis_bar(label_txt, val, bipolar=True):
    $ _norm = ((val + 1.0) * 0.5) if bipolar else max(0.0, min(1.0, val))
    $ _val_str = ("{:+.2f}".format(val) if bipolar else "{:.0f}%".format(_norm * 100.0))
    vbox:
        spacing 4
        xfill True
        hbox:
            xfill True
            text label_txt substitute False font UI_FONT_MEDIUM size 16 color UI_TEXT_SECONDARY
            text _val_str substitute False font UI_FONT_BOLD size 16 color (UI_ACCENT_ICE if abs(val) > 0.12 else UI_TEXT_MUTED) xalign 1.0
        bar:
            value _norm
            range 1.0
            xfill True
            ysize 10
            style "twilight_progress_bar"


# ==============================================================================
# ЭКРАН 4: POP-UP РЕЗУЛЬТАТА КАЛИБРОВКИ (_sys_gamepad_result)
# ==============================================================================

screen _sys_gamepad_result(name, bound_count, total_count, mapping_str, error_msg=None):
    layer config.interface_layer
    zorder 1520
    modal True

    on "show" action Function(sys_play_sfx, "danger" if error_msg else "confirm")
    use sys_backdrop(dim_alpha=0.78)

    use sys_modal_popup(
        (_("Ошибка сохранения профиля") if error_msg else _("Калибровка завершена")),
        icon=("gui/icons/ic_warning.png" if error_msg else "gui/icons/ic_check.png"),
        tone=("danger" if error_msg else "ok"),
        width=820,
        close_action=Return("done"),
        subtitle=name
    ):
        if error_msg:
            text _("Не удалось записать профиль в gamecontrollerdb.txt (возможно, папка игры защищена от записи):"):
                font UI_FONT_BODY
                size 18
                color "#ffe4e6"
            text "[error_msg!q]" font UI_FONT_MEDIUM size 16 color UI_STATUS_DANGER
            text _("Вы можете скопировать готовую строку маппинга ниже и добавить её в gamecontrollerdb.txt вручную:"):
                font UI_FONT_BODY
                size 17
                color UI_TEXT_SECONDARY
            frame:
                style "sys_terminal_code_frame"
                ysize 110
                viewport:
                    xfill True
                    yfill True
                    scrollbars "vertical"
                    mousewheel True
                    text mapping_str substitute False safe True font UI_FONT_BODY size 15 color UI_ACCENT_ICE
            hbox:
                xalign 0.5
                spacing 16
                button:
                    style "twilight_button"
                    xsize 260
                    ysize 46
                    action Function(sys_copy_to_clipboard, mapping_str, _("Строка маппинга скопирована"))
                    hbox:
                        align (0.5, 0.5)
                        spacing 8
                        add "gui/icons/ic_copy.png" at ui_icon_tf(18, "#ffffff")
                        text _("Копировать строку") style "twilight_button_text" size 18
                textbutton _("Закрыть"):
                    style "twilight_button_secondary"
                    xsize 170
                    ysize 46
                    action Return("done")
        else:
            text _("Успешно привязано [bound_count] из [total_count] элементов управления. Профиль сохранён в gamecontrollerdb.txt и сразу активирован."):
                font UI_FONT_BODY
                size 19
                color UI_TEXT_PRIMARY
                text_align 0.5
                xalign 0.5

            null height 8

            hbox:
                xalign 0.5
                spacing 18
                button:
                    style "twilight_button_ok"
                    xsize 260
                    ysize 48
                    action Return("test")
                    hbox:
                        align (0.5, 0.5)
                        spacing 8
                        add "gui/icons/ic_eye.png" at ui_icon_tf(19, "#ecfdf5")
                        text _("Проверить в тестере") style "twilight_button_ok_text" size 18
                textbutton _("Готово"):
                    style "twilight_button_secondary"
                    xsize 180
                    ysize 48
                    action Return("done")

    use sys_tooltip_overlay
    use sys_inline_toast
