################################################################################
## GPU-переход: Диагональная ромбовидная сетка (Diamond Grid Diagonal Wipe)
## Semitone Resonance — Единый переход при входе в игру и загрузке сохранений
##
## Маска перехода:
##   - Белый (old_mask = 1.0) -> уходящая предыдущая сцена (tex0 / old_widget)
##   - Чёрный (old_mask = 0.0) -> новая сцена (tex1 / new_widget)
##   - Диагональная волна сверху-слева -> вправо-вниз с чёткими швами 45°,
##     лёгким сжатием ромбов и плавным затуханием прозрачности по каждой ячейке.
################################################################################

init -10 python:
    renpy.register_shader("custom.diamond_wipe",
        glsl=100,
        variables="""
            uniform float u_lod_bias;
            uniform sampler2D tex0;
            uniform sampler2D tex1;
            uniform float u_dw_progress;
            uniform float u_dw_aspect;
            uniform float u_dw_cols;
            uniform float u_dw_reverse;
            attribute vec2 a_tex_coord;
            varying vec2 v_tex_coord;
        """,
        vertex_200="""
            v_tex_coord = a_tex_coord;
        """,
        fragment_200="""
            vec2 uv = v_tex_coord.xy;
            vec4 old_scene = texture2D(tex0, uv, u_lod_bias);
            vec4 new_scene = texture2D(tex1, uv, u_lod_bias);

            if (u_dw_progress <= 0.0005) {
                gl_FragColor = old_scene;
            } else if (u_dw_progress >= 0.9995) {
                gl_FragColor = new_scene;
            } else {
                float aspect = max(u_dw_aspect, 0.001);
                vec2 p = vec2(uv.x * aspect, uv.y);

                // Поворот координат на 45° для идеальных равносторонних ромбов
                // Масштаб: ровно u_dw_cols ромбов по горизонтали экрана
                float k = u_dw_cols / aspect;
                vec2 rot_p = vec2(p.x + p.y, p.y - p.x) * k;

                vec2 cell_id = floor(rot_p);
                vec2 cell_center_rot = cell_id + vec2(0.5, 0.5);
                vec2 local = fract(rot_p) - vec2(0.5, 0.5);

                // Восстанавливаем нормализованную позицию центра ромба на экране,
                // чтобы вся ячейка имела цельный ровный тон (как на референсе)
                vec2 unrot = cell_center_rot / max(k, 0.0001);
                vec2 cell_p = vec2(0.5 * (unrot.x - unrot.y), 0.5 * (unrot.x + unrot.y));
                vec2 cell_uv = vec2(cell_p.x / aspect, cell_p.y);

                // Диагональная ось строго под 45° в экранных координатах (идеально в такт сетке ромбов):
                // сверху-слева (0.0) -> вправо-вниз (1.0)
                float diag = clamp((cell_p.x + cell_p.y) / (aspect + 1.0), -0.04, 1.04);
                if (u_dw_reverse > 0.5) {
                    diag = 1.0 - diag;
                }

                // Ширина активной полосы (6-7 выразительных ступеней ромбов одновременно)
                float band = 0.48;
                float wave_pos = mix(-0.05, 1.05 + band, u_dw_progress);
                float cell_t = clamp((wave_pos - diag) / band, 0.0, 1.0);

                // 1. Раскрытие чётких швов (0.0 -> 0.18) и мягкое сжатие ромба к центру
                // При cell_t == 0.0 half_size = 0.522 > 0.5 + aa => швов нет вообще (100% old_scene)
                float seam_open = smoothstep(0.0, 0.18, cell_t);
                float shrink_t = smoothstep(0.14, 1.0, cell_t);
                float half_size = mix(0.522, 0.442, seam_open) - shrink_t * 0.175;

                // Антиалиасинг кромок ромба (~1.5px в пространстве ячейки)
                float aa = 0.018;
                float dist_sq = max(abs(local.x), abs(local.y));
                float shape = 1.0 - smoothstep(half_size - aa, half_size + aa, dist_sq);

                // 2. Плавное затухание прозрачности ячейки от 1.0 (белый) к 0.0 (чёрный)
                float tile_alpha = 1.0 - smoothstep(0.05, 0.96, cell_t);

                float old_mask = clamp(shape * tile_alpha, 0.0, 1.0);
                gl_FragColor = mix(new_scene, old_scene, old_mask);
            }
        """
    )


