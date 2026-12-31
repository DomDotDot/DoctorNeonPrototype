################################################################################
## Универсальная физическая 3×4 кодовая панель с 3D-кейкапами и ЖК/OLED-экраном
## Semitone Resonance — Два физических скина (`industrial`, `orbital`),
## «детективная» потёртость часто используемых клавиш (1/9/8/4 в Главе 3),
## аутентичные DTMF-тональности и пристыкованный журнал «Быки и Коровы».
##
## Публичные точки входа:
##   call show_keypad_lock(
##       target_code="1984",
##       skin="industrial",
##       worn_digits="1984",
##       title=_("ХИМЛАБОРАТОРИЯ · ЗАМОК"),
##       subtitle=_("ТРЕБУЕТСЯ 4-ЗНАЧНЫЙ КОД ДОСТУПА"),
##   ) from _call_show_keypad_...
##   # Возвращает: "unlocked" | "abort"
##
##   call show_keypad_bulls_cows(
##       secret_pin=store.ch5_hop_pin,
##   ) from _call_show_keypad_...
##   # Возвращает: "unlocked" | "abort" | "skipped"
################################################################################

default _keypad_engine = None

init -5 python:
    import time as _kp_time

    # Несохраняемый кэш размытого кадра текущей сцены (очищается при закрытии панели)
    _kp_cached_backdrop = None
    _kp_snap_seq = 0

    # ==========================================================================
    # GLSL 300 Шейдер встроенного ЖК / OLED-экрана (строго premultiplied alpha)
    # ==========================================================================
    renpy.register_shader("custom.keypad_lcd",
        glsl=300,
        variables="""
            uniform vec2 u_size;
            uniform float u_time;
            uniform float u_skin;
            uniform float u_state;
            uniform float u_no_flash;
            in vec2 a_tex_coord;
            out vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_300="""
            vec2 uv = v_tex_coord;
            vec2 d = (uv - vec2(0.5, 0.5)) * 2.0;
            float rad = sqrt(dot(d, d) + 0.0001);

            // Глубокая тень утопленного бортика стекла (сверху и слева чуть гуще)
            float edge_l = smoothstep(0.0, 0.09, uv.x);
            float edge_r = smoothstep(0.0, 0.07, 1.0 - uv.x);
            float edge_t = smoothstep(0.0, 0.16, uv.y);
            float edge_b = smoothstep(0.0, 0.10, 1.0 - uv.y);
            float recess = edge_l * edge_r * edge_t * edge_b;

            float pulse = (u_no_flash > 0.5) ? 0.65 : (0.55 + 0.45 * sin(u_time * 9.5));
            float breathe = (u_no_flash > 0.5) ? 0.5 : (0.5 + 0.5 * sin(u_time * 2.1));

            // Тонкий диагональный блик защитного стекла
            float sheen = smoothstep(0.58, 0.10, abs((uv.x * 0.65 + uv.y) - 0.58)) * 0.085;

            vec3 col;
            if (u_skin < 0.5) {
                // Заводской ретро-ЖК экран (оливково-янтарная подсветка + микросетка)
                vec3 c_mid  = vec3(0.37, 0.44, 0.25);
                vec3 c_edge = vec3(0.22, 0.27, 0.16);
                if (u_state > 0.5 && u_state < 1.5) {
                    // GRANT: яркая изумрудно-салатовая подсветка
                    c_mid  = vec3(0.34, 0.58, 0.32);
                    c_edge = vec3(0.18, 0.35, 0.18);
                } else if (u_state >= 1.5) {
                    // DENY / WARN: тревожный красно-янтарный отблеск
                    c_mid  = mix(vec3(0.46, 0.24, 0.16), vec3(0.62, 0.22, 0.16), pulse);
                    c_edge = vec3(0.26, 0.11, 0.09);
                }
                col = mix(c_edge, c_mid, clamp(1.0 - rad * 0.52, 0.0, 1.0));

                // Микропиксельная ЖК-фактура
                vec2 px = uv * u_size;
                float grid_x = 0.96 + 0.04 * sin(px.x * 1.5708);
                float grid_y = 0.96 + 0.04 * sin(px.y * 1.5708);
                col *= grid_x * grid_y;
                col *= mix(0.54, 1.0, recess);
                col += vec3(0.18, 0.22, 0.14) * sheen;
            } else {
                // Орбитальный сумеречно-циановый OLED экран
                vec3 c_mid  = vec3(0.052, 0.148, 0.232);
                vec3 c_edge = vec3(0.022, 0.064, 0.118);
                if (u_state > 0.5 && u_state < 1.5) {
                    // GRANT: чистый изумрудно-циановый импульс
                    c_mid  = vec3(0.062, 0.248, 0.198);
                    c_edge = vec3(0.024, 0.108, 0.088);
                } else if (u_state >= 1.5) {
                    // DENY / WARN: алая вспышка тревоги
                    c_mid  = mix(vec3(0.22, 0.058, 0.072), vec3(0.36, 0.072, 0.082), pulse);
                    c_edge = vec3(0.11, 0.026, 0.036);
                }
                float bloom = clamp(1.0 - rad * 0.68, 0.0, 1.0);
                col = mix(c_edge, c_mid, bloom * (0.86 + 0.14 * breathe));

                // Тонкие OLED-сканлайны
                vec2 px = uv * u_size;
                float scan = 0.955 + 0.045 * sin(px.y * 2.1);
                col *= scan;
                col *= mix(0.48, 1.0, recess);
                col += vec3(0.32, 0.58, 0.82) * sheen;

                // Тончайшая внутренняя светящаяся кромка OLED
                float rim = 1.0 - smoothstep(0.0, 2.0, min(min(px.x, u_size.x - px.x), min(px.y, u_size.y - px.y)));
                vec3 rim_c = (u_state >= 1.5) ? vec3(0.85, 0.26, 0.28) : ((u_state > 0.5) ? vec3(0.34, 0.88, 0.58) : vec3(0.32, 0.66, 0.92));
                col = mix(col, rim_c, rim * 0.34);
            }

            float alpha = 0.98;
            fragment_color = vec4(clamp(col, 0.0, 1.0) * alpha, alpha);
        """
    )

    def _keypad_capture_backdrop():
        """Захватывает текущий кадр сцены и мягко размывает его под модальной панелью."""
        global _kp_cached_backdrop, _kp_snap_seq
        try:
            raw = renpy.screenshot_to_bytes((640, 360))
            if raw and len(raw) > 256:
                _kp_snap_seq += 1
                snap_img = im.Data(raw, "_keypad_snap_{}.png".format(_kp_snap_seq))
                no_gpu = bool(getattr(persistent, "disable_gpu_animations", False))
                if no_gpu:
                    _kp_cached_backdrop = Transform(
                        snap_img,
                        xysize=(config.screen_width, config.screen_height),
                        fit="cover",
                        matrixcolor=SaturationMatrix(0.45) * BrightnessMatrix(-0.28),
                    )
                else:
                    _kp_cached_backdrop = Transform(
                        snap_img,
                        xysize=(config.screen_width, config.screen_height),
                        fit="cover",
                        blur=11.0,
                        gl_mipmap=True,
                        matrixcolor=SaturationMatrix(0.50) * BrightnessMatrix(-0.22),
                    )
                return _kp_cached_backdrop
        except Exception:
            pass
        _kp_cached_backdrop = None
        return None

    def _keypad_clear_backdrop():
        global _kp_cached_backdrop
        _kp_cached_backdrop = None

    def _keypad_get_backdrop():
        return _kp_cached_backdrop

    # ==========================================================================
    # Rollback-safe движок физической 3×4 кодовой панели
    # ==========================================================================
    class NexusKeypadEngine(renpy.store.object):

        def __init__(
            self,
            mode="lock",
            skin="orbital",
            target_code="0000",
            code_len=4,
            worn_digits="",
            title="",
            subtitle="",
        ):
            self.mode = str(mode)
            self.skin = "industrial" if skin == "industrial" else "orbital"
            self.target_code = str(target_code)
            self.code_len = max(1, int(code_len))
            self.worn_digits = str(worn_digits or "")
            self.unique_only = (self.mode == "bulls_cows")
            self.title = title or ""
            self.subtitle = subtitle or ""

            self.buffer = ""
            self.status = "idle"       # "idle" | "grant" | "deny" | "warn"
            self.status_text = ""
            self.status_until = 0.0
            self.finish_at = 0.0
            self.result = None         # None | "unlocked" | "abort" | "skipped"

            # Временные метки физического прожатия кейкапов (+4 px вниз на 0.14 с)
            self.press_timers = {}
            self.shake_nonce = 0

            # Состояние режима «Быки и Коровы»
            self.attempts = []         # [(attempt_num, guess_str, bulls, cows), ...]
            self.last_feedback = ""
            # Заметки игрока по цифрам 0..9: 0=нейтрально, 1=исключено, 2=подтверждено
            self.digit_marks = {str(d): 0 for d in range(10)}

        def _now(self):
            return _kp_time.monotonic()

        def is_locked(self):
            return (self.status == "grant") or (self.result is not None)

        def is_pressed(self, key_id, now=None):
            t = self._now() if now is None else now
            return t < float(self.press_timers.get(key_id, 0.0))

        def is_ready_to_finish(self):
            if self.result is not None:
                return True
            if self.finish_at > 0.0 and self._now() >= self.finish_at:
                self.result = "unlocked"
                return True
            return False

        def has_active_timers(self):
            if self.result is not None or self.finish_at > 0.0 or self.status_until > 0.0:
                return True
            if self.press_timers:
                return True
            return False

        def _mark_pressed(self, key_id, duration=0.14):
            self.press_timers[str(key_id)] = self._now() + float(duration)

        def _trigger_shake(self):
            if not getattr(persistent, "reduce_screen_shake", False):
                self.shake_nonce += 1

        def toggle_digit_mark(self, digit_str):
            """Циклическая пометка цифры в детективном блокноте «Быки и Коровы»."""
            d = str(digit_str)
            cur = int(self.digit_marks.get(d, 0))
            self.digit_marks[d] = (cur + 1) % 3
            try:
                ui_sfx_play("click")
            except Exception:
                pass
            renpy.restart_interaction()

        def clear_digit_marks(self):
            for d in range(10):
                self.digit_marks[str(d)] = 0
            try:
                ui_sfx_play("click")
            except Exception:
                pass
            renpy.restart_interaction()

        def press_digit(self, digit_str):
            if self.is_locked():
                return
            d = str(digit_str)
            if len(d) != 1 or d not in "0123456789":
                return

            now = self._now()
            self._mark_pressed(d, 0.14)

            # Если горит статус ошибки/предупреждения — сразу сбрасываем для мгновенного повторного ввода
            if self.status in ("deny", "warn"):
                self.buffer = ""
                self.status = "idle"
                self.status_text = ""
                self.status_until = 0.0

            # Аутентичный DTMF-тон нажатой клавиши 0..9
            nexus_play_sfx("keypad_d" + d, volume=0.88, channel="ui_sfx")

            if len(self.buffer) >= self.code_len:
                renpy.restart_interaction()
                return

            if self.unique_only and (d in self.buffer):
                self.status = "warn"
                self.status_text = __("БЕЗ ПОВТОРОВ")
                self.status_until = now + 0.80
                self._trigger_shake()
                nexus_play_sfx("keypad_deny", volume=0.45, channel="sound")
                renpy.restart_interaction()
                return

            self.buffer += d
            renpy.restart_interaction()

        def press_clear(self):
            """Полный сброс введённого кода (физическая клавиша CLR)."""
            if self.is_locked():
                return
            self._mark_pressed("CLR", 0.14)
            nexus_play_sfx("keypad_clr", volume=0.86, channel="ui_sfx")
            self.buffer = ""
            if self.status in ("deny", "warn"):
                self.status = "idle"
                self.status_text = ""
                self.status_until = 0.0
            renpy.restart_interaction()

        def press_backspace(self):
            """Удаление последней цифры (клавиша Backspace / Delete на клавиатуре)."""
            if self.is_locked():
                return
            self._mark_pressed("CLR", 0.14)
            nexus_play_sfx("keypad_clr", volume=0.78, channel="ui_sfx")
            if self.status in ("deny", "warn"):
                self.buffer = ""
                self.status = "idle"
                self.status_text = ""
                self.status_until = 0.0
            elif self.buffer:
                self.buffer = self.buffer[:-1]
            renpy.restart_interaction()

        def press_ok(self):
            """Подтверждение введённого кода (клавиша OK / Enter)."""
            if self.is_locked():
                return

            now = self._now()
            self._mark_pressed("OK", 0.15)

            if self.status in ("deny", "warn"):
                self.buffer = ""
                self.status = "idle"
                self.status_text = ""
                self.status_until = 0.0
                nexus_play_sfx("keypad_clr", volume=0.70, channel="ui_sfx")
                renpy.restart_interaction()
                return

            if len(self.buffer) < self.code_len:
                self.status = "warn"
                self.status_text = __("НУЖНО {} ЦИФР").format(self.code_len)
                self.status_until = now + 0.78
                self._trigger_shake()
                nexus_play_sfx("keypad_deny", volume=0.68, channel="sound")
                renpy.restart_interaction()
                return

            nexus_play_sfx("keypad_ok", volume=0.65, channel="ui_sfx")

            if self.mode == "lock":
                if self.buffer == self.target_code:
                    self.status = "grant"
                    self.status_text = __("ОТКРЫТО")
                    self.status_until = 0.0
                    self.finish_at = now + 0.68
                    nexus_play_sfx("keypad_grant", volume=0.95, channel="sound")
                else:
                    self.status = "deny"
                    self.status_text = __("ОТКАЗ")
                    self.status_until = now + 0.68
                    self._trigger_shake()
                    nexus_play_sfx("keypad_deny", volume=0.90, channel="sound")
            else:
                # Режим «Быки и Коровы» (Отдел Кадров)
                if len(set(self.buffer)) != self.code_len:
                    self.status = "warn"
                    self.status_text = __("БЕЗ ПОВТОРОВ")
                    self.status_until = now + 0.80
                    self._trigger_shake()
                    nexus_play_sfx("keypad_deny", volume=0.68, channel="sound")
                    renpy.restart_interaction()
                    return

                guess = self.buffer
                store.ch5_hop_guess_count = int(getattr(store, "ch5_hop_guess_count", 0)) + 1
                if store.ch5_hop_guess_count >= 15:
                    try:
                        grant_achievement("fiasco_bro")
                    except Exception:
                        pass

                chk_fn = getattr(store, "check_bulls_and_cows", None)
                if callable(chk_fn):
                    b_cnt, c_cnt = chk_fn(self.target_code, guess)
                else:
                    b_cnt = sum(1 for a, b in zip(self.target_code, guess) if a == b)
                    c_cnt = sum(1 for ch in guess if ch in self.target_code) - b_cnt

                self.attempts.append((store.ch5_hop_guess_count, guess, int(b_cnt), int(c_cnt)))

                if b_cnt == self.code_len:
                    self.status = "grant"
                    self.status_text = __("PIN ПРИНЯТ")
                    self.last_feedback = __("4 БЫКА · ДОСТУП РАЗРЕШЁН")
                    self.status_until = 0.0
                    self.finish_at = now + 0.72
                    nexus_play_sfx("keypad_grant", volume=0.95, channel="sound")
                    if store.ch5_hop_guess_count <= 7:
                        try:
                            grant_achievement("seven_seven_seven_bulls")
                        except Exception:
                            pass
                else:
                    self.status = "deny"
                    self.status_text = __("Б:{}  К:{}").format(b_cnt, c_cnt)
                    self.last_feedback = __("ПОПЫТКА #{:02d}  ·  БЫКИ: {}  ·  КОРОВЫ: {}").format(
                        store.ch5_hop_guess_count, b_cnt, c_cnt
                    )
                    self.status_until = now + 0.82
                    self._trigger_shake()
                    nexus_play_sfx("keypad_deny", volume=0.78, channel="sound")

            renpy.restart_interaction()

        def tick(self):
            """Снимает прожатие клавиш и очищает статус отказа по таймеру."""
            now = self._now()
            changed = False

            if self.press_timers:
                expired = [k for k, exp_t in self.press_timers.items() if now >= float(exp_t)]
                if expired:
                    for k in expired:
                        self.press_timers.pop(k, None)
                    changed = True

            if self.status_until > 0.0 and now >= self.status_until:
                self.status_until = 0.0
                if self.status in ("deny", "warn"):
                    if self.status == "deny":
                        self.buffer = ""
                    self.status = "idle"
                    self.status_text = ""
                    changed = True

            if self.finish_at > 0.0 and now >= self.finish_at:
                self.result = "unlocked"
                changed = True

            if changed:
                renpy.restart_interaction()

        def format_display_slots(self):
            """Форматирует текущие цифры ввода с подчёркиваниями для незаполненных разрядов."""
            chars = list(self.buffer)
            while len(chars) < self.code_len:
                chars.append("_")
            return "  ".join(chars)

        def dev_autofill(self):
            """Dev-хелпер для F9-инспектора: вводит верный код и нажимает OK."""
            if self.is_locked():
                return
            self.buffer = str(self.target_code)[:self.code_len]
            self.status = "idle"
            self.status_text = ""
            self.status_until = 0.0
            self.press_ok()

    # ==========================================================================
    # Публичные Python-хелперы (для сценариев и F9-инспектора)
    # ==========================================================================
    def keypad_get_engine():
        return getattr(store, "_keypad_engine", None)

    def keypad_dev_autofill():
        eng = getattr(store, "_keypad_engine", None)
        if eng is not None:
            eng.dev_autofill()


# ==============================================================================
# GPU-трансформ встроенного ЖК / OLED-экрана
# ==============================================================================

transform keypad_lcd_shader_tf(lcd_w=206.0, lcd_h=74.0, skin_val=0.0, state_val=0.0, no_flash=0.0):
    mesh True
    shader "custom.keypad_lcd"
    u_size (lcd_w, lcd_h)
    u_skin skin_val
    u_state state_val
    u_no_flash no_flash
    pause 0
    repeat

transform keypad_modal_in_tf:
    subpixel True
    alpha 0.0
    zoom 0.965
    easeout_cubic 0.22 alpha 1.0 zoom 1.0


# ==============================================================================
# Переиспользуемый виджет самого физического 3×4 корпуса кодовой панели (520×684)
# ==============================================================================

screen keypad_hardware_unit(eng):
    $ _is_ind = (eng.skin == "industrial")
    $ _no_gpu = bool(getattr(persistent, "disable_gpu_animations", False))
    $ _no_flash = bool(getattr(persistent, "reduce_flashes", False))
    $ _no_shake = bool(getattr(persistent, "reduce_screen_shake", False))
    $ _now = eng._now()

    $ _st_val = 1.0 if eng.status == "grant" else (2.0 if eng.status in ("deny", "warn") else 0.0)
    $ _skin_val = 0.0 if _is_ind else 1.0
    $ _chassis_img = "gui/minigames/keypad/industrial_chassis.png" if _is_ind else "gui/minigames/keypad/orbital_chassis.png"
    $ _pfx = "ind_key" if _is_ind else "orb_key"

    # Проверенная попиксельно геометрия ниши 3×4 для каждого корпуса (520×684)
    $ _grid_x0 = 103 if _is_ind else 104
    $ _grid_y0 = 271 if _is_ind else 274
    $ _col_step = 104
    $ _row_step = 76

    fixed:
        xysize (520, 684)
        id ("keypad_hw_" + str(eng.shake_nonce))
        at (nexus_panel_shake_tf if (eng.shake_nonce > 0 and not _no_shake) else nexus_identity_tf)

        # 1. Физический металлический корпус с тенью глубины (Nano Banana RGBA)
        add _chassis_img pos (0, 0)

        # 2. Заводские физические светодиоды + утопленный ретро-ЖК экран
        if _is_ind:
            # Левый диод (Красный: тусклое дежурное свечение при блокировке, яркий при отказе, выкл при открытии)
            if eng.status in ("deny", "warn"):
                add "gui/minigames/keypad/led_red.png" anchor (0.5, 0.5) pos (104, 134)
            elif eng.status == "grant":
                add "gui/minigames/keypad/led_off.png" anchor (0.5, 0.5) pos (104, 134)
            else:
                add "gui/minigames/keypad/led_off.png" anchor (0.5, 0.5) pos (104, 134)
                add "gui/minigames/keypad/led_red.png" anchor (0.5, 0.5) pos (104, 134) alpha 0.36

            # Правый диод (Зелёный: загорается при разблокировке замка)
            if eng.status == "grant":
                add "gui/minigames/keypad/led_green.png" anchor (0.5, 0.5) pos (162, 134)
            else:
                add "gui/minigames/keypad/led_off.png" anchor (0.5, 0.5) pos (162, 134)

            # Утопленный ретро-ЖК экран (точные границы: x=222, y=92, w=206, h=74)
            fixed:
                pos (222, 92)
                xysize (206, 74)

                if _no_gpu:
                    $ _fb_lcd = "#4e7c44" if eng.status == "grant" else ("#7c3a2d" if eng.status in ("deny", "warn") else "#4e5e38")
                    add Solid(_fb_lcd, xysize=(206, 74))
                else:
                    add Solid("#ffffff", xysize=(206, 74)):
                        at keypad_lcd_shader_tf(206.0, 74.0, 0.0, _st_val, 1.0 if _no_flash else 0.0)

                # Полупрозрачные «призрачные» сегменты 8 8 8 8 в подложке ЖК-кристаллов
                if eng.status == "idle":
                    text "8  8  8  8":
                        font UI_FONT_BOLD
                        size 32
                        color "#16200f22"
                        align (0.5, 0.52)
                        substitute False

                # Активное показание ЖК-экрана
                if eng.status == "idle":
                    text eng.format_display_slots():
                        font UI_FONT_BOLD
                        size 32
                        color "#141d0eeb"
                        align (0.5, 0.52)
                        substitute False
                else:
                    $ _ind_sz = 23 if len(eng.status_text) <= 8 else 18
                    text eng.status_text:
                        font UI_FONT_BOLD
                        size _ind_sz
                        color ("#0b1a0c" if eng.status == "grant" else "#1f0908")
                        align (0.5, 0.52)
                        text_align 0.5
                        substitute False

        else:
            # 3. Орбитальный сумеречно-циановый OLED экран (точные границы: x=84, y=82, w=350, h=112)
            fixed:
                pos (84, 82)
                xysize (350, 112)

                if _no_gpu:
                    $ _fb_oled = "#0d352a" if eng.status == "grant" else ("#3d1218" if eng.status in ("deny", "warn") else "#0b2034")
                    add Solid(_fb_oled, xysize=(350, 112))
                else:
                    add Solid("#ffffff", xysize=(350, 112)):
                        at keypad_lcd_shader_tf(350.0, 112.0, 1.0, _st_val, 1.0 if _no_flash else 0.0)

                # Верхняя строка телеметрии OLED
                if eng.mode == "bulls_cows":
                    $ _oled_top = eng.last_feedback if eng.last_feedback else __("ВВЕДИТЕ 4 УНИКАЛЬНЫЕ ЦИФРЫ")
                else:
                    if eng.status == "grant":
                        $ _oled_top = __("ДОСТУП РАЗРЕШЁН")
                    elif eng.status == "deny":
                        $ _oled_top = __("ДОСТУП ОТКЛОНЁН")
                    elif eng.status == "warn":
                        $ _oled_top = __("ПРОВЕРЬТЕ ВВОД")
                    else:
                        $ _oled_top = __("КОД ДОСТУПА")

                $ _oled_top_col = "#8af5b8dd" if eng.status == "grant" else ("#ff9a92dd" if eng.status in ("deny", "warn") else "#78c8f2cc")
                text _oled_top:
                    font UI_FONT_SEMIBOLD
                    size 12
                    color _oled_top_col
                    xalign 0.5
                    ypos 14
                    text_align 0.5
                    substitute False

                # Основное крупное табло OLED
                if eng.status == "idle":
                    text eng.format_display_slots():
                        font UI_FONT_BOLD
                        size 40
                        color "#b4f0ff"
                        outlines [(2, "#38b4ff30", 0, 0)]
                        xalign 0.5
                        ypos 38
                        substitute False
                else:
                    $ _orb_col = "#96ffc4" if eng.status == "grant" else "#ff8e86"
                    $ _orb_sz = 32 if len(eng.status_text) <= 10 else 24
                    text eng.status_text:
                        font UI_FONT_BOLD
                        size _orb_sz
                        color _orb_col
                        outlines [(2, "#00000055", 0, 1)]
                        xalign 0.5
                        ypos 44
                        text_align 0.5
                        substitute False

        # 4. Матрица 3×4 физически прожимаемых 3D-кейкапов (мышь + клавиатура!)
        $ _rows = (("1", "2", "3"), ("4", "5", "6"), ("7", "8", "9"), ("CLR", "0", "OK"))
        for _r_idx, _row in enumerate(_rows):
            for _c_idx, _kid in enumerate(_row):
                $ _kx = _grid_x0 + _c_idx * _col_step
                $ _ky = _grid_y0 + _r_idx * _row_step
                $ _is_down = eng.is_pressed(_kid, _now)
                $ _dy = 4 if _is_down else 0

                $ _is_worn = (_is_ind and len(_kid) == 1 and (_kid in eng.worn_digits))
                if _kid == "CLR":
                    $ _cap_kind = _pfx + "_clr"
                    $ _k_act = Function(eng.press_clear)
                elif _kid == "OK":
                    $ _cap_kind = _pfx + "_ok"
                    $ _k_act = Function(eng.press_ok)
                else:
                    $ _cap_kind = (_pfx + "_worn") if _is_worn else (_pfx + "_std")
                    $ _k_act = Function(eng.press_digit, _kid)

                $ _img_idle = "gui/minigames/keypad/{}_{}.png".format(_cap_kind, "pressed" if _is_down else "idle")
                $ _img_hov  = "gui/minigames/keypad/{}_{}.png".format(_cap_kind, "pressed" if _is_down else "hover")

                # Статус в режиме Быки и Коровы (уже выбрана в текущем буфере / пометка в блокноте)
                $ _in_buf = (eng.unique_only and len(_kid) == 1 and (_kid in eng.buffer))
                $ _dmark = int(eng.digit_marks.get(_kid, 0)) if (eng.mode == "bulls_cows" and len(_kid) == 1) else 0

                fixed:
                    pos (_kx, _ky)
                    xysize (104, 80)

                    button:
                        style "empty"
                        xysize (104, 80)
                        padding (0, 0)
                        idle_background _img_idle
                        hover_background _img_hov
                        insensitive_background _img_idle
                        hover_sound UI_SFX_HOVER
                        activate_sound None
                        sensitive (not eng.is_locked())
                        action _k_act

                        fixed:
                            xysize (104, 80)

                            # Подпись на верхней грани 3D-кейкапа (сдвигается ровно на +4 px при прожатии!)
                            if _is_worn:
                                add "gui/minigames/keypad/worn_digit_{}.png".format(_kid):
                                    anchor (0.5, 0.5)
                                    pos (52, 29 + _dy)
                                    alpha (0.82 if _is_down else 0.96)
                            else:
                                $ _txt_sz = 18 if _kid in ("CLR", "OK") else 30
                                if _in_buf:
                                    $ _txt_col = "#72d8ff99"
                                elif _dmark == 1:
                                    $ _txt_col = "#d86b6b6e"
                                elif _dmark == 2:
                                    $ _txt_col = "#8ef2b8ff"
                                elif _is_ind:
                                    $ _txt_col = "#dcd8ccdd" if _is_down else "#eeeae0f2"
                                else:
                                    $ _txt_col = "#c8e4ffdd" if _is_down else "#f0f7ffff"

                                text _kid:
                                    font UI_FONT_BOLD
                                    size _txt_sz
                                    color _txt_col
                                    outlines [(1, "#00000066", 0, 1)]
                                    anchor (0.5, 0.5)
                                    pos (52, 29 + _dy)
                                    substitute False

                            # Мини-индикатор активной цифры / заметки (режим «Быки и Коровы»)
                            if _in_buf:
                                add Solid("#7ad4ff", xysize=(7, 7)) pos (78, 12 + _dy)
                            elif _dmark == 2:
                                add Solid("#7ce8a8", xysize=(7, 7)) pos (78, 12 + _dy)
                            elif _dmark == 1:
                                add Solid("#e06868aa", xysize=(7, 3)) pos (76, 14 + _dy)


# ==============================================================================
# Пристыкованная стеклянная панель диагностики «Быки и Коровы» (Отдел Кадров)
# ==============================================================================

screen keypad_bulls_cows_panel(eng):
    $ _att_cnt = int(getattr(store, "ch5_hop_guess_count", len(eng.attempts)))

    frame:
        background Solid(NEXUS_BORDER_CYAN)
        padding (2, 2)
        xysize (650, 684)

        frame:
            background Solid("#0b1528f0")
            padding (24, 20)
            xfill True
            yfill True

            vbox:
                spacing 14
                xfill True
                yfill True

                # 1. Шапка панели диагностики
                hbox:
                    xfill True
                    yalign 0.5

                    vbox:
                        spacing 2
                        text _("ДИАГНОСТИКА ТАБЛО  ·  БЫКИ И КОРОВЫ"):
                            font UI_FONT_DISPLAY_BOLD
                            size 21
                            color NEXUS_TEXT_PRIMARY
                            substitute False
                        text _("ПОДБЕРИТЕ 4-ЗНАЧНЫЙ PIN (ВСЕ ЦИФРЫ УНИКАЛЬНЫ)"):
                            font UI_FONT_MEDIUM
                            size 12
                            color NEXUS_TEXT_MUTED
                            substitute False

                    hbox:
                        xalign 1.0
                        yalign 0.5
                        spacing 8

                        textbutton _("ПРОПУСТИТЬ"):
                            style "nexus_skip_btn"
                            ysize 36
                            padding (12, 4)
                            text_size 13
                            sensitive (not eng.is_locked())
                            action Show(
                                "minigame_skip_confirm",
                                title=_("Отдел Кадров: подбор PIN-кода"),
                                desc=_("Подбор 4-значного кода («Быки и Коровы») будет пропущен, а табло сразу переведёт очередь на ваш талон."),
                                confirm_action=[
                                    Function(minigame_skip_consume_confirm),
                                    Hide("minigame_skip_confirm"),
                                    Return("skipped"),
                                ],
                            )

                # 2. Краткая легенда Быков и Коров + счётчик попыток
                frame:
                    background Solid(NEXUS_INSET_BG)
                    padding (14, 10)
                    xfill True

                    hbox:
                        xfill True
                        yalign 0.5
                        spacing 12

                        vbox:
                            spacing 4
                            hbox:
                                spacing 8
                                yalign 0.5
                                frame:
                                    background Solid("#143c2c")
                                    padding (8, 2)
                                    text _("БЫК") font UI_FONT_BOLD size 12 color NEXUS_ACCENT_OK substitute False
                                text _("цифра угадана и стоит на своём месте"):
                                    font UI_FONT_BODY
                                    size 13
                                    color NEXUS_TEXT_SECONDARY
                                    substitute False

                            hbox:
                                spacing 8
                                yalign 0.5
                                frame:
                                    background Solid("#3c2e14")
                                    padding (8, 2)
                                    text _("КОРОВА") font UI_FONT_BOLD size 12 color NEXUS_ACCENT_GOLD substitute False
                                text _("цифра есть в PIN, но на другой позиции"):
                                    font UI_FONT_BODY
                                    size 13
                                    color NEXUS_TEXT_SECONDARY
                                    substitute False

                        frame:
                            xalign 1.0
                            yalign 0.5
                            background Solid("#142440ee")
                            padding (14, 8)
                            vbox:
                                spacing 1
                                xalign 0.5
                                text _("ПОПЫТОК"):
                                    font UI_FONT_BOLD
                                    size 10
                                    color NEXUS_TEXT_MUTED
                                    xalign 0.5
                                    substitute False
                                text str(_att_cnt):
                                    font UI_FONT_BOLD
                                    size 24
                                    color (NEXUS_ACCENT_OK if _att_cnt <= 7 else (NEXUS_ACCENT_WARN if _att_cnt < 15 else NEXUS_ACCENT_ERR))
                                    xalign 0.5
                                    substitute False

                # 3. Интерактивный блокнот детектива: пометки по цифрам 0..9
                frame:
                    background Solid("#0c182ee8")
                    padding (12, 9)
                    xfill True

                    vbox:
                        spacing 6
                        xfill True

                        hbox:
                            xfill True
                            yalign 0.5
                            text _("ЗАМЕТКИ ПО ЦИФРАМ (КЛИК: ИСКЛЮЧИТЬ / ПОДТВЕРДИТЬ)"):
                                font UI_FONT_SEMIBOLD
                                size 11
                                color NEXUS_TEXT_MUTED
                                substitute False
                            textbutton _("СБРОС"):
                                style "empty"
                                xalign 1.0
                                action Function(eng.clear_digit_marks)
                                text_font UI_FONT_BOLD
                                text_size 11
                                text_color NEXUS_TEXT_MUTED
                                text_hover_color NEXUS_ACCENT_CYAN

                        hbox:
                            spacing 6
                            xalign 0.5
                            for _di in range(10):
                                $ _ds = str(_di)
                                $ _mk = int(eng.digit_marks.get(_ds, 0))
                                $ _m_bg = "#361820ee" if _mk == 1 else ("#153d2dee" if _mk == 2 else "#13223dee")
                                $ _m_hov = "#4e222df5" if _mk == 1 else ("#1f5841f5" if _mk == 2 else "#1f355df5")
                                $ _m_col = "#e67c7c99" if _mk == 1 else ("#8cf5b8" if _mk == 2 else NEXUS_TEXT_PRIMARY)

                                button:
                                    style "empty"
                                    xysize (50, 34)
                                    background Solid(_m_bg)
                                    hover_background Solid(_m_hov)
                                    hover_sound UI_SFX_HOVER
                                    activate_sound None
                                    action Function(eng.toggle_digit_mark, _ds)

                                    text _ds:
                                        font UI_FONT_BOLD
                                        size 16
                                        color _m_col
                                        strikethrough (_mk == 1)
                                        align (0.5, 0.5)
                                        substitute False

                # 4. Живой журнал попыток (с прокруткой и автопрокруткой вниз)
                hbox:
                    xfill True
                    text _("ЖУРНАЛ ПРОВЕРОК"):
                        font UI_FONT_BOLD
                        size 12
                        color NEXUS_ACCENT_CYAN
                        substitute False
                    text _("ЦЕЛЬ: 4 БЫКА"):
                        font UI_FONT_SEMIBOLD
                        size 12
                        color NEXUS_TEXT_MUTED
                        xalign 1.0
                        substitute False

                frame:
                    background Solid(NEXUS_INSET_BG)
                    padding (10, 10)
                    xfill True
                    yfill True

                    if not eng.attempts:
                        vbox:
                            align (0.5, 0.5)
                            spacing 6
                            text _("Попыток ещё не было"):
                                font UI_FONT_SEMIBOLD
                                size 17
                                color NEXUS_TEXT_SECONDARY
                                xalign 0.5
                                substitute False
                            text _("Введите 4 разные цифры на панели слева и нажмите OK."):
                                font UI_FONT_BODY
                                size 14
                                color NEXUS_TEXT_MUTED
                                xalign 0.5
                                text_align 0.5
                                substitute False
                    else:
                        viewport:
                            xfill True
                            yfill True
                            scrollbars "vertical"
                            mousewheel True
                            draggable True
                            yinitial 1.0

                            vbox:
                                spacing 6
                                xfill True

                                for _row_i, (_anum, _aguess, _abulls, _acows) in enumerate(eng.attempts):
                                    $ _is_win_row = (_abulls == eng.code_len)
                                    $ _row_bg = "#14382be8" if _is_win_row else ("#122038cc" if (_row_i % 2 == 0) else "#0e1a30cc")
                                    $ _spaced_g = "  ".join(list(_aguess))

                                    frame:
                                        background Solid(_row_bg)
                                        padding (14, 9)
                                        xfill True

                                        hbox:
                                            xfill True
                                            yalign 0.5
                                            spacing 12

                                            text "#{:02d}".format(_anum):
                                                font UI_FONT_BOLD
                                                size 14
                                                color NEXUS_TEXT_MUTED
                                                xsize 46
                                                yalign 0.5
                                                substitute False

                                            text _spaced_g:
                                                font UI_FONT_BOLD
                                                size 22
                                                color (NEXUS_ACCENT_OK if _is_win_row else NEXUS_TEXT_PRIMARY)
                                                yalign 0.5
                                                substitute False

                                            hbox:
                                                xalign 1.0
                                                yalign 0.5
                                                spacing 8

                                                frame:
                                                    background Solid("#153d2dee" if _abulls > 0 else "#162033aa")
                                                    padding (10, 4)
                                                    xsize 118
                                                    text (__("БЫКИ: {}").format(_abulls)):
                                                        font UI_FONT_BOLD
                                                        size 13
                                                        color (NEXUS_ACCENT_OK if _abulls > 0 else NEXUS_TEXT_MUTED)
                                                        align (0.5, 0.5)
                                                        substitute False

                                                frame:
                                                    background Solid("#3d2f14ee" if _acows > 0 else "#162033aa")
                                                    padding (10, 4)
                                                    xsize 132
                                                    text (__("КОРОВЫ: {}").format(_acows)):
                                                        font UI_FONT_BOLD
                                                        size 13
                                                        color (NEXUS_ACCENT_GOLD if _acows > 0 else NEXUS_TEXT_MUTED)
                                                        align (0.5, 0.5)
                                                        substitute False

                # 5. Нижняя строка управления
                hbox:
                    xfill True
                    yalign 0.5
                    text _("Клавиатура: 0-9 · Backspace · Enter · Esc"):
                        font UI_FONT_MEDIUM
                        size 13
                        color NEXUS_TEXT_MUTED
                        yalign 0.5
                        substitute False

                    textbutton _("ОТОЙТИ (ESC)"):
                        style "nexus_exit_btn"
                        xalign 1.0
                        ysize 38
                        padding (18, 6)
                        text_size 14
                        sensitive (not eng.is_locked())
                        action Return("abort")


# ==============================================================================
# Главный модальный экран физической 3×4 кодовой панели
# ==============================================================================

screen keypad_modal_screen(eng):
    modal True
    zorder 150

    # Тикаем только пока прожата клавиша, горит статус или идёт короткая задержка открытия
    if eng.has_active_timers():
        timer 0.04 repeat True action [
            If(eng.is_ready_to_finish(), Return("unlocked"), Function(eng.tick))
        ]

    # Привязки физической клавиатуры (верхний ряд + Numpad + Backspace/Enter/Esc)
    for _d_key in ("0", "1", "2", "3", "4", "5", "6", "7", "8", "9"):
        key ("K_" + _d_key) action Function(eng.press_digit, _d_key)
        key ("K_KP" + _d_key) action Function(eng.press_digit, _d_key)

    key "K_BACKSPACE" action Function(eng.press_backspace)
    key "K_DELETE" action Function(eng.press_backspace)
    key "K_c" action Function(eng.press_clear)
    key "K_RETURN" action Function(eng.press_ok)
    key "K_KP_ENTER" action Function(eng.press_ok)
    key "K_SPACE" action NullAction()
    key "K_ESCAPE" action If(not eng.is_locked(), Return("abort"))
    key "game_menu" action If(not eng.is_locked(), Return("abort"))

    # 1. Размытый фон текущей сцены + сумеречная подложка
    $ _bg_snap = _keypad_get_backdrop()
    if _bg_snap is not None:
        add _bg_snap
        add Solid("#050a149e")
    else:
        add Solid("#050a14d8")

    # 2. Контент модального окна (один корпус по центру или корпус + журнал Быков и Коров)
    $ _no_gpu = bool(getattr(persistent, "disable_gpu_animations", False))

    if eng.mode == "bulls_cows":
        hbox:
            align (0.5, 0.52)
            spacing 26
            at (nexus_identity_tf if _no_gpu else keypad_modal_in_tf)

            use keypad_hardware_unit(eng)
            use keypad_bulls_cows_panel(eng)
    else:
        vbox:
            align (0.5, 0.50)
            spacing 10
            at (nexus_identity_tf if _no_gpu else keypad_modal_in_tf)

            # Аккуратная верхняя табличка локации / замка над корпусом
            if eng.title or eng.subtitle:
                frame:
                    xalign 0.5
                    xsize 476
                    background Solid("#0b1322dc" if eng.skin == "orbital" else "#161816dc")
                    padding (18, 10)

                    vbox:
                        spacing 2
                        xalign 0.5
                        if eng.title:
                            text eng.title:
                                font UI_FONT_DISPLAY_BOLD
                                size 18
                                color (NEXUS_TEXT_PRIMARY if eng.skin == "orbital" else "#e6e2d5")
                                xalign 0.5
                                text_align 0.5
                                substitute False
                        if eng.subtitle:
                            text eng.subtitle:
                                font UI_FONT_MEDIUM
                                size 12
                                color (NEXUS_TEXT_MUTED if eng.skin == "orbital" else "#a5a092")
                                xalign 0.5
                                text_align 0.5
                                substitute False

            # Сам физический 3×4 корпус с 3D-кейкапами
            fixed:
                xalign 0.5
                xysize (520, 684)
                use keypad_hardware_unit(eng)

            # Нижняя панель подсказки клавиш и кнопка «Отойти»
            hbox:
                xalign 0.5
                xsize 476
                yalign 0.5

                text _("Клавиатура: 0-9 · Backspace · Enter"):
                    font UI_FONT_MEDIUM
                    size 13
                    color (NEXUS_TEXT_MUTED if eng.skin == "orbital" else "#b2ada0")
                    yalign 0.5
                    substitute False

                textbutton _("ОТОЙТИ (ESC)"):
                    style "nexus_exit_btn"
                    xalign 1.0
                    ysize 38
                    padding (18, 6)
                    text_size 14
                    sensitive (not eng.is_locked())
                    action Return("abort")


# ==============================================================================
# Публичные метки вызова из сюжетных глав
# ==============================================================================

label show_keypad_lock(target_code, skin="orbital", worn_digits="", title="", subtitle="", code_len=4):
    $ _kp_prev_rollback = _rollback
    $ _rollback = False
    $ _keypad_capture_backdrop()
    $ _keypad_engine = NexusKeypadEngine(
        mode="lock",
        skin=skin,
        target_code=target_code,
        code_len=code_len,
        worn_digits=worn_digits,
        title=title,
        subtitle=subtitle,
    )
    $ ui_sfx_play("panel_open")
    call screen keypad_modal_screen(_keypad_engine)
    $ _kp_res = _return
    $ _keypad_engine = None
    $ _keypad_clear_backdrop()
    $ _rollback = _kp_prev_rollback
    return _kp_res


label show_keypad_bulls_cows(secret_pin, title="", subtitle=""):
    $ _kp_prev_rollback = _rollback
    $ _rollback = False
    $ minigame_skip_clear_ctx()
    $ _keypad_capture_backdrop()
    $ _keypad_engine = NexusKeypadEngine(
        mode="bulls_cows",
        skin="orbital",
        target_code=secret_pin,
        code_len=4,
        worn_digits="",
        title=title,
        subtitle=subtitle,
    )
    $ ui_sfx_play("panel_open")
    call screen keypad_modal_screen(_keypad_engine)
    $ _kp_res = _return
    $ _keypad_engine = None
    $ _keypad_clear_backdrop()
    $ _rollback = _kp_prev_rollback
    return _kp_res
