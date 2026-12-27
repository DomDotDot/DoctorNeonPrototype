# --- КОРИДОР C: СИЛОВОЙ МОДУЛЬ (Обесточенный коридор + DbD-генератор + Роспись Цукиёми-Кикё) ---

init python:
    import random

    def ch5_dbd_init():
        store.ch5_dbd_progress = 0
        store.ch5_dbd_cursor = 0.05
        store.ch5_dbd_dir = 1.0
        store.ch5_dbd_speed = 0.78
        store.ch5_dbd_zone_start = 0.38
        store.ch5_dbd_zone_width = 0.24
        store.ch5_dbd_feedback = _("Нажмите ПРОБЕЛ или кнопку, когда бегунок в зелёной зоне.")
        store.ch5_dbd_feedback_color = "#d4c8a8"
        store.ch5_dbd_last_tick = renpy.time.time()

    def ch5_dbd_tick():
        now = renpy.time.time()
        dt = min(0.08, max(0.0, now - getattr(store, "ch5_dbd_last_tick", now)))
        store.ch5_dbd_last_tick = now

        pos = store.ch5_dbd_cursor + store.ch5_dbd_dir * store.ch5_dbd_speed * dt
        if pos >= 1.0:
            pos = 1.0
            store.ch5_dbd_dir = -1.0
        elif pos <= 0.0:
            pos = 0.0
            store.ch5_dbd_dir = 1.0
        store.ch5_dbd_cursor = pos

    def ch5_dbd_attempt():
        pos = store.ch5_dbd_cursor
        z0 = store.ch5_dbd_zone_start
        z1 = z0 + store.ch5_dbd_zone_width
        core0 = z0 + store.ch5_dbd_zone_width * 0.30
        core1 = z1 - store.ch5_dbd_zone_width * 0.30

        if z0 <= pos <= z1:
            if core0 <= pos <= core1:
                store.ch5_dbd_progress = min(100, store.ch5_dbd_progress + 45)
                store.ch5_dbd_feedback = _("ТОЧНОЕ СОВПАДЕНИЕ! Катушка набрала заряд.")
                store.ch5_dbd_feedback_color = "#b4f0a8"
            else:
                store.ch5_dbd_progress = min(100, store.ch5_dbd_progress + 34)
                store.ch5_dbd_feedback = _("КОНТАКТ ЗАМКНУТ! Генератор раскручивается.")
                store.ch5_dbd_feedback_color = "#98d48b"
            # TODO: missing audio: renpy.play("sfx/multitool_click.opus", channel="sound")
            # Перемещаем зону на новый участок шкалы для следующей проверки
            store.ch5_dbd_zone_start = random.uniform(0.14, 0.62)
            if store.ch5_dbd_progress >= 100:
                return "powered"
            return None
        else:
            store.ch5_dbd_progress = max(0, store.ch5_dbd_progress - 10)
            store.ch5_dbd_feedback = _("ПРОМАХ — ИСКРА! Контакт сорвался, пробуй ещё раз.")
            store.ch5_dbd_feedback_color = "#e87058"
            return None

style dbd_trigger_button:
    background Solid("#7bb86f33")
    hover_background Solid("#7bb86f66")
    padding (28, 14)
    align (0.5, 0.5)

style dbd_trigger_button_text:
    color "#b4f0a8"
    hover_color "#ffffff"
    size 20
    bold True
    align (0.5, 0.5)