init -5 python:
    class DiamondWipeTransition(renpy.display.transition.Transition):
        """
        Процедурный GPU-переход диагональной сеткой ромбов (сверху-слева -> вправо-вниз).
        Белая маска (alpha 1) = уходящая сцена, чёрная (alpha 0) = следующая сцена.
        При отключённых GPU-анимациях мягко откатывается на встроенный renpy.dissolve.
        """
        def __init__(self, time=0.85, cols=13.0, reverse=False, old_widget=None, new_widget=None, **properties):
            super(DiamondWipeTransition, self).__init__(time, **properties)
            self.time = float(time)
            self.cols = float(cols)
            self.reverse = bool(reverse)
            self.old_widget = old_widget
            self.new_widget = new_widget
            self.events = False

        def render(self, width, height, st, at):
            if st >= self.time:
                self.events = True
                if self.new_widget is not None:
                    return renpy.display.render.render(self.new_widget, width, height, st, at)
                return renpy.display.render.Render(width, height)

            old_w = self.old_widget or renpy.display.layout.Null()
            new_w = self.new_widget or renpy.display.layout.Null()

            bottom = renpy.display.render.render(old_w, width, height, st, at)
            top = renpy.display.render.render(new_w, width, height, st, at)

            w = max(bottom.width, top.width, width)
            h = max(bottom.height, top.height, height)

            raw_p = min(1.0, max(0.0, st / max(self.time, 0.001)))
            # Лёгкое кинематографичное сглаживание хода волны (без вялого старта)
            smooth_p = raw_p * raw_p * (3.0 - 2.0 * raw_p)
            complete = 0.55 * smooth_p + 0.45 * raw_p

            rv = renpy.display.render.Render(w, h)
            rv.mesh = True

            # Фолбэк при выключенных GPU-анимациях в настройках
            if getattr(persistent, "disable_gpu_animations", False):
                rv.add_shader("renpy.dissolve")
                rv.add_uniform("u_renpy_dissolve", complete)
                rv.blit(bottom, (0, 0), focus=False, main=False)
                rv.blit(top, (0, 0), focus=True, main=True)
                renpy.display.render.redraw(self, 0)
                return rv

            rv.add_shader("custom.diamond_wipe")
            rv.add_uniform("u_dw_progress", complete)
            rv.add_uniform("u_dw_aspect", float(w) / max(float(h), 1.0))
            rv.add_uniform("u_dw_cols", self.cols)
            rv.add_uniform("u_dw_reverse", 1.0 if self.reverse else 0.0)

            # tex0 = bottom (old_scene, alpha 1), tex1 = top (new_scene, alpha 0)
            rv.blit(bottom, (0, 0), focus=False, main=False)
            rv.blit(top, (0, 0), focus=True, main=True)

            renpy.display.render.redraw(self, 0)
            return rv

    # Фабрика каррирования и переиспользуемые пресеты для скриптов (`with diamond_wipe`)
    DiamondWipe = renpy.curry(DiamondWipeTransition)

    diamond_wipe = DiamondWipe(0.85)
    diamond_wipe_fast = DiamondWipe(0.55)
    diamond_wipe_slow = DiamondWipe(1.25)

    @renpy.pure
    class DiamondStart(Start):
        """
        Запуск новой игры или главы из главного меню / выбора глав с ромбовидным переходом.
        Уважает настройку «Пропуск переходов» (always=False).
        """
        def __init__(self, label="start", transition=None):
            super(DiamondStart, self).__init__(label=label)
            self.transition = transition

        def __call__(self):
            trans = self.transition if self.transition is not None else diamond_wipe
            if trans is not None:
                renpy.transition(trans, always=False, force=True, priority=2)
            super(DiamondStart, self).__call__()
