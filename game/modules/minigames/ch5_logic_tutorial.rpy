################################################################################
## Глава 5 · Планшет инженера Такахаши — Офлайн-тренажёр Модуля Логики (3 шага)
## Semitone Resonance — Органичное обучение чипам AND / OR / XOR / NOT / NAND,
## защите от КЗ и двойной фазе A/B без таймера и без штрафов.
################################################################################

default ch5_logic_tutorial_seen = False
default ch5_logic_tutorial_completed = False

init -1 python:
    import time as _lgt_time

    _ch5_logic_tutorial_engine = None

    # ==========================================================================
    # Движок 3-шагового обучающего стенда (полностью совместим с PCB-рендерером)
    # ==========================================================================
    class NexusLogicTutorialEngine(renpy.store.object):

        def __init__(self):
            self.reset()

        def reset(self):
            self.step = 1
            self.phase = "A"
            self.selected_chip = None
            self.hover_chip = None
            self.hover_target = None

            self.shake_nonce = 0
            self.flash_mode = 0.0   # 1=OK, 2=ERR
            self.flash_alpha = 0.0
            self.lock_anim_timer = 0.0
            self.pending_next_step = False
            self.completed = False
            self.complete_delay = 0.0
            self.alarm_banner_timer = 0.0

            self.banner_title = ""
            self.banner_sub = ""
            self.banner_tone = "info"

            self._last_perf_t = _lgt_time.perf_counter()
            self._load_step(1)

        def _load_step(self, idx):
            self.step = max(1, min(3, int(idx)))
            self.phase = "A"
            self.selected_chip = None
            self.hover_chip = None
            self.hover_target = None
            self.pending_next_step = False
            self.completed = False
            self.lock_anim_timer = 0.0
            self.complete_delay = 0.0

            if self.step == 1:
                # Шаг 1: База AND / OR + переключение незаблокированной шины A
                # Единственное решение: ШИНА A -> 1, S1 = AND, S2 = OR
                self.buses = [0, 1, 0]
                self.locked_buses = {1: 1, 2: 0}
                self.tray = ["AND", "OR"]
                self.slots = {"S1": None, "S2": None}
                self.invs = {}
                self.banner_title = __("ШАГ 1/3 · БАЗОВЫЕ ВЕНТИЛИ AND / OR И ПЕРЕКЛЮЧЕНИЕ ШИН")
                self.banner_sub = __("AND даёт 1, когда ОБА входа = 1; OR — когда ХОТЯ БЫ ОДИН = 1. Вставьте чипы и откройте оба затвора.")
                self.banner_tone = "info"
            elif self.step == 2:
                # Шаг 2: XOR / NAND + фиолетовый 1-PIN инвертор NOT
                # Единственное решение: S1 = XOR, INV1 = NOT, S2 = NAND
                self.buses = [1, 1, 0, 0]
                self.locked_buses = {0: 1, 1: 1, 2: 0, 3: 0}
                self.tray = ["XOR", "NAND", "NOT"]
                self.slots = {"S1": None, "S2": None}
                self.invs = {"INV1": None}
                self.banner_title = __("ШАГ 2/3 · ЧИПЫ XOR, NAND И ИНВЕРТОР NOT (1-PIN)")
                self.banner_sub = __("NAND выдаёт 1 даже на двух нулях; XOR на одинаковых входах даёт 0 — переверните его чипом NOT в фиолетовом слоте!")
                self.banner_tone = "info"
            else:
                # Шаг 3: Защита от КЗ (AND) + Двойная фаза истинности (ФАЗА A / ФАЗА B)
                # Единственное решение: S1 = XOR, INV1 = NOT, S2 = OR
                self.phase_a = [0, 0, 1]
                self.phase_b = [1, 1, 0]
                self.buses = list(self.phase_a)
                self.locked_buses = {0: 0, 1: 0, 2: 1}
                self.tray = ["AND", "OR", "XOR", "NOT"]
                self.slots = {"S1": None, "S2": None}
                self.invs = {"INV1": None}
                self.banner_title = __("ШАГ 3/3 · ЗАЩИТА ОТ КЗ И ДВОЙНАЯ ФАЗА (A + B)")
                self.banner_sub = __("Красная линия КЗ вспыхнет, если S1 и S2 одновременно дадут 1. Проверьте обе фазы через «ФАЗА A / B» (Tab)!")
                self.banner_tone = "warn"

            self._sync_store()

        def _sync_store(self):
            ev = self.evaluate()
            store.ch5_logic_tut_step = self.step
            store.ch5_logic_tut_ready = bool(ev.get("all_ok", False))

        def _set_flash(self, mode, strength=1.0):
            no_flash = bool(getattr(persistent, "reduce_flashes", False))
            self.flash_mode = float(mode)
            self.flash_alpha = min(0.38, strength) if no_flash else float(strength)

        def get_tray_chips(self):
            return list(self.tray)

        def find_chip_location(self, chip_name):
            for k, v in self.slots.items():
                if v == chip_name:
                    return k
            for k, v in self.invs.items():
                if v == chip_name:
                    return k
            return None

        def is_bus_locked(self, idx):
            if self.step == 3:
                return True
            return idx in self.locked_buses

        def get_active_buses(self, force_phase=None):
            if self.step == 3:
                ph = self.phase if force_phase is None else force_phase
                return list(self.phase_a if ph == "A" else self.phase_b)
            return list(self.buses)

        def toggle_bus(self, idx):
            if self.completed or self.pending_next_step:
                return
            if self.is_bus_locked(idx) or idx < 0 or idx >= len(self.buses):
                return
            self.buses[idx] = 0 if self.buses[idx] else 1
            nexus_play_sfx("logic_bus_toggle", volume=0.88, channel="sound")
            self._sync_store()

        def set_phase(self, ph):
            if self.step != 3 or self.completed or self.pending_next_step:
                return
            if ph in ("A", "B") and ph != self.phase:
                self.phase = ph
                nexus_play_sfx("logic_phase_switch", volume=0.86, channel="ui_sfx")
                self._sync_store()

        def toggle_phase(self):
            if self.step == 3:
                self.set_phase("B" if self.phase == "A" else "A")

        def select_tray_chip(self, chip_name):
            if self.completed or self.pending_next_step:
                return
            if chip_name not in self.tray:
                return
            loc = self.find_chip_location(chip_name)
            if loc is not None:
                if loc in self.slots:
                    self.slots[loc] = None
                elif loc in self.invs:
                    self.invs[loc] = None
                self.selected_chip = chip_name
                nexus_play_sfx("logic_chip_eject", volume=0.82, channel="sound")
                self._sync_store()
                return

            if self.selected_chip == chip_name:
                self.selected_chip = None
            else:
                self.selected_chip = chip_name
                nexus_play_sfx("logic_phase_switch", volume=0.55, channel="ui_sfx")
            self._sync_store()

        def click_socket(self, sock_id, is_inv=False, force_eject=False):
            if self.completed or self.pending_next_step:
                return
            target_map = self.invs if is_inv else self.slots
            if sock_id not in target_map:
                return
            cur = target_map[sock_id]

            if force_eject:
                if cur is not None:
                    target_map[sock_id] = None
                    nexus_play_sfx("logic_chip_eject", volume=0.85, channel="sound")
                    self._sync_store()
                return

            req_pins = 1 if is_inv else 2
            if self.selected_chip is not None:
                sel_pins = LOGIC_GATE_META[self.selected_chip]["pins"]
                if sel_pins == req_pins:
                    old_loc = self.find_chip_location(self.selected_chip)
                    if old_loc in self.slots:
                        self.slots[old_loc] = None
                    elif old_loc in self.invs:
                        self.invs[old_loc] = None
                    target_map[sock_id] = self.selected_chip
                    self.selected_chip = None
                    nexus_play_sfx("logic_chip_snap", volume=0.92, channel="sound")
                    self._sync_store()
                    return
                else:
                    if is_inv:
                        self.banner_title = __("НЕСОВМЕСТИМЫЙ СЛОТ · ТОЛЬКО ЧИП NOT (1-PIN)")
                        self.banner_sub = __("Фиолетовый слот принимает только 1-контактный инвертор NOT.")
                    else:
                        self.banner_title = __("НЕСОВМЕСТИМЫЙ СЛОТ · НУЖЕН 2-PIN ЧИП")
                        self.banner_sub = __("В широкий сокет ставятся AND, OR, XOR или NAND.")
                    self.banner_tone = "warn"
                    nexus_play_sfx("logic_chip_eject", volume=0.65, channel="ui_sfx")
                    return

            if cur is not None:
                target_map[sock_id] = None
                nexus_play_sfx("logic_chip_eject", volume=0.85, channel="sound")
                self._sync_store()
                return

            if is_inv and "NOT" in self.tray:
                old_not = self.find_chip_location("NOT")
                if old_not in self.invs:
                    self.invs[old_not] = None
                self.invs[sock_id] = "NOT"
                nexus_play_sfx("logic_chip_snap", volume=0.92, channel="sound")
                self._sync_store()
                return

            if not is_inv:
                free_2 = [c for c in self.tray if LOGIC_GATE_META[c]["pins"] == 2 and self.find_chip_location(c) is None]
                if len(free_2) == 1:
                    self.slots[sock_id] = free_2[0]
                    nexus_play_sfx("logic_chip_snap", volume=0.92, channel="sound")
                    self._sync_store()
                    return
                self.banner_title = __("ВЫБЕРИТЕ ЧИП В ЛОТКЕ ВНИЗУ")
                self.banner_sub = __("Кликните по чипу внизу (или нажмите его клавишу), а затем по пустому сокету.")
                self.banner_tone = "info"

        def _eval_single(self, buses):
            if self.step == 1:
                s1 = _eval_gate_2pin(self.slots["S1"], buses[0], buses[1])
                s2 = _eval_gate_2pin(self.slots["S2"], buses[1], buses[2])
                ok = (s1 == 1 and s2 == 1)
                return {
                    "buses": buses,
                    "nodes": {"S1": s1, "S2": s2},
                    "gates": {"G1": s1, "G2": s2},
                    "kz": 0,
                    "ok": ok,
                }
            elif self.step == 2:
                s1 = _eval_gate_2pin(self.slots["S1"], buses[0], buses[1])
                s2 = _eval_gate_2pin(self.slots["S2"], buses[2], buses[3])
                v1 = _eval_inv_1pin(self.invs["INV1"], s1)
                ok = (v1 == 1 and s2 == 1)
                return {
                    "buses": buses,
                    "nodes": {"S1": s1, "S2": s2, "INV1": v1},
                    "gates": {"G1": v1, "G2": s2},
                    "kz": 0,
                    "ok": ok,
                }
            else:
                s1 = _eval_gate_2pin(self.slots["S1"], buses[0], buses[1])
                s2 = _eval_gate_2pin(self.slots["S2"], buses[1], buses[2])
                v1 = _eval_inv_1pin(self.invs["INV1"], s1)
                kz = 1 if (s1 == 1 and s2 == 1) else 0
                ok = (v1 == 1 and s2 == 1 and kz == 0)
                return {
                    "buses": buses,
                    "nodes": {"S1": s1, "S2": s2, "INV1": v1},
                    "gates": {"G1": v1, "G2": s2},
                    "kz": kz,
                    "ok": ok,
                }

        def evaluate(self):
            if self.step == 3:
                ev_a = self._eval_single(self.get_active_buses("A"))
                ev_b = self._eval_single(self.get_active_buses("B"))
                cur = ev_a if self.phase == "A" else ev_b
                all_ok = bool(ev_a["ok"] and ev_b["ok"])
                kz_any = bool(ev_a["kz"] or ev_b["kz"])
                return {
                    "view": cur,
                    "phase_a": ev_a,
                    "phase_b": ev_b,
                    "all_ok": all_ok,
                    "kz_active": bool(cur["kz"]),
                    "kz_any": kz_any,
                }
            cur = self._eval_single(self.get_active_buses())
            return {
                "view": cur,
                "phase_a": cur,
                "phase_b": None,
                "all_ok": bool(cur["ok"]),
                "kz_active": False,
                "kz_any": False,
            }

        def build_wires(self):
            ev = self.evaluate()
            v = ev["view"]
            buses = v["buses"]
            n = v["nodes"]
            kz = v["kz"]
            locked_st = 3.0 if (self.pending_next_step or self.completed) else None

            def _st(val, is_kz_line=False):
                if locked_st is not None:
                    return locked_st
                if is_kz_line and kz:
                    return 2.0
                return 1.0 if val == 1 else 0.0

            wires = []
            if self.step == 1:
                wires.append(_make_bevel_wire(260, 120, 490, 134, 368, _st(buses[0])))
                wires.append(_make_bevel_wire(260, 260, 490, 178, 382, _st(buses[1])))
                wires.append(_make_bevel_wire(260, 260, 490, 342, 382, _st(buses[1])))
                wires.append(_make_bevel_wire(260, 400, 490, 386, 368, _st(buses[2])))
                wires.append(_make_bevel_wire(696, 156, 1188, 156, 942, _st(n["S1"])))
                wires.append(_make_bevel_wire(696, 364, 1188, 364, 942, _st(n["S2"])))
            elif self.step == 2:
                wires.append(_make_bevel_wire(260, 119, 430, 150, 345, _st(buses[0])))
                wires.append(_make_bevel_wire(260, 225, 430, 194, 345, _st(buses[1])))
                wires.append(_make_bevel_wire(260, 331, 430, 362, 345, _st(buses[2])))
                wires.append(_make_bevel_wire(260, 437, 430, 406, 345, _st(buses[3])))
                wires.append(_make_bevel_wire(636, 172, 816, 172, 726, _st(n["S1"])))
                wires.append(_make_bevel_wire(982, 172, 1188, 172, 1085, _st(n["INV1"])))
                wires.append(_make_bevel_wire(636, 384, 1188, 384, 912, _st(n["S2"])))
            else:
                wires.append(_make_bevel_wire(260, 120, 414, 96, 328, _st(buses[0])))
                wires.append(_make_bevel_wire(260, 260, 414, 140, 340, _st(buses[1])))
                wires.append(_make_bevel_wire(260, 260, 414, 280, 340, _st(buses[1])))
                wires.append(_make_bevel_wire(260, 400, 414, 324, 328, _st(buses[2])))
                wires.append(_make_bevel_wire(620, 118, 776, 118, 698, _st(n["S1"])))
                wires.append(_make_bevel_wire(942, 118, 1188, 118, 1065, _st(n["INV1"])))
                wires.append(_make_bevel_wire(620, 302, 1188, 260, 880, _st(n["S2"])))
                # Отводы на аппаратный узел КЗ (966, 424 / 452) -> ЗАЩИТА ОТ КЗ (1188, 438)
                wires.append(_make_bevel_wire(620, 118, 966, 424, 690, _st(n["S1"], is_kz_line=(n["S1"] == 1))))
                wires.append(_make_bevel_wire(620, 302, 966, 452, 740, _st(n["S2"], is_kz_line=(n["S2"] == 1))))
                wires.append(_make_bevel_wire(1068, 438, 1188, 438, 1128, 2.0 if kz else (locked_st if locked_st is not None else 0.0)))
            return wires

        def submit_step(self):
            """Проверка текущего шага обучения — без штрафа и с подробной подсказкой Такахаши."""
            if self.completed or self.pending_next_step:
                return
            ev = self.evaluate()
            if ev["all_ok"]:
                self._set_flash(1.0, 0.95)
                nexus_play_sfx("logic_cascade_lock", volume=0.90, channel="sound")
                if self.step < 3:
                    self.pending_next_step = True
                    self.lock_anim_timer = 0.55
                    self.banner_title = __("ШАГ {}/3 ПРОЙДЕН! ЗАГРУЗКА СЛЕДУЮЩЕГО ПРИМЕРА...").format(self.step)
                    self.banner_sub = __("Схема замкнулась верно. Переходим к следующей механике платы.")
                    self.banner_tone = "ok"
                else:
                    self.completed = True
                    self.complete_delay = 0.65
                    self.banner_title = __("ОБУЧЕНИЕ ЗАВЕРШЕНО! ВСЕ МЕХАНИКИ ОСВОЕНЫ.")
                    self.banner_sub = __("В Коридоре B на реальной плате действуют те же правила, но уже со 150-секундным таймером.")
                    self.banner_tone = "ok"
                self._sync_store()
                return

            # Мягкая диагностика без штрафа
            self._set_flash(2.0, 0.65)
            nexus_play_sfx("logic_chip_eject", volume=0.75, channel="ui_sfx")
            self.banner_tone = "warn"

            if self.step == 1:
                if self.slots["S1"] is None or self.slots["S2"] is None:
                    self.banner_title = __("ПОДСКАЗКА · ЗАПОЛНИТЕ ОБА СОКЕТА")
                    self.banner_sub = __("На входах S2 (1 и 0) даст 1 только OR. Значит, AND идёт в S1!")
                elif self.slots["S1"] == "AND" and self.buses[0] == 0:
                    self.banner_title = __("ПОДСКАЗКА · ПЕРЕКЛЮЧИТЕ «ШИНА A»")
                    self.banner_sub = __("На «ШИНА A» нет замка — кликните по ней (или [1]), чтобы подать 1 на оба входа AND!")
                else:
                    self.banner_title = __("ПОДСКАЗКА · ПОМЕНЯЙТЕ ЧИПЫ МЕСТАМИ")
                    self.banner_sub = __("Для S2 с входами 1 и 0 подходит OR (достаточно одной единицы), а для S1 — AND с поднятой шиной A.")
            elif self.step == 2:
                if self.slots["S2"] != "NAND":
                    self.banner_title = __("ПОДСКАЗКА · ПОСМОТРИТЕ НА СОКЕТ S2 (0 И 0)")
                    self.banner_sub = __("Только NAND выдаёт 1, когда оба входа равны 0 («всё, кроме 1 и 1»). Поставьте NAND в S2!")
                elif self.invs["INV1"] != "NOT":
                    self.banner_title = __("ПОДСКАЗКА · ИСПОЛЬЗУЙТЕ ИНВЕРТОР NOT")
                    self.banner_sub = __("XOR на двух единицах (1 и 1) даёт 0. Кликните по фиолетовому слоту «МОСТ (1-PIN)», чтобы вставить NOT!")
                else:
                    self.banner_title = __("ПОДСКАЗКА · ПРОВЕРЬТЕ СОКЕТ S1")
                    self.banner_sub = __("Вставьте XOR в S1 (1+1→0), затем инвертор NOT превратит этот 0 в 1 для Затвора I.")
            else:
                if ev["kz_any"]:
                    self.banner_title = __("СРАБОТАЛА ЗАЩИТА ОТ КЗ (БЕЗ ШТРАФА В ТРЕНАЖЁРЕ)")
                    self.banner_sub = __("Чтобы КЗ остался 0, выход S1 должен быть 0 в обеих фазах (XOR), а NOT перевернёт его для Затвора I!")
                elif ev["phase_a"]["ok"] and not ev["phase_b"]["ok"]:
                    self.banner_title = __("ПОДСКАЗКА · ПРОВЕРЬТЕ «ФАЗА B» (TAB)")
                    self.banner_sub = __("В Фазе A всё горит, но в Фазе B шины другие — переключитесь на ФАЗА B и подберите чип, работающий для обеих!")
                elif ev["phase_b"]["ok"] and not ev["phase_a"]["ok"]:
                    self.banner_title = __("ПОДСКАЗКА · ПРОВЕРЬТЕ «ФАЗА A» (TAB)")
                    self.banner_sub = __("Фаза B сходится, но в Фазе A затворы не открылись — переключитесь на ФАЗА A (Tab).")
                else:
                    self.banner_title = __("ПОДСКАЗКА · СОБЕРИТЕ СХЕМУ ДЛЯ ОБЕИХ ФАЗ")
                    self.banner_sub = __("Поставьте OR в S2 (даст 1 в обеих фазах), XOR в S1 (даст 0 в обеих фазах — КЗ не сработает!) и NOT в слот 1-PIN.")

            self._sync_store()

        def is_ready_to_finish(self):
            return self.completed and (self.complete_delay <= 0.0)

        def tick(self):
            now = _lgt_time.perf_counter()
            if (
                renpy.get_screen("dev_minigame_launcher")
                or renpy.get_screen("nexus_logic_guide_modal")
                or renpy.get_screen("confirm")
                or renpy.get_screen("_preferences")
                or renpy.get_screen("_accessibility")
            ):
                self._last_perf_t = now
                return

            dt = min(0.05, max(0.0, now - self._last_perf_t))
            self._last_perf_t = now

            if self.flash_alpha > 0.0:
                self.flash_alpha = max(0.0, self.flash_alpha - dt * 2.4)

            if self.pending_next_step:
                self.lock_anim_timer -= dt
                if self.lock_anim_timer <= 0.0:
                    self.pending_next_step = False
                    self._load_step(self.step + 1)
                    renpy.restart_interaction()
            elif self.completed:
                self.complete_delay = max(0.0, self.complete_delay - dt)

        def set_hover(self, chip_name, target=None):
            self.hover_chip = chip_name
            self.hover_target = target

        def clear_hover(self, chip_name, target=None):
            if target is not None:
                if self.hover_target == target:
                    self.hover_chip = None
                    self.hover_target = None
            elif self.hover_chip == chip_name:
                self.hover_chip = None
                self.hover_target = None

        def get_hover_inputs(self):
            if self.hover_target is None:
                return None
            kind, tid = self.hover_target
            ev = self.evaluate()
            v = ev["view"]
            buses = v["buses"]
            n = v["nodes"]

            if kind == "slot":
                if self.step == 1 or self.step == 3:
                    if tid == "S1":
                        return (buses[0], buses[1])
                    if tid == "S2":
                        return (buses[1], buses[2])
                elif self.step == 2:
                    if tid == "S1":
                        return (buses[0], buses[1])
                    if tid == "S2":
                        return (buses[2], buses[3])
            elif kind == "inv":
                if tid == "INV1":
                    val = n.get("S1")
                    return (val,) if val is not None else None
            return None

        def get_reference_card_state(self):
            if self.hover_target is not None:
                kind, tid = self.hover_target
                if kind == "slot":
                    c = self.slots.get(tid)
                    if c in LOGIC_GATE_META:
                        return c, self.get_hover_inputs()
                elif kind == "inv":
                    c = self.invs.get(tid)
                    if c in LOGIC_GATE_META:
                        return c, self.get_hover_inputs()
                elif kind == "tray":
                    if tid in LOGIC_GATE_META:
                        return tid, None
            if self.hover_chip in LOGIC_GATE_META:
                return self.hover_chip, None
            if self.selected_chip in LOGIC_GATE_META:
                return self.selected_chip, None
            return None, None

        def dev_jump_step(self, idx):
            self._load_step(idx)
            renpy.restart_interaction()

        def dev_autosolve(self):
            if self.step == 1:
                self.buses = [1, 1, 0]
                self.slots["S1"] = "AND"
                self.slots["S2"] = "OR"
            elif self.step == 2:
                self.slots["S1"] = "XOR"
                self.slots["S2"] = "NAND"
                self.invs["INV1"] = "NOT"
            else:
                self.slots["S1"] = "XOR"
                self.slots["S2"] = "OR"
                self.invs["INV1"] = "NOT"
            self.selected_chip = None
            self._sync_store()
            renpy.restart_interaction()


    def ch5_logic_tutorial_init():
        global _ch5_logic_tutorial_engine
        _ch5_logic_tutorial_engine = NexusLogicTutorialEngine()
        return _ch5_logic_tutorial_engine

    def ch5_logic_tutorial_get_engine():
        global _ch5_logic_tutorial_engine
        if _ch5_logic_tutorial_engine is None:
            _ch5_logic_tutorial_engine = NexusLogicTutorialEngine()
        return _ch5_logic_tutorial_engine

    def ch5_logic_tutorial_dev_jump(step_idx):
        ch5_logic_tutorial_get_engine().dev_jump_step(step_idx)

    def ch5_logic_tutorial_dev_autosolve():
        ch5_logic_tutorial_get_engine().dev_autosolve()