screen ch5_dbd_generator_screen():
    modal True
    timer 0.025 action Function(ch5_dbd_tick) repeat True

    key "K_SPACE" action [Function(ch5_dbd_attempt), If(store.ch5_dbd_progress >= 100, Return("powered"), NullAction())]
    key "K_RETURN" action [Function(ch5_dbd_attempt), If(store.ch5_dbd_progress >= 100, Return("powered"), NullAction())]

    add Solid("#070806e8")

    frame:
        align (0.5, 0.5)
        xysize (920, 520)
        background Frame(Solid("#141612f5"), 10, 10)
        padding (35, 30)

        vbox:
            spacing 24
            xfill True

            vbox:
                spacing 6
                xalign 0.5
                text _("ПУСКОВОЙ ГЕНЕРАТОР КОРИДОРА C") color "#e6b85c" size 28 bold True xalign 0.5 outlines [(2, "#261b08", 0, 0)]
                text _("РУЧНАЯ РАСКРУТКА КОНТУРА ОСВЕЩЕНИЯ И ЗАМКА") color "#b8aa88" size 15 xalign 0.5

            add Solid("#d99b3844") ysize 2 xalign 0.5 xsize 820

            # Индикатор заряда генератора
            vbox:
                spacing 8
                xalign 0.5
                text _("ЗАРЯД ГЕНЕРАТОРА: [store.ch5_dbd_progress]%") color "#e6b85c" size 18 bold True xalign 0.5
                fixed:
                    xysize (760, 26)
                    xalign 0.5
                    add Solid("#1e221b", xsize=760, ysize=26)
                    if store.ch5_dbd_progress > 0:
                        add Solid("#7bb86f", xsize=int(760 * (store.ch5_dbd_progress / 100.0)), ysize=26) align (0.0, 0.5)

            # Шкала проверки реакции (DbD Skill Check)
            vbox:
                spacing 10
                xalign 0.5
                text _("ПОЙМАЙТЕ БЕГУНОК В ЗЕЛЁНОЙ ЗОНЕ (ПРОБЕЛ ИЛИ КЛИК)") color "#d4c8a8" size 15 bold True xalign 0.5

                fixed:
                    xysize (760, 64)
                    xalign 0.5
                    # Базовая тёмная шкала
                    add Solid("#1a1d17", xsize=760, ysize=44) align (0.5, 0.5)
                    add Solid("#525848", xsize=760, ysize=2) align (0.5, 0.16)
                    add Solid("#525848", xsize=760, ysize=2) align (0.5, 0.84)

                    # Зелёная зона попадания
                    $ _zx = int(760 * store.ch5_dbd_zone_start)
                    $ _zw = int(760 * store.ch5_dbd_zone_width)
                    add Solid("#4f8f44cc", xsize=_zw, ysize=40) xpos _zx yalign 0.5

                    # Яркое ядро "Отличной проверки"
                    $ _cx = int(760 * (store.ch5_dbd_zone_start + store.ch5_dbd_zone_width * 0.30))
                    $ _cw = int(760 * (store.ch5_dbd_zone_width * 0.40))
                    add Solid("#c8f5bc", xsize=_cw, ysize=40) xpos _cx yalign 0.5

                    # Подвижный бегунок-игла
                    $ _nx = int(752 * store.ch5_dbd_cursor)
                    add Solid("#ffdf7a", xsize=8, ysize=60) xpos _nx yalign 0.5

            text "[store.ch5_dbd_feedback!t]" color store.ch5_dbd_feedback_color size 16 bold True xalign 0.5

            hbox:
                xalign 0.5
                spacing 40
                textbutton _("ЗАМКНУТЬ КОНТАКТ (ПРОБЕЛ)"):
                    action [Function(ch5_dbd_attempt), If(store.ch5_dbd_progress >= 100, Return("powered"), NullAction())]
                    style "dbd_trigger_button"
                textbutton _("ОТОЙТИ"):
                    action Return("abort")
                    style "beta_cyber_exit_button"


label ch5_corridor_gamma:
    if ch5_corridor_gamma_solved:
        scene ch05_bg24_v01 with dissolve
        narrator "Вспомогательный генератор ровно тарахтит, строительные прожектора бьют прямо в бетонную стену с рисунками Цукиёми. Путь в Коридор D открыт."
        jump ch5_satellite_reception_menu

    scene black with dissolve

    narrator """
        Коридор C — Силовой Модуль.
        
        Внутри — кромешная темнота. Верхние лампы давно выгорели, из глубины тянет холодным металлом и сыростью.
        
        Я шагнула вперёд на ощупь и сразу упёрлась в глухую запертую переборку — на замке не горел ни один огонёк. Питания нет. Дальше не пройти.
    """

    if ch5_satellite_timer_active:
        narrator "Только в приёмном отсеке за спиной тревожно мигал красный отблеск таймера. Секунды уходили."

    narrator """
        У самого входа, вплотную к стене, я нащупала тяжёлый металлический корпус ручного пускового генератора. От него по полу тянулись толстые резиновые кабели — к стойке C и к паре переносных строительных прожекторов на треногах.
    """

    neon "{=thoughts}Без света и питания эта дверь не шелохнётся. Надо завести генератор вручную — поймать такт на шкале, пока не выбило контур.{/thoughts}"

    $ ch5_dbd_init()

