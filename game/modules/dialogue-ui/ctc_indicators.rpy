################################################################################
## Система индикаторов продолжения диалога (Click-To-Continue / CTC)
## Semitone Resonance — Единый фиксированный размер под высоту имени говорящего,
## автоматическая нормализация любых CTC и живые персональные анимации.
################################################################################

init -5 python:
    # GPU-шейдер живого сияющего ореола для Абсолютной Тишины (динамически вокруг ctc_neon.png)
    # Использует fragment_300 (строго ПОСЛЕ renpy.solid на 200 и ДО renpy.alpha на 500)
    renpy.register_shader("custom.ctc_silence_halo",
        glsl=300,
        variables="""
            uniform float u_time;
            uniform float u_halo_speed;
            uniform float u_halo_intensity;
            in vec2 a_tex_coord;
            out vec2 v_tex_coord;
        """,
        vertex_300="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_300="""
            vec2 p = v_tex_coord - vec2(0.5, 0.5);
            float r2 = p.x * p.x + p.y * p.y;
            float r = sqrt(r2 + 0.000001);

            float t = u_time * u_halo_speed;
            float breath = 0.5 + 0.5 * sin(t * 1.5708);
            float shimmer = 0.90 + 0.10 * sin(t * 3.6 + p.y * 9.0) * cos(t * 2.2 + p.x * 7.0);

            // Мягкое дыхание цианового ореола + ледяное ядро (плавное затухание в 0 до краёв квада)
            float spread = mix(15.5, 10.2, breath);
            float outer_glow = exp(-r2 * spread);
            float inner_glow = exp(-r2 * 30.0);
            float edge_fade = 1.0 - smoothstep(0.24, 0.48, r);

            float intensity = (outer_glow * 0.78 + inner_glow * 0.62) * edge_fade * shimmer * u_halo_intensity;
            float a = clamp(intensity, 0.0, 1.0);

            vec3 col_cyan = vec3(0.22, 0.72, 1.0);
            vec3 col_ice  = vec3(0.86, 0.97, 1.0);
            vec3 col = mix(col_cyan, col_ice, clamp(inner_glow * 0.85 + breath * 0.22, 0.0, 1.0));

            fragment_color = vec4(col * a, a);
        """
    )


init -1 python:
    _ctc_wrapper_cache = {}

    def get_ctc_target_size():
        """
        Вычисляет единый целевой размер CTC идеально под оптическую высоту имени говорящего:
          - Desktop (gui.name_text_size = 45) -> 34 px
          - Mobile small (gui.name_text_size = 54) -> 40 px
        """
        name_sz = getattr(gui, "name_text_size", 45) or 45
        return max(24, int(round(name_sz * 0.75)))

    class FixedSizeCTC(renpy.Displayable):
        """
        Автоматически масштабирует ЛЮБОЙ CTC (персонажный, базовый, ATL-анимацию,
        Dissolve, пульсацию масштаба, тряску или сторонний мод) к фиксированному
        целевому размеру без искажения пропорций и без подавления анимаций.
        """

        def __init__(self, child, target_size=34, max_width=None, **kwargs):
            super(FixedSizeCTC, self).__init__(**kwargs)
            self.child = renpy.easy.displayable(child)
            self.target_size = max(16, int(target_size))
            self.max_width = int(max_width if max_width is not None else round(self.target_size * 1.5))
            self._ref_w = 0.0
            self._ref_h = 0.0
            self._base_offset = None

        def render(self, width, height, st, at):
            cr = renpy.render(self.child, config.screen_width, config.screen_height, st, at)
            cw, ch = float(cr.width), float(cr.height)

            if cw <= 0.0 or ch <= 0.0:
                return renpy.Render(self.target_size, self.target_size)

            # Запоминаем максимальный базовый размер кадра:
            # — разноразмерные ассеты (24px, 34px, 40px, 64px, 256px) приводятся к target_size;
            # — пульсирующие анимации (например, zoom 1.0 -> 0.85 у Серафины) сохраняют
            #   живое сжатие и расширение, поскольку _ref не уменьшается при сжатии кадра.
            if cw > self._ref_w:
                self._ref_w = cw
            if ch > self._ref_h:
                self._ref_h = ch

            scale = min(self.target_size / self._ref_h, self.max_width / self._ref_w)
            slot_w = max(self.target_size, int(round(self._ref_w * scale)))
            slot_h = self.target_size

            # Сохраняем динамические смещения (тряску Нари, мягкий сдвиг стрелки),
            # но нейтрализуем статические отступы из старых/сторонних модовых CTC
            xo, yo = 0.0, 0.0
            try:
                placement = self.child.get_placement()
                if placement and len(placement) >= 6:
                    raw_xo = float(placement[4] or 0.0)
                    raw_yo = float(placement[5] or 0.0)
                    if self._base_offset is None:
                        self._base_offset = (raw_xo, raw_yo)
                    xo = (raw_xo - self._base_offset[0]) * scale
                    yo = (raw_yo - self._base_offset[1]) * scale
            except Exception:
                pass

            dw = cw * scale
            dh = ch * scale
            dx = (slot_w - dw) * 0.5 + xo
            dy = (slot_h - dh) * 0.5 + yo

            rv = renpy.Render(slot_w, slot_h)
            if scale > 0.0:
                inv_scale = 1.0 / scale
                rv.forward = renpy.display.matrix.Matrix2D(inv_scale, 0.0, 0.0, inv_scale)
                rv.reverse = renpy.display.matrix.Matrix2D(scale, 0.0, 0.0, scale)
                rv.subpixel_blit(cr, (dx, dy))
            return rv

        def visit(self):
            return [self.child]

    def get_fixed_size_ctc(child, target_size=None):
        """
        Возвращает кешированный FixedSizeCTC для текущего экземпляра CTC.
        Кеш предотвращает сброс анимации и _ref_w/_ref_h при перерисовках экрана
        (наведение на quick_menu, тултипы, dev-просмотрщик и т.п.).
        """
        if child is None:
            return None
        sz = get_ctc_target_size() if target_size is None else int(target_size)
        key = (id(child), sz)
        cached = _ctc_wrapper_cache.get(key)
        if cached is not None:
            return cached
        if len(_ctc_wrapper_cache) > 32:
            _ctc_wrapper_cache.clear()
        wrapped = FixedSizeCTC(child, target_size=sz)
        _ctc_wrapper_cache[key] = wrapped
        return wrapped

    # ==========================================================================
    # Контекстный резолвер стадий сердец Серафины и Нари (без правки глав .rpy)
    # Работает с сейвами, Rollback, Галереей (_in_replay), подглавами и Warp.
    # ==========================================================================
    _ctc_anchor_cache = {}
    _ctc_preview_cache = {}
    _dev_seraphina_ctc_override = None
    _dev_nari_ctc_override = None

    def _ctc_get_active_filename_line():
        """Возвращает (normalized_path, line_number) активной сюжетной строки."""
        try:
            fn, ln = renpy.get_filename_line()
        except Exception:
            fn, ln = "", 0
        norm_fn = str(fn or "").replace("\\", "/")
        if "game-scripts/" in norm_fn:
            return norm_fn, int(ln or 0)

        try:
            ctx = renpy.game.context()
            script = getattr(renpy.game, "script", None)
            if ctx is not None and script is not None:
                for node_name in reversed(list(ctx.return_stack)):
                    try:
                        node = script.lookup(node_name)
                    except Exception:
                        node = None
                    if node is not None:
                        nfn = str(getattr(node, "filename", "") or "").replace("\\", "/")
                        if "game-scripts/" in nfn:
                            return nfn, int(getattr(node, "linenumber", 0) or 0)
        except Exception:
            pass

        return norm_fn, int(ln or 0)

    def _ctc_resolve_deadwall_shatter_line():
        """
        Находит в AST строку сцены `scene 9cg-9_featured` в 11-deadwall.rpy
        (момент перед предсмертной репликой лже-Серафины «А-ах...?»).
        """
        if "deadwall_shatter" in _ctc_anchor_cache:
            return _ctc_anchor_cache["deadwall_shatter"]

        found_line = None
        try:
            script = getattr(renpy.game, "script", None)
            namemap = getattr(script, "namemap", None) if script is not None else None
            scene_cls = getattr(renpy.ast, "Scene", None)
            if namemap and scene_cls is not None:
                for node in namemap.values():
                    if not isinstance(node, scene_cls):
                        continue
                    nfn = str(getattr(node, "filename", "") or "").replace("\\", "/")
                    if not nfn.endswith("chapters/chapter4.5/11-deadwall.rpy"):
                        continue
                    imspec = getattr(node, "imspec", None)
                    if imspec and imspec[0] and imspec[0][0] == "9cg-9_featured":
                        nln = int(getattr(node, "linenumber", 0) or 0)
                        if nln > 0 and (found_line is None or nln < found_line):
                            found_line = nln
        except Exception:
            found_line = None

        result = found_line if found_line is not None else 670
        _ctc_anchor_cache["deadwall_shatter"] = result
        return result

    def _ctc_resolve_nari_breakdown_line():
        """
        Находит в AST строку начала срыва Нари в slice-of-life/1-nari.rpy
        (переход от тёплого целого сердца к надтреснутому).
        """
        if "nari_breakdown" in _ctc_anchor_cache:
            return _ctc_anchor_cache["nari_breakdown"]

        found_line = None
        try:
            script = getattr(renpy.game, "script", None)
            namemap = getattr(script, "namemap", None) if script is not None else None
            say_cls = getattr(renpy.ast, "Say", None)
            if namemap and say_cls is not None:
                for node in namemap.values():
                    if not isinstance(node, say_cls):
                        continue
                    nfn = str(getattr(node, "filename", "") or "").replace("\\", "/")
                    if not nfn.endswith("chapter4.5/slice-of-life/1-nari.rpy"):
                        continue
                    what_s = str(getattr(node, "what", "") or "")
                    if "бездарная" in what_s:
                        nln = int(getattr(node, "linenumber", 0) or 0)
                        if nln > 0 and (found_line is None or nln < found_line):
                            found_line = nln
        except Exception:
            found_line = None

        result = found_line if found_line is not None else 400
        _ctc_anchor_cache["nari_breakdown"] = result
        return result

    def resolve_seraphina_ctc_state():
        """
        Определяет текущую сюжетную стадию сердца Серафины:
          - 'intact'   : флешбэки (1-nari, 3-lily, 5-seraphina) и Глава 8 (школьный мир)
          - 'bandaged' : 6-ayame.rpy (настоящая Серафина в реабилитации — белый бинт)
          - 'crack1'   : Глава 4.0 Сад (5-garden.rpy) — нитевидная трещинка сверху
          - 'crack2'   : Глава 4.5 Концерт / фан-встреча / гримёрка (3-1..3-3)
          - 'crack3'   : Пентхаус (4-penthouse.rpy) и заложница (10-hostage.rpy)
          - 'crack4'   : 11-deadwall.rpy (финальный бой и разоблачение)
          - 'shatter'  : 11-deadwall.rpy (финальная реплика «А-ах...?» — разрыв + обесцвечивание)
        """
        if config.developer and _dev_seraphina_ctc_override:
            return _dev_seraphina_ctc_override

        fn, ln = _ctc_get_active_filename_line()
        in_replay = getattr(store, "_in_replay", None)

        # 1. Эпилог реабилитации с Аяме — нежный белый бинт поверх лёгкой трещины
        if fn.endswith("slice-of-life/6-ayame.rpy") or in_replay == "chapter4_5_ayame_rehab":
            return "bandaged"

        # 2. Флешбэки настоящей Серафины — чистое нетронутое сердце
        if (
            fn.endswith("slice-of-life/1-nari.rpy")
            or fn.endswith("slice-of-life/3-lily.rpy")
            or fn.endswith("slice-of-life/5-seraphina.rpy")
            or in_replay in (
                "chapter4_5_nari_flashback",
                "chapter4_5_lily_flashback",
                "chapter4_5_seraphina_flashback",
            )
        ):
            return "intact"

        # 3. Школьные дни (Глава 8) — чистое нетронутое сердце
        if "chapters/chapter8/" in fn:
            return "intact"

        # 4. Финал у глухой стены (11-deadwall.rpy)
        if fn.endswith("chapters/chapter4.5/11-deadwall.rpy"):
            if ln >= _ctc_resolve_deadwall_shatter_line():
                return "shatter"
            return "crack4"

        # 5. Пентхаус и заложница (стадия 3)
        if fn.endswith("slice-of-life/4-penthouse.rpy") or fn.endswith("chapters/chapter4.5/10-hostage.rpy"):
            return "crack3"

        # 6. Концерт, фан-встреча и встреча с Серафиной (стадия 2)
        if (
            fn.endswith("chapters/chapter4.5/3-1-concert.rpy")
            or fn.endswith("chapters/chapter4.5/3-2-fan-meeting.rpy")
            or fn.endswith("chapters/chapter4.5/3-3-seraphina-meeting.rpy")
            or "chapters/chapter4.5/" in fn
        ):
            return "crack2"

        # 7. Ботанический сад (стадия 1)
        if "chapters/chapter4.0/" in fn:
            return "crack1"

        return "intact"

    def resolve_nari_ctc_state():
        """
        Определяет текущую сюжетную стадию сердца Нари:
          - 'intact'  : тёплая часть 1-nari.rpy и начало Главы 8 (4-basketball, 5-infirmary)
          - 'cracked' : срыв в 1-nari.rpy, 3-lily.rpy, 5-seraphina.rpy, напряжённые сцены Гл. 8
          - 'shatter' : финальная мысль в 11-deadwall.rpy и кульминация 16-martyrdom-tide.rpy
        """
        if config.developer and _dev_nari_ctc_override:
            return _dev_nari_ctc_override

        fn, ln = _ctc_get_active_filename_line()

        # 1. Смерть в 11-deadwall.rpy и трагическая кульминация 16-martyrdom-tide.rpy
        if fn.endswith("chapters/chapter4.5/11-deadwall.rpy") or fn.endswith("chapters/chapter8/16-martyrdom-tide.rpy"):
            return "shatter"

        # 2. Флешбэк 1-nari.rpy: тёплое целое до срыва, надтреснутое после срыва
        if fn.endswith("slice-of-life/1-nari.rpy"):
            if ln >= _ctc_resolve_nari_breakdown_line():
                return "cracked"
            return "intact"

        # 3. Зависть и надлом во флешбэках 3-lily и 5-seraphina
        if fn.endswith("slice-of-life/3-lily.rpy") or fn.endswith("slice-of-life/5-seraphina.rpy"):
            return "cracked"

        # 4. Глава 8 («Школьные дни»): спокойное начало -> нарастающее напряжение
        if fn.endswith("chapters/chapter8/4-basketball.rpy") or fn.endswith("chapters/chapter8/5-infirmary.rpy"):
            return "intact"
        if "chapters/chapter8/" in fn:
            return "cracked"

        return "intact"

    def resolve_seraphina_ctc_image():
        return "ctc_seraphina_" + resolve_seraphina_ctc_state()

    def resolve_nari_ctc_image():
        return "ctc_nari_" + resolve_nari_ctc_state()

    def _ctc_get_preview_displayable(img_name, target_size, gen=0):
        """
        Создаёт кешированный FixedSizeCTC для dev-экрана предпросмотра сердец.
        Изменение `gen` мгновенно перезапускает одноразовую анимацию разрыва с t=0.
        """
        key = (img_name, int(target_size), int(gen))
        cached = _ctc_preview_cache.get(key)
        if cached is not None:
            return cached
        if len(_ctc_preview_cache) > 48:
            _ctc_preview_cache.clear()
        raw = renpy.easy.displayable(img_name)
        if raw._duplicatable:
            raw = raw._duplicate(None)
            raw._unique()
        wrapped = FixedSizeCTC(raw, target_size=int(target_size))
        _ctc_preview_cache[key] = wrapped
        return wrapped

    def _ctc_clear_preview_cache():
        _ctc_preview_cache.clear()

    def _ctc_silence_aura_dynamic(st, at):
        """Выбирает живой GPU-ореол либо статичный мягкий фолбэк при отключённых GPU-анимациях."""
        if getattr(persistent, "disable_gpu_animations", False):
            return At(Solid("#ffffff", xysize=(68, 68)), _ctc_silence_halo_static_tf), None
        return At(Solid("#ffffff", xysize=(68, 68)), _ctc_silence_halo_tf), None


# ==============================================================================
# Вспомогательные трансформы для динамического ореола Абсолютной Тишины
# ==============================================================================

transform _ctc_silence_halo_tf:
    mesh True
    shader "custom.ctc_silence_halo"
    blend "add"
    u_halo_speed 1.0
    u_halo_intensity 0.95
    align (0.5, 0.5)
    pause 0
    repeat

transform _ctc_silence_halo_static_tf:
    mesh True
    shader "custom.ctc_silence_halo"
    blend "add"
    u_halo_speed 0.0
    u_halo_intensity 0.85
    align (0.5, 0.5)

transform _ctc_silence_flame_bloom_tf:
    subpixel True
    align (0.5, 0.5)
    blend "add"
    blur 5.0
    zoom 1.10
    alpha 0.40
    block:
        ease 1.4 zoom 1.26 alpha 0.78
        ease 1.4 zoom 1.08 alpha 0.34
        repeat

transform _ctc_silence_flame_core_tf:
    subpixel True
    align (0.5, 0.5)
    matrixcolor BrightnessMatrix(0.08)
    block:
        ease 1.4 matrixcolor BrightnessMatrix(0.22)
        ease 1.4 matrixcolor BrightnessMatrix(0.06)
        repeat


# ==============================================================================
# Индикаторы CTC (без старых отступов под nestled — размер и позиция автоматические)
# ==============================================================================

# Базовый CTC в стиле сумеречно-стеклянного курсора (мягкое дыхание + лёгкий жест вправо)
image ctc_blink:
    subpixel True
    "images/ctc/ctc_general.png"
    alpha 0.0
    xoffset 0
    easeout_quad 0.22 alpha 1.0

    block:
        parallel:
            ease 0.72 alpha 0.42
            ease 0.72 alpha 1.0
        parallel:
            ease 0.72 xoffset 4
            ease 0.72 xoffset 0
        repeat

# Неон — синее пламя (плавное появление)
image ctc_neon:
    subpixel True
    "images/ctc/ctc_neon.png"
    alpha 0.0
    linear 2.0
    linear 0.25 alpha 1.0

# Абсолютная Тишина — ctc_neon.png + динамический живой GPU-ореол и сияние пламени
image ctc_silence:
    subpixel True
    Fixed(
        DynamicDisplayable(_ctc_silence_aura_dynamic),
        At("images/ctc/ctc_neon.png", _ctc_silence_flame_bloom_tf),
        At("images/ctc/ctc_neon.png", _ctc_silence_flame_core_tf),
        xysize=(34, 34),
    )
    alpha 0.0
    block:
        easein_quint 2.0 alpha 1.0
        easeout_quint 2.0 alpha 0.12
        repeat

# Селестия — скрипичный ключ
image ctc_celeste:
    subpixel True
    "images/ctc/ctc_celeste.png"
    alpha 0.0
    linear 0.5
    linear 0.25 alpha 1.0

# ==============================================================================
# Вспомогательные трансформы финального разрыва по швам (Серафина / Нари)
# ==============================================================================

transform _ctc_heart_half_l_tf:
    subpixel True
    align (0.5, 0.5)
    xoffset 0
    yoffset 0
    rotate 0.0
    alpha 1.0
    matrixcolor SaturationMatrix(1.0) * BrightnessMatrix(0.0)

    # Фаза 1 (0.00..0.40s): сердце трещит по швам (напряжённая дрожь)
    linear 0.05 xoffset -2
    linear 0.05 xoffset 1
    linear 0.05 xoffset -3
    linear 0.05 xoffset 1
    linear 0.05 xoffset -3
    linear 0.05 xoffset 0
    linear 0.05 xoffset -4
    linear 0.05 xoffset -1

    # Фаза 2 + 3: разрыв влево-вниз с наклоном + вытекание цвета в блеклый пепельно-серый
    parallel:
        easeout_cubic 0.72 xoffset -10 yoffset 3 rotate -14.0
    parallel:
        linear 1.05 matrixcolor SaturationMatrix(0.05) * BrightnessMatrix(-0.10) alpha 0.72

transform _ctc_heart_half_r_tf:
    subpixel True
    align (0.5, 0.5)
    xoffset 0
    yoffset 0
    rotate 0.0
    alpha 1.0
    matrixcolor SaturationMatrix(1.0) * BrightnessMatrix(0.0)

    # Фаза 1 (0.00..0.40s): дрожь в противофазе
    linear 0.05 xoffset 2
    linear 0.05 xoffset -1
    linear 0.05 xoffset 3
    linear 0.05 xoffset -1
    linear 0.05 xoffset 3
    linear 0.05 xoffset 0
    linear 0.05 xoffset 4
    linear 0.05 xoffset 1

    # Фаза 2 + 3: разрыв вправо-вниз с наклоном + вытекание цвета в блеклый пепельно-серый
    parallel:
        easeout_cubic 0.72 xoffset 10 yoffset 3 rotate 14.0
    parallel:
        linear 1.05 matrixcolor SaturationMatrix(0.05) * BrightnessMatrix(-0.10) alpha 0.72

transform _ctc_heart_seam_flash_tf:
    subpixel True
    align (0.5, 0.5)
    blend "add"
    alpha 0.0
    easeout_quad 0.14 alpha 0.92
    linear 0.18 alpha 0.55
    easein_quad 0.10 alpha 1.0
    easeout_quad 0.42 alpha 0.0


# ==============================================================================
# Серафина — светлое жемчужно-розовое стекло (7 сюжетных состояний)
# ==============================================================================

# 0. Флешбэки / Глава 8: чистое целое сердце, спокойный тёплый пульс
image ctc_seraphina_intact:
    subpixel True
    "images/ctc/ctc_seraphina.png"
    zoom 1.0

    block:
        easein_quint 0.95 zoom 0.90
        easeout_quint 0.48 zoom 1.0
        easein_quint 0.24 zoom 0.91
        easeout_quint 0.50 zoom 1.0
        repeat

# Базовый алиас для обратной совместимости
image ctc_seraphina = "ctc_seraphina_intact"

# 1. Глава 4.0 Сад: крошечная нитевидная трещинка сверху, ровный пульс
image ctc_seraphina_crack1:
    subpixel True
    "images/ctc/ctc_seraphina_crack1.png"
    zoom 1.0

    block:
        easein_quint 0.92 zoom 0.88
        easeout_quint 0.46 zoom 1.0
        easein_quint 0.24 zoom 0.89
        easeout_quint 0.48 zoom 1.0
        repeat

# 2. Глава 4.5 Концерт / фан-встреча / гримёрка: трещина до 1/3 с ответвлением
image ctc_seraphina_crack2:
    subpixel True
    "images/ctc/ctc_seraphina_crack2.png"
    zoom 1.0

    block:
        easein_quint 0.84 zoom 0.86
        easeout_quint 0.42 zoom 1.0
        easein_quint 0.22 zoom 0.87
        easeout_quint 0.44 zoom 1.0
        repeat

# 3. Пентхаус / заложница: глубокий разлом до 2/3, учащённый напряжённый пульс
image ctc_seraphina_crack3:
    subpixel True
    "images/ctc/ctc_seraphina_crack3.png"
    zoom 1.0

    block:
        easein_quint 0.70 zoom 0.84
        easeout_quint 0.34 zoom 1.0
        easein_quint 0.20 zoom 0.85
        easeout_quint 0.38 zoom 1.0
        repeat

# 4. 11-deadwall.rpy (бой и разоблачение): критический раскол почти пополам,
#    сбитый тревожный пульс + редкая судорожная дрожь
image ctc_seraphina_crack4:
    subpixel True
    "images/ctc/ctc_seraphina_crack4.png"
    zoom 1.0
    xoffset 0

    block:
        easein_quint 0.55 zoom 0.82
        easeout_quint 0.26 zoom 1.0
        easein_quint 0.16 zoom 0.83
        easeout_quint 0.24 zoom 1.0
        linear 0.04 xoffset 2
        linear 0.04 xoffset -2
        linear 0.04 xoffset 0
        pause 0.22
        repeat

# 5. 6-ayame.rpy (настоящая Серафина в реабилитации):
#    слегка треснутое, нежно перевязанное белым бинтом — спокойный тёплый пульс
image ctc_seraphina_bandaged:
    subpixel True
    "images/ctc/ctc_seraphina_bandaged.png"
    zoom 1.0

    block:
        ease 1.10 zoom 0.93
        ease 0.95 zoom 1.0
        pause 0.18
        repeat

# 6. Финал гибели лже-Серафины (11-deadwall.rpy, «А-ах...?»):
#    трещит по швам -> разрывается на две половинки -> теряет цвет в пепельно-серый
image ctc_seraphina_shatter:
    subpixel True
    Fixed(
        At("images/ctc/ctc_seraphina_half_l.png", _ctc_heart_half_l_tf),
        At("images/ctc/ctc_seraphina_half_r.png", _ctc_heart_half_r_tf),
        At("images/ctc/ctc_heart_seam_glow.png", _ctc_heart_seam_flash_tf),
        xysize=(64, 64),
    )


# ==============================================================================
# Нари — более тёмное аметистово-розовое стекло (3 сюжетных состояния)
# ==============================================================================

# 0. Тёплые воспоминания (1-nari до срыва) и спокойное начало Главы 8: целое сердце
image ctc_nari_intact:
    subpixel True
    "images/ctc/ctc_nari.png"
    zoom 1.0

    block:
        easein_quint 0.98 zoom 0.91
        easeout_quint 0.48 zoom 1.0
        easein_quint 0.25 zoom 0.92
        easeout_quint 0.50 zoom 1.0
        repeat

# Базовый алиас для обратной совместимости
image ctc_nari = "ctc_nari_intact"

# 1. Зависть, надлом и тревога (1-nari после срыва, 3-lily, 5-seraphina, Глава 8):
#    надтреснутое сверху тёмное сердце с пульсом и нервной микро-дрожью
image ctc_nari_cracked:
    subpixel True
    "images/ctc/ctc_nari_cracked.png"
    zoom 1.0
    xoffset 0

    block:
        easein_quint 0.78 zoom 0.87
        easeout_quint 0.38 zoom 1.0
        easein_quint 0.20 zoom 0.88
        easeout_quint 0.36 zoom 1.0
        linear 0.04 xoffset 2
        linear 0.04 xoffset -2
        linear 0.04 xoffset 0
        pause 0.30
        repeat

# 2. Финал гибели (11-deadwall.rpy и chapter8/16-martyrdom-tide.rpy):
#    трещит по швам -> разрывается на две половинки -> теряет цвет в пепельно-серый
image ctc_nari_shatter:
    subpixel True
    Fixed(
        At("images/ctc/ctc_nari_half_l.png", _ctc_heart_half_l_tf),
        At("images/ctc/ctc_nari_half_r.png", _ctc_heart_half_r_tf),
        At("images/ctc/ctc_heart_seam_glow.png", _ctc_heart_seam_flash_tf),
        xysize=(64, 64),
    )

# Оганессон — плавная смена трёх фаз лотоса
image ctc_oganesson:
    subpixel True
    alpha 0.0
    "images/ctc/ctc_oganesson_1.png"
    linear 0.4 alpha 1.0

    block:
        "images/ctc/ctc_oganesson_1.png" with Dissolve(2.0)
        pause(1.85)

        "images/ctc/ctc_oganesson_2.png" with Dissolve(1.5)
        pause(1.45)

        "images/ctc/ctc_oganesson_3.png" with Dissolve(0.4)
        pause(2.0)

        "images/ctc/ctc_oganesson_2.png" with Dissolve(0.4)
        pause(0.35)

        repeat

# Акане (Мама) — цветение лепестка из белого в голубой
image ctc_akane:
    subpixel True
    alpha 0.0
    "images/ctc/ctc_akane_1.png"
    linear 0.4 alpha 1.0
    pause(1.0)

    "images/ctc/ctc_akane_2.png" with Dissolve(3.0)

# Гелий — волна с плавным мерцанием
image ctc_helium:
    subpixel True
    "images/ctc/ctc_helium.png"
    block:
        linear 0.75 alpha 1.0
        linear 0.75 alpha 0.0
        repeat