# ==============================================================================
# Экран 3-шагового офлайн-тренажёра (планшет инженера Такахаши)
# ==============================================================================

screen ch5_logic_tutorial_screen():
    modal True
    zorder 125

    $ _eng = ch5_logic_tutorial_get_engine()
    default _tut_pcb_disp = None
    if _tut_pcb_disp is None or _tut_pcb_disp.engine is not _eng:
        $ _tut_pcb_disp = NexusPCBTracesDisplayable(_eng, width=PCB_W, height=PCB_H)

    timer 0.08 repeat True action [
        If(
            renpy.get_screen("nexus_logic_guide_modal"),
            NullAction(),
            If(_eng.is_ready_to_finish(), Return("completed"), Function(renpy.restart_interaction)),
        ),
    ]

    key "K_ESCAPE" action Return("skipped")
    key "game_menu" action Return("skipped")
    key "K_h" action Show("nexus_logic_guide_modal", eng=_eng)
    key "K_F1" action Show("nexus_logic_guide_modal", eng=_eng)
    key "K_SPACE" action Function(_eng.submit_step)
    key "K_RETURN" action Function(_eng.submit_step)
    key "K_KP_ENTER" action Function(_eng.submit_step)
    key "K_TAB" action Function(_eng.toggle_phase)
    key "K_1" action Function(_eng.toggle_bus, 0)
    key "K_2" action Function(_eng.toggle_bus, 1)
    key "K_3" action Function(_eng.toggle_bus, 2)
    key "K_4" action Function(_eng.toggle_bus, 3)
    key "K_q" action Function(_eng.select_tray_chip, "AND")
    key "K_w" action Function(_eng.select_tray_chip, "OR")
    key "K_e" action Function(_eng.select_tray_chip, "XOR")
    key "K_r" action Function(_eng.select_tray_chip, "NOT")
    key "K_t" action Function(_eng.select_tray_chip, "NAND")

    $ _ev = _eng.evaluate()
    $ _view = _ev["view"]

    use nexus_terminal_backdrop(alert_level=0.0)

    fixed:
        align (0.5, 0.52)
        xysize (1540, 864)

        frame:
            background Solid("#7ad4ffbb")
            padding (2, 2)
            xfill True
            yfill True

            frame:
                background Solid(NEXUS_PANEL_BG)
                padding (28, 18)
                xfill True
                yfill True

                vbox:
                    spacing 10
                    xysize (1480, 824)

                    # --- 1. Шапка планшета Такахаши ---
                    hbox:
                        xysize (1480, 54)
                        yalign 0.5

                        vbox:
                            spacing 2
                            text _("ПЛАНШЕТ ТАКАХАШИ · ТРЕНАЖЁР СТОЙКИ B  //  ОФЛАЙН-РЕЖИМ"):
                                font UI_FONT_DISPLAY_BOLD
                                size 25
                                color NEXUS_TEXT_PRIMARY
                            text _("УЧЕБНЫЙ СТЕНД БЕЗ ТАЙМЕРА И ШТРАФОВ — ПОПРОБУЙТЕ ВЕНТИЛИ ПЕРЕД БОЕВОЙ ПЛАТОЙ"):
                                font UI_FONT_MEDIUM
                                size 13
                                color NEXUS_ACCENT_OK

                        hbox:
                            xalign 1.0
                            yalign 0.5
                            spacing 10

                            for _si, _sname in ((1, __("ШАГ 1/3")), (2, __("ШАГ 2/3")), (3, __("ШАГ 3/3"))):
                                $ _sdone = (_eng.step > _si) or _eng.completed
                                $ _sact = (_eng.step == _si and not _eng.completed)
                                $ _sbord = "#7ce8a8cc" if _sdone else (NEXUS_ACCENT_CYAN if _sact else NEXUS_BORDER_DIM)
                                $ _sbg = "#112b22ee" if _sdone else ("#132a48ee" if _sact else "#0d162aee")
                                $ _stxt = (_sname + " · OK") if _sdone else _sname
                                frame:
                                    background Solid(_sbord)
                                    padding (1, 1)
                                    frame:
                                        background Solid(_sbg)
                                        padding (14, 7)
                                        text _stxt font UI_FONT_BOLD size 14 color _sbord substitute False

                            button:
                                style "nexus_exit_btn"
                                action Return("skipped")
                                text __("ПРОПУСТИТЬ [ESC]") style "nexus_exit_btn_text" substitute False

                    # --- 2. Строка-подсказка Такахаши (фиксированная высота — без прыжков платы) ---
                    $ _b_col = NEXUS_ACCENT_OK if _eng.banner_tone == "ok" else (NEXUS_ACCENT_WARN if _eng.banner_tone == "warn" else NEXUS_ACCENT_CYAN)
                    $ _b_bg = "#102a20ee" if _eng.banner_tone == "ok" else ("#281e10ee" if _eng.banner_tone == "warn" else "#0f1c34ee")

                    frame:
                        background Solid(_b_col)
                        padding (1, 1)
                        xysize (1480, 58)
                        frame:
                            background Solid(_b_bg)
                            padding (16, 6)
                            xysize (1478, 56)
                            vbox:
                                xsize 1446
                                yalign 0.5
                                spacing 2
                                text _eng.banner_title font UI_FONT_BOLD size 14 color _b_col xsize 1446 substitute False
                                text _eng.banner_sub font UI_FONT_BODY size 13 color NEXUS_TEXT_PRIMARY xsize 1446 substitute False

                    # --- 3. Учебная печатная плата (1480 × 520) ---
                    frame:
                        background Solid("#4a74a888")
                        padding (1, 1)
                        xysize (PCB_W + 2, PCB_H + 2)
                        xalign 0.5

                        fixed:
                            xysize (PCB_W, PCB_H)

                            add _tut_pcb_disp

                            if _eng.step == 3:
                                frame:
                                    xpos 34
                                    ypos 16
                                    xysize (BUS_W, 44)
                                    background Solid("#6aaee8cc")
                                    padding (2, 2)
                                    hbox:
                                        xfill True
                                        yfill True
                                        button:
                                            xsize 111
                                            yfill True
                                            background Solid("#1d4578ff" if _eng.phase == "A" else "#0b1426ee")
                                            hover_background Solid("#265896ff")
                                            action Function(_eng.set_phase, "A")
                                            text __("ФАЗА A") font UI_FONT_BOLD size 15 color ("#ffffff" if _eng.phase == "A" else NEXUS_TEXT_MUTED) align (0.5, 0.5) substitute False
                                        button:
                                            xsize 111
                                            yfill True
                                            background Solid("#1d4578ff" if _eng.phase == "B" else "#0b1426ee")
                                            hover_background Solid("#265896ff")
                                            action Function(_eng.set_phase, "B")
                                            text __("ФАЗА B") font UI_FONT_BOLD size 15 color ("#ffffff" if _eng.phase == "B" else NEXUS_TEXT_MUTED) align (0.5, 0.5) substitute False
                            else:
                                frame:
                                    xpos 34
                                    ypos 18
                                    xysize (BUS_W, 38)
                                    background Solid("#111e38dd")
                                    padding (10, 6)
                                    text __("ВХОДНЫЕ ШИНЫ (1–4)") font UI_FONT_BOLD size 13 color NEXUS_ACCENT_CYAN align (0.5, 0.5) substitute False

                            if _eng.step == 1:
                                $ _b1 = _view["buses"]
                                $ _n1 = _view["nodes"]
                                $ _g1 = _view["gates"]
                                use _nexus_logic_bus(_eng, 0, __("ШИНА A"), 34, 89, _b1[0], _eng.is_bus_locked(0))
                                use _nexus_logic_bus(_eng, 1, __("ШИНА B"), 34, 229, _b1[1], _eng.is_bus_locked(1))
                                use _nexus_logic_bus(_eng, 2, __("ШИНА C"), 34, 369, _b1[2], _eng.is_bus_locked(2))

                                use _nexus_logic_socket_2pin(_eng, "S1", 490, 102, _eng.slots["S1"], _n1["S1"])
                                use _nexus_logic_socket_2pin(_eng, "S2", 490, 310, _eng.slots["S2"], _n1["S2"])

                                use _nexus_logic_output_gate(__("ЗАТВОР I"), 1188, 110, _g1["G1"])
                                use _nexus_logic_output_gate(__("ЗАТВОР II"), 1188, 318, _g1["G2"])

                            elif _eng.step == 2:
                                $ _b2 = _view["buses"]
                                $ _n2 = _view["nodes"]
                                $ _g2 = _view["gates"]
                                use _nexus_logic_bus(_eng, 0, __("ШИНА A"), 34, 88, _b2[0], True)
                                use _nexus_logic_bus(_eng, 1, __("ШИНА B"), 34, 194, _b2[1], True)
                                use _nexus_logic_bus(_eng, 2, __("ШИНА C"), 34, 300, _b2[2], True)
                                use _nexus_logic_bus(_eng, 3, __("ШИНА D"), 34, 406, _b2[3], True)

                                use _nexus_logic_socket_2pin(_eng, "S1", 430, 118, _eng.slots["S1"], _n2["S1"])
                                use _nexus_logic_socket_2pin(_eng, "S2", 430, 330, _eng.slots["S2"], _n2["S2"])
                                use _nexus_logic_inv_bay(_eng, "INV1", 816, 133, _eng.invs["INV1"], _n2["INV1"])

                                use _nexus_logic_output_gate(__("ЗАТВОР I"), 1188, 126, _g2["G1"])
                                use _nexus_logic_output_gate(__("ЗАТВОР II"), 1188, 338, _g2["G2"])

                            else:
                                $ _b3 = _view["buses"]
                                $ _n3 = _view["nodes"]
                                $ _pa = _ev["phase_a"]
                                $ _pb = _ev["phase_b"]
                                use _nexus_logic_bus(_eng, 0, __("ШИНА A"), 34, 89, _b3[0], True)
                                use _nexus_logic_bus(_eng, 1, __("ШИНА B"), 34, 229, _b3[1], True)
                                use _nexus_logic_bus(_eng, 2, __("ШИНА C"), 34, 369, _b3[2], True)

                                use _nexus_logic_socket_2pin(_eng, "S1", 414, 64, _eng.slots["S1"], _n3["S1"])
                                use _nexus_logic_socket_2pin(_eng, "S2", 414, 248, _eng.slots["S2"], _n3["S2"])
                                use _nexus_logic_inv_bay(_eng, "INV1", 776, 79, _eng.invs["INV1"], _n3["INV1"])

                                use _nexus_logic_kz_node(966, 406, _view["kz"])
                                use _nexus_logic_output_gate(__("ЗАТВОР I"), 1188, 72, _view["gates"]["G1"], True, _pa["gates"]["G1"], _pb["gates"]["G1"])
                                use _nexus_logic_output_gate(__("ЗАТВОР II"), 1188, 214, _view["gates"]["G2"], True, _pa["gates"]["G2"], _pb["gates"]["G2"])
                                use _nexus_logic_kz_guard(1188, 394, _view["kz"], True, _pa["kz"], _pb["kz"])

                    # --- 4. Нижняя панель: Лоток чипов | Кнопка справочника | Кнопка шага ---
                    hbox:
                        xysize (1480, 144)
                        spacing 16

                        frame:
                            background Solid("#091122ee")
                            padding (12, 10)
                            xysize (858, 144)

                            hbox:
                                spacing 12
                                yalign 0.5
                                xalign 0.5

                                for _chip in _eng.get_tray_chips():
                                    $ _cm = LOGIC_GATE_META[_chip]
                                    $ _cloc = _eng.find_chip_location(_chip)
                                    $ _csel = (_eng.selected_chip == _chip)
                                    $ _cb = "#ffffff" if _csel else (_cm["color"] if _cloc is None else "#3d5170")
                                    $ _cbg = _cm["bg_sel"] if _csel else (_cm["bg"] if _cloc is None else "#0c1424aa")

                                    button:
                                        xysize (158, 118)
                                        padding (0, 0)
                                        background Solid(_cb)
                                        hover_background Solid("#ffffffdd")
                                        action Function(_eng.select_tray_chip, _chip)

                                        frame:
                                            background Solid(_cbg)
                                            margin (2, 2)
                                            padding (8, 6)
                                            xfill True
                                            yfill True

                                            vbox:
                                                xfill True
                                                yfill True
                                                spacing 2

                                                hbox:
                                                    xfill True
                                                    text _chip font UI_FONT_BOLD size 16 color (_cm["color"] if _cloc is None else "#7388a8") substitute False
                                                    text _cm["key"] font UI_FONT_BOLD size 12 color NEXUS_TEXT_MUTED xalign 1.0 yalign 0.5 substitute False

                                                add Transform(_cm["icon"], xysize=(76, 42), matrixcolor=TintMatrix(_cm["color"] if _cloc is None else "#536888")) xalign 0.5

                                                if _cloc is not None:
                                                    text (__("В {}").format(_cloc)) font UI_FONT_BOLD size 12 color NEXUS_ACCENT_CYAN xalign 0.5 substitute False
                                                else:
                                                    text _cm["formula"] font UI_FONT_SEMIBOLD size 12 color NEXUS_TEXT_SECONDARY xalign 0.5 substitute False

                        use _nexus_logic_guide_launcher(_eng, 362)

                        $ _ready = _ev["all_ok"]
                        $ _kz_warn = _ev["kz_any"]
                        $ _sub_border = "#7ce8a8ff" if _ready else ("#ff5a4eff" if _kz_warn else NEXUS_ACCENT_CYAN)
                        $ _sub_bg = "#14402ef5" if _ready else ("#3d1418f2" if _kz_warn else "#132948f0")

                        button:
                            xsize 228
                            yfill True
                            padding (0, 0)
                            background Solid(_sub_border)
                            hover_background Solid("#ffffff")
                            action Function(_eng.submit_step)

                            frame:
                                background Solid(_sub_bg)
                                margin (2, 2)
                                padding (12, 10)
                                xfill True
                                yfill True

                                vbox:
                                    align (0.5, 0.5)
                                    spacing 6
                                    $ _btn_top = __("ЗАВЕРШИТЬ\nОБУЧЕНИЕ") if _eng.step == 3 else __("ПРОВЕРИТЬ\nИ ДАЛЕЕ")
                                    text _btn_top font UI_FONT_BOLD size 19 color ("#d8ffea" if _ready else ("#ffb2aa" if _kz_warn else "#d8f0ff")) xalign 0.5 text_align 0.5 substitute False
                                    text (__("ГОТОВО [SPACE]") if _ready else (__("КЗ! ПРОВЕРЬТЕ") if _kz_warn else __("ПОДСКАЗКА [SPACE]"))) font UI_FONT_BOLD size 12 color _sub_border xalign 0.5 substitute False


# ==============================================================================
# Сценарная обёртка запуска 3-шагового тренажёра из Приёмного отсека / Коридора B
# ==============================================================================

label ch5_run_logic_tutorial:
    $ ch5_logic_tutorial_seen = True
    $ ch5_logic_tutorial_init()
    call screen ch5_logic_tutorial_screen
    $ _tut_res = _return

    if _tut_res == "completed":
        if not ch5_logic_tutorial_completed:
            $ ch5_logic_tutorial_completed = True
            neon "{=thoughts}Принцип понятен: как работают чипы, инвертор и защита от КЗ. Теперь можно браться за боевую стойку.{/thoughts}"
    return
