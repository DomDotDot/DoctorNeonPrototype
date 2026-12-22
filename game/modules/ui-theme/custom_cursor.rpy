################################################################################
## Интерактивный кастомный курсор «Сумеречное стекло»
## Semitone Resonance — Мягкий стеклянный курсор с финальным расколом
##
## Состояния:
##   1. Мягкий пружинный клик (сжатие 1.0 -> 0.86 строго к точке hotspot)
##   2. Рука с указательным пальцем на всех кликабельных элементах и слайдерах
##   3. Анимированная иконка fast-forward (>>) во время пропуска (Ctrl / Skip)
##   4. Финальный раскол после «Абсолютной... Тишиной.» в 5-bell-toll.rpy:
##      живой разлёт 9 осколков стекла прямо от курсора игрока + перманентный
##      скол с трещинками и 2 парящими микро-осколками (подтверждение финала).
################################################################################

default persistent.custom_cursor_enabled = True
default persistent.cursor_shattered = False


init -1 python:
    import math
    import time as _cursor_time
    import pygame as _cursor_pygame

    # Временное состояние анимации раскола и dev-превью (не сохраняется в сейвах)
    _cursor_shatter_burst = None       # dict(start_t, x, y, shards)
    _cursor_ff_preview_until = 0.0     # perf_counter timestamp для dev-превью >>
    _dev_cursor_force_intact = False   # позволяет в dev-режиме смотреть целый курсор поверх game_finished

    _CURSOR_HOTSPOTS = {
        "arrow": (10.0, 8.0),
        "hand": (21.0, 7.0),
        "ff": (32.0, 32.0),
    }

    def is_cursor_shattered():
        """Возвращает True, если курсор расколот (финал 9 главы или пройденная игра)."""
        if config.developer and _dev_cursor_force_intact:
            return False
        if getattr(persistent, "cursor_shattered", False):
            return True
        fn = globals().get("is_game_finished", None)
        if callable(fn):
            try:
                return bool(fn())
            except Exception:
                return False
        return bool(getattr(persistent, "game_finished", False) or getattr(persistent, "end_unlocked", False))

    def _build_shatter_shards(origin_x, origin_y):
        """Создаёт 9 выразительных стеклянных осколков, разлетающихся от скола курсора."""
        # (shard_idx, dx0, dy0, vx, vy, up_drift, rot0, vrot, scale, duration)
        specs = [
            (0,  16.0, 20.0,  132.0,  -24.0, 34.0,  12.0,  195.0, 0.92, 1.55),
            (1,  22.0, 26.0,  156.0,   32.0, 26.0, -28.0, -240.0, 0.84, 1.48),
            (2,  14.0, 31.0,   78.0,   88.0, 22.0,  45.0,  165.0, 0.88, 1.52),
            (0,  26.0, 18.0,  168.0,  -52.0, 42.0, -14.0,  280.0, 0.64, 1.38),
            (1,  18.0, 35.0,   38.0,  112.0, 18.0,  62.0, -210.0, 0.72, 1.45),
            (2,  24.0, 29.0,  104.0,   58.0, 30.0, -48.0,  310.0, 0.56, 1.32),
            (0,  11.0, 24.0,  -36.0,   64.0, 36.0,  28.0, -175.0, 0.52, 1.40),
            (1,  20.0, 22.0,   92.0,  -68.0, 46.0, -72.0,  255.0, 0.48, 1.28),
            (2,  16.0, 28.0,   54.0,   14.0, 38.0,  95.0, -320.0, 0.42, 1.65),
        ]
        shards = []
        for s_idx, dx0, dy0, vx, vy, up_drift, rot0, vrot, sc, dur in specs:
            shards.append({
                "idx": s_idx,
                "x0": origin_x + dx0,
                "y0": origin_y + dy0,
                "vx": vx,
                "vy": vy,
                "up": up_drift,
                "rot0": rot0,
                "vrot": vrot,
                "scale": sc,
                "dur": dur,
            })
        return shards

    def trigger_cursor_shatter(force_preview=False):
        """
        Запускает живую беззвучную анимацию раскола курсора на 9 осколков стекла
        и переводит курсор в перманентное расколотое состояние.
        """
        global _cursor_shatter_burst, _dev_cursor_force_intact

        if renpy.predicting():
            return

        _dev_cursor_force_intact = False
        already_shattered = bool(getattr(persistent, "cursor_shattered", False))

        persistent.cursor_shattered = True
        renpy.save_persistent()
        if (not force_preview) and already_shattered:
            return

        mx, my = renpy.get_mouse_pos()
        sw = float(config.screen_width)
        sh = float(config.screen_height)
        if (mx <= 1 and my <= 1) or mx < 0 or my < 0 or mx > sw or my > sh:
            mx = sw * 0.52
            my = sh * 0.55

        _cursor_shatter_burst = {
            "start_t": _cursor_time.perf_counter(),
            "x": float(mx),
            "y": float(my),
            "shards": _build_shatter_shards(float(mx), float(my)),
        }

        md = getattr(config, "mouse_displayable", None)
        if md is not None:
            renpy.redraw(md, 0)
        if force_preview:
            renpy.restart_interaction()

    def reset_cursor_shatter(dev_only=False):
        """
        Восстанавливает целый курсор.
        При dev_only=True также включает _dev_cursor_force_intact, чтобы можно было
        повторно тестировать анимацию даже при установленном persistent.game_finished.
        """
        global _cursor_shatter_burst, _dev_cursor_force_intact
        _cursor_shatter_burst = None
        persistent.cursor_shattered = False
        if dev_only and config.developer:
            _dev_cursor_force_intact = True
        else:
            _dev_cursor_force_intact = False
        renpy.save_persistent()
        md = getattr(config, "mouse_displayable", None)
        if md is not None:
            renpy.redraw(md, 0)
        renpy.restart_interaction()

    def trigger_cursor_ff_preview(duration=2.5):
        """Dev-превью анимированной иконки fast-forward (>>) на указанное время."""
        global _cursor_ff_preview_until
        if not config.developer:
            return
        _cursor_ff_preview_until = _cursor_time.perf_counter() + float(duration)
        md = getattr(config, "mouse_displayable", None)
        if md is not None:
            renpy.redraw(md, 0)

    class SemitoneCursorDisplayable(renpy.Displayable):
        """
        Кастомный интерактивный курсор «Сумеречное стекло» для config.mouse_displayable.
        Управляет состояниями (стрелка / рука / fast-forward), пружинным сжатием при клике,
        парящими микро-осколками после финала и живым разлётом 9 осколков в момент раскола.
        """

        def __init__(self):
            super(SemitoneCursorDisplayable, self).__init__()
            self._d_arrow = renpy.displayable("gui/cursor/cursor_arrow.png")
            self._d_arrow_sh = renpy.displayable("gui/cursor/cursor_arrow_shattered.png")
            self._d_hand = renpy.displayable("gui/cursor/cursor_hand.png")
            self._d_hand_sh = renpy.displayable("gui/cursor/cursor_hand_shattered.png")
            self._d_ff = renpy.displayable("gui/cursor/cursor_ff_chevron.png")
            self._d_ff_sh = renpy.displayable("gui/cursor/cursor_ff_chevron_shattered.png")
            self._d_shards = [
                renpy.displayable("gui/cursor/cursor_shard_1.png"),
                renpy.displayable("gui/cursor/cursor_shard_2.png"),
                renpy.displayable("gui/cursor/cursor_shard_3.png"),
            ]
            self._click_scale = 1.0
            self._last_time = None

        def visit(self):
            return [
                self._d_arrow,
                self._d_arrow_sh,
                self._d_hand,
                self._d_hand_sh,
                self._d_ff,
                self._d_ff_sh,
            ] + self._d_shards

        def _is_enabled(self):
            if renpy.variant("touch"):
                return False
            return bool(getattr(persistent, "custom_cursor_enabled", True))

        def _has_mouse_cursor(self):
            return self._is_enabled()

        def _detect_mode(self, now):
            # 1. Режим пропуска (Fast-Forward >>) имеет высший приоритет
            if renpy.is_skipping():
                return "ff"
            if config.developer and now < _cursor_ff_preview_until:
                return "ff"

            # 2. Проверяем наведение на кликабельные элементы (кнопки, слайдеры, ссылки)
            focus_mouse = renpy.display.focus.get_mouse()
            if focus_mouse == "default":
                return "arrow"
            if focus_mouse in ("button", "pressed_button", "hyperlink", "pointer", "bar", "drag", "hand"):
                return "hand"

            focused = renpy.display.focus.get_focused()
            if focused is not None:
                if isinstance(focused, (renpy.display.behavior.Bar, renpy.display.dragdrop.Drag)):
                    return "hand"

            for mname in renpy.get_mouse_names():
                if mname == "default":
                    break
                if mname in ("button", "pressed_button", "hyperlink", "pointer", "bar", "drag", "hand"):
                    return "hand"

            return "arrow"

        def _is_lmb_pressed(self):
            try:
                return bool(_cursor_pygame.mouse.get_pressed()[0])
            except Exception:
                return False

        def render(self, width, height, st, at):
            global _cursor_shatter_burst

            rv = renpy.Render(width, height)
            if not self._is_enabled():
                return rv

            now = _cursor_time.perf_counter()
            if self._last_time is None:
                dt = 0.016
            else:
                dt = max(0.001, min(now - self._last_time, 0.05))
            self._last_time = now

            disable_gpu = bool(getattr(persistent, "disable_gpu_animations", False))
            shattered = is_cursor_shattered()
            mode = self._detect_mode(now)
            pressed = self._is_lmb_pressed()

            # Плавное пружинное сжатие при клике (1.0 -> 0.86)
            target_scale = 0.86 if pressed else 1.0
            if disable_gpu:
                self._click_scale = 0.88 if pressed else 1.0
            else:
                rate = 30.0 if pressed else 18.0
                factor = 1.0 - math.exp(-rate * dt)
                self._click_scale += (target_scale - self._click_scale) * factor
                if abs(self._click_scale - target_scale) < 0.002:
                    self._click_scale = target_scale

            scale = self._click_scale
            mx, my = renpy.get_mouse_pos()
            in_bounds = (0 <= mx < width) and (0 <= my < height) and renpy.is_mouse_visible()

            need_fast_redraw = False
            if (not disable_gpu) and abs(scale - target_scale) > 0.002:
                need_fast_redraw = True

            # ------------------------------------------------------------------
            # 1. Отрисовка основного курсора
            # ------------------------------------------------------------------
            if in_bounds:
                if mode == "ff":
                    need_fast_redraw = (not disable_gpu)
                    # Пара скруглённых стеклянных шевронов >> с мягким переливом вправо
                    c_scale = 0.72 * scale
                    if disable_gpu:
                        off1, off2 = 0.0, 0.0
                        a1, a2 = 0.96, 0.96
                    else:
                        phase = now * 8.5
                        w1 = 0.5 + 0.5 * math.sin(phase)
                        w2 = 0.5 + 0.5 * math.sin(phase - 1.35)
                        off1 = (w1 - 0.5) * 3.2
                        off2 = (w2 - 0.5) * 3.2
                        a1 = 0.76 + 0.24 * w1
                        a2 = 0.76 + 0.24 * w2

                    left_d = Transform(self._d_ff, zoom=c_scale, alpha=a1, subpixel=True)
                    right_src = self._d_ff_sh if shattered else self._d_ff
                    right_d = Transform(right_src, zoom=c_scale, alpha=a2, subpixel=True)

                    cr1 = renpy.render(left_d, width, height, st, at)
                    cr2 = renpy.render(right_d, width, height, st, at)

                    half_w = 32.0 * c_scale
                    half_h = 32.0 * c_scale
                    gap = 15.5 * scale
                    rv.subpixel_blit(cr1, (mx - half_w - gap * 0.5 + off1, my - half_h))
                    rv.subpixel_blit(cr2, (mx - half_w + gap * 0.5 + off2, my - half_h))

                else:
                    if mode == "hand":
                        sprite = self._d_hand_sh if shattered else self._d_hand
                        hx, hy = _CURSOR_HOTSPOTS["hand"]
                    else:
                        sprite = self._d_arrow_sh if shattered else self._d_arrow
                        hx, hy = _CURSOR_HOTSPOTS["arrow"]

                    if abs(scale - 1.0) > 0.001:
                        disp = Transform(sprite, zoom=scale, subpixel=True)
                    else:
                        disp = sprite

                    cr = renpy.render(disp, width, height, st, at)
                    # Привязка к hotspot * scale — кончик острия/пальца неподвижен при клике!
                    rv.subpixel_blit(cr, (mx - hx * scale, my - hy * scale))

                    # 2 крошечных парящих микро-осколка рядом со сколом расколотой стрелки
                    if mode == "arrow" and shattered and not disable_gpu:
                        bob1_x = math.sin(now * 1.9) * 1.4
                        bob1_y = math.cos(now * 1.6) * 2.1
                        rot1 = 18.0 + math.sin(now * 1.4) * 7.0
                        s1_d = Transform(
                            self._d_shards[0],
                            zoom=0.40 * scale,
                            rotate=rot1,
                            alpha=0.88,
                            subpixel=True,
                        )
                        sr1 = renpy.render(s1_d, width, height, st, at)
                        sw1, sh1 = sr1.get_size()
                        rv.subpixel_blit(sr1, (mx + (27.0 + bob1_x) * scale - sw1 * 0.5, my + (28.0 + bob1_y) * scale - sh1 * 0.5))

                        bob2_x = math.cos(now * 1.5 + 1.2) * 1.6
                        bob2_y = math.sin(now * 1.3 + 0.8) * 2.4
                        rot2 = -34.0 + math.cos(now * 1.2) * 9.0
                        s2_d = Transform(
                            self._d_shards[1],
                            zoom=0.33 * scale,
                            rotate=rot2,
                            alpha=0.78,
                            subpixel=True,
                        )
                        sr2 = renpy.render(s2_d, width, height, st, at)
                        sw2, sh2 = sr2.get_size()
                        rv.subpixel_blit(sr2, (mx + (35.0 + bob2_x) * scale - sw2 * 0.5, my + (39.0 + bob2_y) * scale - sh2 * 0.5))

            # ------------------------------------------------------------------
            # 2. Живой разлёт 9 осколков стекла в момент финального раскола
            # ------------------------------------------------------------------
            if _cursor_shatter_burst is not None:
                elapsed = now - _cursor_shatter_burst["start_t"]
                if elapsed >= 1.75:
                    _cursor_shatter_burst = None
                else:
                    need_fast_redraw = True
                    # Краткая ледяная вспышка на линии разлома (0.00s..0.30s)
                    if elapsed < 0.30:
                        ft = elapsed / 0.30
                        f_alpha = (1.0 - ft) * (1.0 - ft) * 0.90
                        f_zoom = 0.55 + ft * 1.15
                        flash_d = Transform(
                            self._d_shards[0],
                            zoom=f_zoom,
                            rotate=45.0,
                            alpha=f_alpha,
                            blend="add",
                            subpixel=True,
                        )
                        fr = renpy.render(flash_d, width, height, st, at)
                        fw, fh = fr.get_size()
                        rv.subpixel_blit(fr, (_cursor_shatter_burst["x"] + 16.0 - fw * 0.5, _cursor_shatter_burst["y"] + 24.0 - fh * 0.5))

                    # 9 осколков с мягким замедлением и лёгким всплытием вверх (в рифму со слезой)
                    drag_factor = (1.0 - math.exp(-2.6 * elapsed)) / 2.6
                    for sh_item in _cursor_shatter_burst["shards"]:
                        dur = sh_item["dur"]
                        if elapsed >= dur:
                            continue
                        p = elapsed / dur
                        # Плавное исчезновение во второй половине полёта
                        sh_alpha = 1.0 if p < 0.35 else max(0.0, 1.0 - ((p - 0.35) / 0.65) ** 1.5)
                        if sh_alpha <= 0.005:
                            continue

                        sx = sh_item["x0"] + sh_item["vx"] * drag_factor
                        sy = sh_item["y0"] + sh_item["vy"] * drag_factor - sh_item["up"] * (elapsed * elapsed)
                        srot = sh_item["rot0"] + sh_item["vrot"] * drag_factor
                        szoom = sh_item["scale"] * (1.0 - 0.18 * p)

                        sh_d = Transform(
                            self._d_shards[sh_item["idx"]],
                            zoom=szoom,
                            rotate=srot,
                            alpha=sh_alpha,
                            subpixel=True,
                        )
                        sr = renpy.render(sh_d, width, height, st, at)
                        sw, sh = sr.get_size()
                        rv.subpixel_blit(sr, (sx - sw * 0.5, sy - sh * 0.5))

            # Умное планирование следующей перерисовки
            if need_fast_redraw:
                renpy.redraw(self, 0)
            elif mode == "arrow" and shattered and not disable_gpu and in_bounds:
                renpy.redraw(self, 0.033)
            else:
                renpy.redraw(self, 0.08)

            return rv

    def _reset_gl_state_cache_on_display_start():
        """
        Обход бага Ren'Py 8.6.0 (issue #7531): после autoreload / Shift+R
        GLStateCache не сбрасывается при создании нового GL-контекста, из-за чего
        текстуры Frame 0 (включая default-курсор на _gl_test / _load_reload_game)
        загружаются через renpy.ftl пустыми и навсегда кэшируются невидимыми.
        Безопасный no-op на Ren'Py <8.6, SW-рендере и исправленных 8.6.1+.
        """
        draw = getattr(renpy.display, "draw", None)
        sc = getattr(draw, "state_cache", None) if draw is not None else None
        if sc is None:
            return
        try:
            new_ctx = getattr(sc, "new_context", None)
            if callable(new_ctx):
                new_ctx(bool(getattr(sc, "core_profile", False)))
            reset_fn = getattr(sc, "reset", None)
            if callable(reset_fn):
                reset_fn()
        except Exception:
            pass

    if (
        hasattr(config, "display_start_callbacks")
        and _reset_gl_state_cache_on_display_start not in config.display_start_callbacks
    ):
        config.display_start_callbacks.append(_reset_gl_state_cache_on_display_start)


define config.mouse_displayable = SemitoneCursorDisplayable()
