# --- КОРИДОР B: МОДУЛЬ ЛОГИКИ (Загадка рычагов + ТАЙМЕР) ---

# Стили для аналогового промышленного пульта рубильников
style beta_cyber_green_button:
    background Solid("#7bb86f2a")
    hover_background Solid("#7bb86f55")
    padding (20, 12)
    align (0.5, 0.5)

style beta_cyber_green_button_text:
    color "#a8df9c"
    hover_color "#ffffff"
    size 18
    bold True
    align (0.5, 0.5)

style beta_cyber_exit_button:
    background Solid("#3a3a36")
    hover_background Solid("#565650")
    padding (20, 12)
    align (0.5, 0.5)

style beta_cyber_exit_button_text:
    color "#cccccc"
    hover_color "#ffffff"
    size 18
    bold True
    align (0.5, 0.5)

init python:
    def ch5_toggle_lever(lever_name):
        # Переключаем логическое состояние рычага
        if lever_name == "red":
            store.beta_lever_red = not store.beta_lever_red
        elif lever_name == "blue":
            store.beta_lever_blue = not store.beta_lever_blue
        elif lever_name == "yellow":
            store.beta_lever_yellow = not store.beta_lever_yellow
            
        # TODO: missing audio: renpy.play("sfx/multitool_click.opus", channel="sound")
        
        # Активация обратного отсчета при первом переключении любого рычага
        if (store.beta_lever_red or store.beta_lever_blue or store.beta_lever_yellow) and not store.ch5_satellite_timer_active:
            store.ch5_satellite_timer_active = True
            store.ch5_satellite_timer_start = renpy.time.time()
            store.ch5_satellite_timer_duration = 90.0
            renpy.show_screen("global_satellite_timer_screen")
            store.ch5_corridor_beta_show_timer_dialogue = True

# Экран панели управления рычагами
screen ch5_lever_puzzle_screen():
    modal True
    
    # Затемнение фона
    add Solid("#0a0b09ee")
    
    # Основная рамка промышленного щитка
    frame:
        align (0.5, 0.5)
        xysize (1000, 800)
        background Frame(Solid("#141612f2"), 10, 10)
        padding (30, 30)
        
        vbox:
            spacing 20
            xfill True
            
            # Заголовок щитка
            vbox:
                spacing 5
                xalign 0.5
                text _("РАСПРЕДЕЛИТЕЛЬНЫЙ ЩИТОК: КОРИДОР B") color "#e6b85c" size 28 bold True xalign 0.5 outlines [(2, "#261b08", 0, 0)]
                text _("СТАТУС: ТРЕБУЕТСЯ ОТКРЫТИЕ ВСЕХ ТРЁХ ЗАТВОРОВ") color "#d98238" size 16 bold True xalign 0.5
            
            # Разделитель
            add Solid("#d99b3844") ysize 2 xalign 0.5 xsize 900
            
            # Схема-легенда взаимосвязей затворов
            frame:
                background Solid("#1b1e18ee")
                padding (20, 15)
                xalign 0.5
                xsize 850
                vbox:
                    spacing 6
                    xalign 0.5
                    text _("СХЕМА РАЗВОДКИ РЕЛЕ ЗАТВОРОВ:") color "#e6b85c" size 14 bold True xalign 0.5
                    text _("• КРАСНЫЙ РУБИЛЬНИК ────► Переключает затворы I и III") color "#d95b43" size 13 xalign 0.5
                    text _("• СИНИЙ РУБИЛЬНИК ──────► Переключает затвор II") color "#5c9ce6" size 13 xalign 0.5
                    text _("• ЖЁЛТЫЙ РУБИЛЬНИК ─────► Переключает затворы I и II") color "#e6b84c" size 13 xalign 0.5
            
            # РУКАВА РЫЧАГОВ
            hbox:
                xalign 0.5
                spacing 90
                
                # КРАСНЫЙ РЫЧАГ
                vbox:
                    spacing 15
                    xsize 200
                    text _("КРАСНЫЙ") color "#d95b43" size 16 bold True xalign 0.5
                    
                    button:
                        xysize (90, 250)
                        xalign 0.5
                        action [Function(ch5_toggle_lever, "red"), Return("lever_toggled")]
                        background Solid("#1c1f1aee")
                        hover_background Solid("#282c24ee")
                        
                        add Solid("#d95b4333", xsize=8, ysize=210) align (0.5, 0.5)
                        
                        frame:
                            xysize (70, 36)
                            background Solid("#d95b43" if beta_lever_red else "#5c241b")
                            if beta_lever_red:
                                align (0.5, 0.08)
                            else:
                                align (0.5, 0.92)
                            add Solid("#e8e8e0cc", xsize=40, ysize=4) align (0.5, 0.5)
                
                # СИНИЙ РЫЧАГ
                vbox:
                    spacing 15
                    xsize 200
                    text _("СИНИЙ") color "#5c9ce6" size 16 bold True xalign 0.5
                    
                    button:
                        xysize (90, 250)
                        xalign 0.5
                        action [Function(ch5_toggle_lever, "blue"), Return("lever_toggled")]
                        background Solid("#1c1f1aee")
                        hover_background Solid("#282c24ee")
                        
                        add Solid("#5c9ce633", xsize=8, ysize=210) align (0.5, 0.5)
                        
                        frame:
                            xysize (70, 36)
                            background Solid("#5c9ce6" if beta_lever_blue else "#1b3a5c")
                            if beta_lever_blue:
                                align (0.5, 0.08)
                            else:
                                align (0.5, 0.92)
                            add Solid("#e8e8e0cc", xsize=40, ysize=4) align (0.5, 0.5)
                
                # ЖЁЛТЫЙ РЫЧАГ
                vbox:
                    spacing 15
                    xsize 200
                    text _("ЖЁЛТЫЙ") color "#e6b84c" size 16 bold True xalign 0.5
                    
                    button:
                        xysize (90, 250)
                        xalign 0.5
                        action [Function(ch5_toggle_lever, "yellow"), Return("lever_toggled")]
                        background Solid("#1c1f1aee")
                        hover_background Solid("#282c24ee")
                        
                        add Solid("#e6b84c33", xsize=8, ysize=210) align (0.5, 0.5)
                        
                        frame:
                            xysize (70, 36)
                            background Solid("#e6b84c" if beta_lever_yellow else "#5c4a14")
                            if beta_lever_yellow:
                                align (0.5, 0.08)
                            else:
                                align (0.5, 0.92)
                            add Solid("#e8e8e0cc", xsize=40, ysize=4) align (0.5, 0.5)
            
            # Разделитель
            add Solid("#d99b3833") ysize 1 xalign 0.5 xsize 900
            
            # НИЖНИЕ КНОПКИ ДЕЙСТВИЙ
            hbox:
                xalign 0.5
                spacing 50
                
                textbutton _("ДЁРНУТЬ ГЛАВНЫЙ РУБИЛЬНИК") action Return("check_calibration") style "beta_cyber_green_button"
                textbutton _("ВЕРНУТЬСЯ В ПРИЁМНЫЙ ОТСЕК") action Return("abort") style "beta_cyber_exit_button"