label ch5_corridor_gamma_generator_loop:
    call screen ch5_dbd_generator_screen
    $ _dbd_res = _return

    if _dbd_res == "abort":
        jump ch5_satellite_reception_menu

    if _dbd_res == "powered":
        # Проверка ачивки "За секунду до Полночи"
        python:
            try:
                if store.ch5_satellite_timer_active:
                    elapsed = renpy.time.time() - store.ch5_satellite_timer_start
                    remaining = store.ch5_satellite_timer_duration - elapsed
                    if 0.0 < remaining <= 1.99:
                        grant_achievement("second_before_midnight")
            except:
                pass

        # Проверка ачивки "Я НЕ ДУРАК!" (ни одного сброса генераторов)
        if not getattr(store, 'ch5_generators_failed_occurred', False):
            $ grant_achievement("not_a_moron")

        $ store.ch5_corridor_gamma_powered = True
        $ ch5_corridor_gamma_solved = True
        $ ch5_core_corridor_open = True
        $ ch5_satellite_timer_active = False
        hide screen global_satellite_timer_screen

        # TODO: missing audio: play sound "sfx/power_up.opus"
        scene ch05_bg24_v01 with flash

        narrator """
            Генератор дёрнулся и загудел, отдавая вибрацией в подошвы. За стенкой тяжело клацнули замки, снимая блокировку с Коридора D.
            
            Верхние светильники так и остались мёртвыми — вместо них с сухим щелчком вспыхнули только два переносных строительных прожектора на полу.
            
            Их резкий, слепящий жёлто-белый свет ударил прямо в голую бетонную стену напротив.
        """

        narrator """
            Я замерла с рукой на ручке генератора.
            
            Вся бетонная плита от пола до потолка была исчерчена грубыми, почти пещерными рисунками — светлым мелом и тёмным углём, точно наскальная роспись, которой не могло быть внутри запертого орбитального спутника.
        """

        narrator """
            Я узнала сюжет ещё до того, как успела прочесть подписи: гора, высокий дом под облаками, огонь, слёзы, затопившие землю. Та же старая сказка — только здесь она не была сказкой.
            
            Вдоль стены тянулось ветвистое древо с выведенным чётким почерком именем: «Династия Цукиёми».
            
            В его линиях угадывались лица и силуэты целого рода: высокая фигура Аканэ, другие перечёркнутые или смазанные ветви клана — и маленькая угловатая фигурка с распущенными волосами в самом низу, рядом с которой было коротко написано одно слово: «Хошико».
        """

        narrator """
            А прямо над всем древом, крупно и аккуратно, с пятью острыми, чуть раскрытыми лепестками, был выведен цветок — ширококолокольчик крупноцветковый. Кикё.
            
            Родовой знак «Цукиёми-кикё».
        """

        neon """
            {=thoughts}Ширококолокольчик... Кикё. Почему при виде этих пяти лепестков у меня сводит скулы? Я видела этот знак раньше — на старой ткани, на воротах, ещё до того, как всё стёрлось...{/thoughts}
            
            {=thoughts}Династия Цукиёми. Аканэ... и я. Кто-то нарисовал всю мою забытую жизнь прямо на бетонной стене списанного спутника.{/thoughts}
        """

        narrator """
            Я наклонилась ниже, к самому основанию стены. На решётке пола под рисунком лежала свежая, не примятая пылью белая меловая крошка.
        """

        neon """
            {=thoughts}Этот модуль заперт больше года. И строительные прожектора кто-то специально развернул именно на эту стену — чтобы я не прошла мимо.{/thoughts}
            
            {=thoughts}Кто здесь был? И откуда он знает про Аканэ, про Цукиёми-кикё... и про меня?{/thoughts}
        """

        narrator """
            За спиной глухо зуммернула панель: силовая переборка Коридора D отпущена. Я в последний раз взглянула на пятилепестковый цветок в резком свете прожекторов и повернулась к выходу.
        """

        neon "Ядро открыто. Пора поговорить с СИВИЛЛОЙ — может, хотя бы она видела, кто сюда приходил."
        jump ch5_satellite_reception_menu

    jump ch5_corridor_gamma_generator_loop
