################################################################################
## Базовые позиционные экранные трансформации персонажей и переходы
################################################################################

init -1 python:
    class _SafeTransition(renpy.store.object):
        """Обёртка перехода: динамически заменяет резкий переход мягким при включённой опции доступности."""
        def __init__(self, persistent_flag, normal_trans, safe_trans):
            self.persistent_flag = persistent_flag
            self.normal_trans = normal_trans
            self.safe_trans = safe_trans

        def __call__(self, old_widget=None, new_widget=None, **kwargs):
            use_safe = bool(getattr(persistent, self.persistent_flag, False))
            target = self.safe_trans if use_safe else self.normal_trans
            return target(old_widget=old_widget, new_widget=new_widget, **kwargs)

    def _shake_guard_cb(trans, st, at):
        if getattr(persistent, "reduce_screen_shake", False):
            trans.xoffset = 0
            trans.yoffset = 0
            trans.rotate = 0.0
            return 0.0
        return 0.25

    def _shake_guard_turbulence_cb(trans, st, at):
        if getattr(persistent, "reduce_screen_shake", False):
            trans.xoffset = 0
            trans.yoffset = 0
            trans.rotate = 0.0
            trans.zoom = 1.06
            return 0.0
        return 0.25

    def _shake_guard_once_cb(trans, st, at):
        if getattr(persistent, "reduce_screen_shake", False):
            trans.xoffset = 0
            trans.yoffset = 0
            trans.rotate = 0.0
            trans.zoom = 1.06
            return 0.0 if st < 2.2 else None
        return 0.25 if st < 2.2 else None

    def _ghost_guard_cb(trans, st, at):
        if getattr(persistent, "reduce_screen_shake", False):
            trans.alpha = 0.0
            trans.xoffset = 0
            trans.yoffset = 0
            trans.zoom = 1.0
            return 0.0
        return 0.25

    def _flash_guard_cb(trans, st, at):
        if getattr(persistent, "reduce_flashes", False):
            trans.alpha = 1.0
            trans.xzoom = 1.0
            trans.yzoom = 1.0
            trans.xoffset = 0
            trans.yoffset = 0
            return 0.0
        return 0.25

    def _brightness_guard_cb(trans, st, at):
        if getattr(persistent, "reduce_flashes", False):
            trans.matrixcolor = IdentityMatrix()
            return 0.0
        return 0.25

    def _sway_and_flicker_guard_cb(trans, st, at):
        active = False
        if getattr(persistent, "reduce_screen_shake", False):
            trans.xoffset = 0
            trans.yoffset = 0
            active = True
        if getattr(persistent, "reduce_flashes", False):
            trans.alpha = 1.0
            active = True
        return 0.0 if active else 0.25

define flash = _SafeTransition(
    "reduce_flashes",
    Fade(0.5, 0, 0.5, color="#FFFFFF"),
    Fade(0.22, 0.0, 0.22, color="#0a1224")
)

define vpunch = _SafeTransition(
    "reduce_screen_shake",
    Move((0, 10), (0, -10), .10, bounce=True, repeat=True, delay=.275),
    Pause(0.0)
)

define hpunch = _SafeTransition(
    "reduce_screen_shake",
    Move((15, 0), (-15, 0), .10, bounce=True, repeat=True, delay=.275),
    Pause(0.0)
)

init:
    transform flip:
        xzoom -1.0
        yalign 1.0

    transform restore_flip:
        xzoom 1.0
        yalign 1.0

    transform midright:
        xalign 0.75
        yalign 1.0

    transform midleft:
        xalign 0.25
        yalign 1.0

    transform enter_from_left(target_pos):
        xalign -1.0
        yalign 1.0
        linear 0.7

    transform enter_from_right(target_pos):
        xalign -1.0
        yalign 1.0
        linear 0.25

image white = "#FFFFFF"

################################################################################
## Кинематографичные эффекты движения, камеры и покачивания сцены
################################################################################

# Эффект легкого покачивания
transform dizzy_sway:
    anchor (0.125, 0.125)
    subpixel True

    parallel:
        ease 3.0 xoffset 15
        ease 3.0 xoffset -15
        repeat
    parallel:
        ease 4.0 yoffset 10
        ease 4.0 yoffset -10
        repeat
    parallel:
        function _shake_guard_cb