label ch5_corridor_beta:
    scene ch05_bg24_v01 with dissolve
    
    if ch5_corridor_beta_solved:
        narrator "Стойка B гудит ровно. Рубильники зафиксированы в нужных положениях."
        jump ch5_satellite_reception_menu
    
    narrator """
        Коридор B — Модуль Логики.
        
        Низкий технический проход с ржавым распределительным щитком на стене и тремя тяжёлыми рубильниками.
        
        Рядом на металлической пластине выбита схема разводки:
    """
    
    narrator """
        Схема реле:
        
        Три управляющих рубильника и один главный.
        
        Красный рубильник: переключает затворы I и III.
        Синий рубильник: переключает затвор II.
        Жёлтый рубильник: переключает затворы I и II.
        
        ВНИМАНИЕ. ИНДИКАТОРЫ ЗАТВОРОВ НЕИСПРАВНЫ.
        Исходное положение: все 3 затвора ЗАКРЫТЫ.
        
        Задача: ОТКРЫТЬ ВСЕ ТРИ ЗАТВОРА и подтвердить главным рубильником.
        При ошибке — механический сброс.
    """
    
    neon """
        {=thoughts}Схема простая, но датчики мертвы, а после первого щелчка пойдёт таймер. Лучше сложить комбинацию в голове сразу.{/thoughts}
    """
    
    $ beta_lever_red = False
    $ beta_lever_blue = False
    $ beta_lever_yellow = False
    $ store.ch5_corridor_beta_show_timer_dialogue = False
    
label ch5_corridor_beta_puzzle:
    
    $ beta_gate_I = (beta_lever_red != beta_lever_yellow)
    $ beta_gate_II = (beta_lever_blue != beta_lever_yellow)
    $ beta_gate_III = beta_lever_red
    
    call screen ch5_lever_puzzle_screen
    $ res = _return
    
    if getattr(store, 'ch5_corridor_beta_show_timer_dialogue', False):
        $ store.ch5_corridor_beta_show_timer_dialogue = False
        # TODO: missing audio: play sound "sfx/alarm_klaxon_single.opus"
        narrator """
            Под потолком замигала красная лампа, а на узком индикаторе побежали цифры обратного отсчёта:
            «АВАРИЙНЫЙ КОНТУР АКТИВИРОВАН. ПЕРЕГРУЗКА ЧЕРЕЗ 90 СЕКУНД. ЗАМКНИТЕ СТОЙКИ B И C.»
        """
        neon "Девяносто секунд пошло! Быстро!"
        
    if res == "check_calibration":
        # TODO: missing audio: play sound "sfx/heavy_switch.opus"
        if beta_gate_I and beta_gate_II and beta_gate_III:
            # TODO: missing audio: play sound "sfx/power_up.opus"
            narrator """
                За стеной тяжело лязгнули все три затвора. Стойка B дёрнулась и ровно набрала обороты.
                
                Лампа сменилась на зелёную: «СТОЙКА B — В СЕТИ».
            """
            $ ch5_corridor_beta_solved = True
            $ store.ch5_corridor_beta_show_timer_dialogue = None
            neon "Вторая есть! Остался коридор C — бегом, пока держится таймер!"
            jump ch5_satellite_reception_menu
        else:
            # TODO: missing audio: play sound "sfx/error_buzz.opus"
            with vpunch
            narrator "«ОШИБКА КОНФИГУРАЦИИ. СБРОС.» Затворы с грохотом захлопнулись обратно, рубильники отщёлкнулись вниз."
            $ beta_lever_red = False
            $ beta_lever_blue = False
            $ beta_lever_yellow = False
            jump ch5_corridor_beta_puzzle
            
    elif res == "abort":
        jump ch5_satellite_reception_menu
        
    jump ch5_corridor_beta_puzzle
