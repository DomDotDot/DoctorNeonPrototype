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
        (наведение на quick_menu, тултипы и т.п.).
        """
        if child is None:
            return None
        sz = get_ctc_target_size() if target_size is None else int(target_size)
        key = (id(child), sz)
        cached = _ctc_wrapper_cache.get(key)
        if cached is not None:
            return cached
        _ctc_wrapper_cache.clear()
        wrapped = FixedSizeCTC(child, target_size=sz)
        _ctc_wrapper_cache[key] = wrapped
        return wrapped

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

# Серафина — пульсирующее белое сердце (явный старт с zoom 1.0 для точной фиксации _ref)
image ctc_seraphina:
    subpixel True
    "images/ctc/ctc_seraphina.png"
    zoom 1.0

    block:
        easein_quint 1.0 zoom 0.85
        easeout_quint 0.5 zoom 1.0
        easein_quint 0.25 zoom 0.85
        easeout_quint 0.5 zoom 1.0
        repeat

# Нари — сердце с тряской вокруг центра и расколом вдребезги
image ctc_nari:
    subpixel True
    "images/ctc/ctc_nari.png"
    xoffset 0

    # Анимация "Вдребезги" (тряска вокруг центра слота)
    linear 0.05 xoffset 4
    linear 0.05 xoffset -4
    linear 0.05 xoffset 4
    linear 0.05 xoffset -4
    linear 0.05 xoffset 0

    # Разбитое сердце
    "images/ctc/ctc_nari_broken.png"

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