# Эффект легкого покачивания (16:9 версия)
transform dizzy_sway169:
    xalign 0.5 yalign 0.5
    zoom 1.03125
    subpixel True

    parallel:
        ease 3.0 xoffset 15
        ease 3.0 xoffset -15
        repeat
    parallel:
        ease 4.0 yoffset 10
        ease 4.0 yoffset -10
        repeat
    parallel:
        function _shake_guard_cb


# Эффект покачивания (призрак)
transform dizzy_ghost_anim_light:
    anchor (0.125, 0.125)
    alpha 0.0

    parallel:
        # Блок движения (вправо-вниз, потом влево-вверх)
        block:
            parallel:
                ease 1.0 alpha 0.4
                ease 1.0 alpha 0.0
            parallel:
                ease 2.0 xoffset 20 yoffset 10

            xoffset 0 yoffset 0

            parallel:
                ease 1.0 alpha 0.4
                ease 1.0 alpha 0.0
            parallel:
                ease 2.0 xoffset -20 yoffset -10

            xoffset 0 yoffset 0
            repeat
    parallel:
        function _ghost_guard_cb

# Эффект покачивания (призрак) (16:9 версия)
transform dizzy_ghost_anim_light169:
    anchor (0,0)
    alpha 0.0

    parallel:
        block:
            parallel:
                ease 1.0 alpha 0.4
                ease 1.0 alpha 0.0
            parallel:
                ease 2.0 xoffset 20 yoffset 10

            xoffset 0 yoffset 0

            parallel:
                ease 1.0 alpha 0.4
                ease 1.0 alpha 0.0
            parallel:
                ease 2.0 xoffset -20 yoffset -10

            xoffset 0 yoffset 0
            repeat
    parallel:
        function _ghost_guard_cb

# 2. Эффект двоения в глазах
transform dizzy_ghost_anim:
    alpha 0.0 xoffset 0 yoffset 0 zoom 1.0

    parallel:
        ease 1.5 alpha 0.4
        ease 1.5 alpha 0.0
        repeat
    parallel:
        ease 3.0 xoffset 40 yoffset 20 zoom 1.05
        xoffset 0 yoffset 0 zoom 1.0
        repeat
    parallel:
        function _ghost_guard_cb


# Трансформация искажения (Жар)
transform heat_haze:
    # Медленное волнообразное движение
    parallel:
        easein_quint 2 blur 5
        easein_quint 2 blur 1
        repeat

# Эффект ходьбы (Зум в центр)
transform walking_zoom(time_duration):
    align (0.5, 0.5) 
    zoom 1.0

    easein time_duration zoom 1.4

# Эффект страшного мигания с блюром
transform blur_flicker:

    blur 15.0
    align (0.5, 0.5)

    parallel:
        block:
            choice:
                # Вариант 1: Горит нормально
                alpha 1.0
                pause 0.1
            choice:
                # Вариант 2: Слегка тускнеет
                alpha 0.6
                pause 0.05
            choice:
                # Вариант 3: Полная темнота (лампа погасла)
                alpha 0.0
                pause 0.1
                alpha 1.0
            choice:
                # Вариант 4: Быстрый стробоскоп
                alpha 0.2
                pause 0.05
                alpha 1.0
                pause 0.05

            repeat
    parallel:
        function _flash_guard_cb

# Эффект глитча (треск изображения)
transform glitch_effect:
    parallel:
        block:
            # Случайная пауза перед каждым глитчем
            choice:
                pause 2.0
            choice:
                pause 3.5
            choice:
                pause 5.0

            # Сам эффект искажения (смещение + изменение масштаба и прозрачности)
            parallel:
                choice:
                    alpha 0.5
                    pause 0.04
                    alpha 0.8
                    pause 0.04
                    alpha 1.0
                choice:
                    # Без изменения прозрачности
                    pause 0.08
            parallel:
                xzoom 1.03 yzoom 0.97
                pause 0.04
                xzoom 0.97 yzoom 1.03
                pause 0.04
                xzoom 1.0 yzoom 1.0
            parallel:
                xoffset 15 yoffset -10
                pause 0.04
                xoffset -15 yoffset 10
                pause 0.04
                xoffset 0 yoffset 0

            repeat
    parallel:
        function _flash_guard_cb

# Эффект Параллакса (от мыши):
# speed=0.0 — мгновенный 1:1 отклик без задержки и статтеров
# speed=1.0 — плавная кинематографичная инерция (доводка)
transform scene_parallax(amount=20, speed=0.0):
    align (0.5, 0.5)
    subpixel True
    zoom (1.0 + max(0.06, abs(amount) * 0.0012))
    function mouse_parallax_func(amount, speed)

# Чистый аппаратный GPU-шейдер параллакса (сдвигает UV в видеопамяти)
# Без смещения матриц дисплейбла, без пересчетов лейаута
transform gpu_parallax(amount=40, speed=0.0):
    shader "custom.parallax"
    u_parallax_zoom (1.0 - min(0.2, max(0.05, abs(amount) * 0.0015)))
    u_parallax (0.0, 0.0)
    function gpu_parallax_func(amount, speed)


# Комбинированный эффект: Покачивание (dizzy_sway) + Мигание (blur_flicker)
# Чтобы применить оба сразу, можно использовать в скрипте:
# show image "name" at dizzy_sway, blur_flicker
# Или использовать этот готовый пресет:
transform sway_and_flicker:
    # Копируем свойства blur_flicker
    blur 15.0 
    align (0.5, 0.5)
    
    # Копируем свойства dizzy_sway
    subpixel True
    
    parallel:
        ease 3.0 xoffset 15
        ease 3.0 xoffset -15
        repeat
    parallel:
        ease 4.0 yoffset 10
        ease 4.0 yoffset -10
        repeat
    parallel:
        block:
            choice:
                alpha 1.0
                pause 0.1
            choice:
                alpha 0.6
                pause 0.05
            choice:
                alpha 0.0
                pause 0.1
                alpha 1.0
            choice:
                alpha 0.2
                pause 0.05
                alpha 1.0
                pause 0.05
            repeat
    parallel:
        function _sway_and_flicker_guard_cb


# Эффект турбулентности / порывов воздуха
# Непрерывный эффект для сцен разгерметизации, открытого космоса, сильного ветра или бури.
# Мягкие сглаженные кривые (easein/easeout) создают ощущение массы воздуха и аэродинамики,
# без резкого дребезга и рывков.
transform turbulence:
    align (0.5, 0.5)
    subpixel True
    zoom 1.06

    # Горизонтальные порывы ветра (неравномерные накаты и спады)
    parallel:
        easein 0.7 xoffset 28
        easeout 0.5 xoffset 10
        easein 0.4 xoffset 36
        easeout 0.9 xoffset -8
        easein 0.6 xoffset -24
        easeout 0.7 xoffset 6
        ease 0.9 xoffset 0
        repeat

    # Вертикальные потоки и провалы воздуха (аэродинамическая нестабильность)
    parallel:
        easein 0.8 yoffset -18
        easeout 0.6 yoffset -6
        easein 0.5 yoffset -26
        easeout 1.0 yoffset 14
        ease 0.8 yoffset -4
        easeout 0.7 yoffset 0
        repeat

    # Легкий аэродинамический крен от ветра (roll / наклон)
    parallel:
        easein 0.9 rotate 1.2
        easeout 0.7 rotate -0.6
        easein 0.6 rotate 1.5
        easeout 1.1 rotate -1.0
        ease 0.9 rotate 0.0
        repeat

    # Пульсация воздушного давления (наплыв и откат зума)
    parallel:
        easein 1.1 zoom 1.08
        easeout 0.8 zoom 1.055
        easein 0.6 zoom 1.085
        easeout 1.2 zoom 1.06
        repeat
    parallel:
        function _shake_guard_turbulence_cb

# Синоним для соблюдения единого стиля именования 16:9 (по аналогии с dizzy_sway169)
transform turbulence169:
    turbulence

# Одиночный порыв воздуха (плавный наплыв потока с последующим возвратом в исходное положение)
# Подходит для разового броска взрывной волны или внезапного воздушного удара
transform air_gust:
    align (0.5, 0.5)
    subpixel True
    zoom 1.06

    parallel:
        easein_cubic 0.45 xoffset 38
        easeout 0.35 xoffset 16
        easein 0.25 xoffset 26
        easeout_quad 0.95 xoffset 0

    parallel:
        easein_cubic 0.45 yoffset -20
        easeout 0.4 yoffset -6
        easeout_quad 0.85 yoffset 0

    parallel:
        easein_cubic 0.45 rotate 1.4 zoom 1.085
        easeout 0.4 rotate -0.5 zoom 1.065
        easeout_quad 0.85 rotate 0.0 zoom 1.06

    parallel:
        function _shake_guard_once_cb

# Циклические порывы воздуха (спокойствие -> нарастающий порыв ветра -> спад -> повтор)
transform air_gust_loop:
    align (0.5, 0.5)
    subpixel True
    zoom 1.06

    parallel:
        block:
            # Относительное затишье с легким дыханием воздуха
            parallel:
                ease 1.4 xoffset 6 yoffset -4 rotate 0.3 zoom 1.06
                ease 1.4 xoffset -4 yoffset 3 rotate -0.2 zoom 1.062

            # Налетает порыв воздуха
            parallel:
                easein 0.5 xoffset 34
                easeout 0.35 xoffset 14
                easein 0.3 xoffset 24
                easeout_quad 0.95 xoffset 0

            parallel:
                easein 0.5 yoffset -22
                easeout 0.4 yoffset -6
                easeout_quad 0.85 yoffset 0

            parallel:
                easein 0.5 rotate 1.4 zoom 1.085
                easeout 0.4 rotate -0.6 zoom 1.065
                easeout_quad 0.8 rotate 0.0 zoom 1.06

            # Небольшая пауза между порывами
            pause 0.6

            repeat
    parallel:
        function _shake_guard_turbulence_cb


################################################################################
## Кинематика сёдзи (Глава 5, 5-dream-fragment: ch05_cg107_v02 -> v03 -> v04)
################################################################################

# Этап 1 (v02): Закрытые сёдзи — медленное приближение, затишье перед движением
transform shoji_door_still:
    align (0.5, 0.5)
    subpixel True
    zoom 1.02
    xoffset 0 yoffset 0 rotate 0.0

    parallel:
        easein 1.8 zoom 1.045
    parallel:
        ease 0.9 yoffset 2
        ease 0.9 yoffset -2
        repeat
    parallel:
        function _shake_guard_cb

# Этап 2 (v03): Самый затяжной кадр — руки с усилием раздвигают створки, мелкая дрожь камеры
transform shoji_door_pry_open:
    align (0.5, 0.5)
    subpixel True
    zoom 1.045
    xoffset 0 yoffset 0 rotate 0.0

    # Неравномерный наезд с коротким «застреванием» рамы и финальным нажимом
    parallel:
        easein 1.25 zoom 1.068
        pause 0.16
        easein 1.05 zoom 1.092
        pause 0.10
        easein 1.04 zoom 1.115

    # Лёгкий нарастающий крен напряжения
    parallel:
        easein 1.8 rotate -0.35
        easein 1.8 rotate -0.85

    # Двухфазная мелкая дрожь камеры (от тугого трения к резкому горизонтальному рывку)
    parallel:
        block:
            # Фаза А (~1.35 с): мелкий частый тремор сопротивления дерева
            block:
                linear 0.045 xoffset 3 yoffset -2
                linear 0.045 xoffset -3 yoffset 2
                linear 0.045 xoffset 2 yoffset 2
                linear 0.045 xoffset -2 yoffset -1
                linear 0.045 xoffset 3 yoffset 1
                linear 0.045 xoffset -3 yoffset -2
                repeat 5
            # Фаза Б (усиливается до конца кадра): более резкая горизонтальная дрожь раздвигаемых створок
            block:
                linear 0.035 xoffset 6 yoffset -2
                linear 0.035 xoffset -6 yoffset 3
                linear 0.035 xoffset 5 yoffset -3
                linear 0.040 xoffset -7 yoffset 2
                linear 0.035 xoffset 7 yoffset 1
                linear 0.035 xoffset -5 yoffset -2
                repeat

    parallel:
        function _shake_guard_cb

# Этап 3 (v04): Створки распахнуты настежь — ударная отдача, вспышка пламени и наплыв шага
transform shoji_door_burst_open:
    align (0.5, 0.5)
    subpixel True
    zoom 1.14
    xoffset 0 yoffset 0 rotate -0.85

    # Быстрая ударная отдача от распахнутых дверей -> медленный неотвратимый наезд
    parallel:
        easeout_cubic 0.42 zoom 1.07 rotate 0.0
        easein 1.60 zoom 1.105

    # Остаточное лёгкое подрагивание от удара и жара пламени
    parallel:
        ease 0.25 yoffset 5
        ease 0.30 yoffset -3
        ease 0.35 yoffset 0
        block:
            ease 1.2 xoffset 4 yoffset -2
            ease 1.2 xoffset -4 yoffset 2
            repeat

    # Короткая вспышка света пламени, врывающегося в тёмную комнату
    parallel:
        matrixcolor BrightnessMatrix(0.30)
        easeout 0.65 matrixcolor BrightnessMatrix(0.0)

    parallel:
        function _shake_guard_cb
    parallel:
        function _brightness_guard_cb


################################################################################
## Кинематика вырывания стула (Глава 1, 7-confrontation: ch01_cg37_v01 -> v02)
################################################################################

# Этап 1 (v01, ~2.30 с): захват, скрежет гнущейся стали и нарастающее напряжение перед срывом болтов
transform chair_rip_strain:
    align (0.52, 0.66)
    subpixel True
    zoom 1.07
    xoffset 0 yoffset 0 rotate 0.0

    # Рывок захвата -> тугой наезд под скрежет -> запинка на первом щелчке бетона -> пиковый выжим
    parallel:
        easein_cubic 0.28 zoom 1.105
        easein 0.97 zoom 1.135
        pause 0.12
        easein 0.18 zoom 1.150
        easein_quad 0.75 zoom 1.185

    # Нарастающий тянущий крен вверх-вбок
    parallel:
        easein 0.30 rotate -0.45
        easein 0.95 rotate -1.00
        easein 1.05 rotate -1.60

    # Двухфазная дрожь камеры: тугая вибрация металла -> бешеный тремор перед разломом бетона
    parallel:
        block:
            # Фаза А (~1.26 с): плотный металлический тремор
            block:
                linear 0.030 xoffset 3 yoffset -3
                linear 0.030 xoffset -3 yoffset 2
                linear 0.030 xoffset 2 yoffset -4
                linear 0.030 xoffset -2 yoffset 3
                linear 0.030 xoffset 4 yoffset -2
                linear 0.030 xoffset -4 yoffset 3
                repeat 7
            # Фаза Б (1.26 с -> срыв): нарастающая резкая тряска срываемого крепления
            block:
                linear 0.030 xoffset 7 yoffset -6
                linear 0.030 xoffset -6 yoffset 5
                linear 0.030 xoffset 8 yoffset -5
                linear 0.030 xoffset -7 yoffset 6
                linear 0.030 xoffset 6 yoffset -7
                linear 0.030 xoffset -8 yoffset 4
                repeat

    parallel:
        function _shake_guard_cb

# Этап 2 (v02): взрывной срыв анкерных болтов — рывок вверх, ударная отдача, вспышка и затухающий афтершок
transform chair_rip_rupture:
    align (0.52, 0.66)
    subpixel True
    zoom 1.22
    xoffset 0 yoffset -14 rotate -1.6

    # Резкая отдача камеры от разлёта бетона -> тяжёлый медленный наплыв на вырванное основание
    parallel:
        easeout_quint 0.34 zoom 1.09 rotate 0.7 yoffset 7
        easeout_quad 0.46 zoom 1.105 rotate 0.0 yoffset 0
        easein 1.50 zoom 1.12

    # Быстро затухающий горизонтальный афтершок от ударной волны (без конфликта с yoffset из блока выше)
    parallel:
        linear 0.035 xoffset 10
        linear 0.035 xoffset -9
        linear 0.040 xoffset 7
        linear 0.040 xoffset -6
        linear 0.045 xoffset 4
        linear 0.045 xoffset -3
        linear 0.055 xoffset 2
        linear 0.065 xoffset 0
        pause 0.45
        block:
            ease 1.4 xoffset 2
            ease 1.4 xoffset -2
            repeat

    # Короткая жёсткая вспышка момента разлома
    parallel:
        matrixcolor BrightnessMatrix(0.38)
        easeout 0.38 matrixcolor BrightnessMatrix(0.0)

    parallel:
        function _shake_guard_cb
    parallel:
        function _brightness_guard_cb

