# --- РОБОТОТЕХНИКА ---

# Стили для аналогового промышленного CRT-пульта гидравлики
style cyber_button:
    background Solid("#d99b3822")
    hover_background Solid("#d99b3855")
    insensitive_background Solid("#222220")
    padding (15, 10)
    xminimum 140
    align (0.5, 0.5)

style cyber_button_text:
    color "#e6b85c"
    hover_color "#ffffff"
    size 16
    bold True
    align (0.5, 0.5)

style cyber_button_pink:
    background Solid("#7bb86f22")
    hover_background Solid("#7bb86f55")
    insensitive_background Solid("#222220")
    padding (15, 10)
    xminimum 90
    align (0.5, 0.5)

style cyber_button_pink_text:
    color "#98d48b"
    hover_color "#ffffff"
    size 16
    bold True
    align (0.5, 0.5)

style cyber_action_button:
    background Solid("#7bb86f33")
    hover_background Solid("#7bb86f66")
    padding (20, 12)
    align (0.5, 0.5)

style cyber_action_button_text:
    color "#b4e8a8"
    hover_color "#ffffff"
    size 18
    bold True
    align (0.5, 0.5)

style cyber_exit_button:
    background Solid("#3a3a36")
    hover_background Solid("#565650")
    padding (20, 12)
    align (0.5, 0.5)

style cyber_exit_button_text:
    color "#cccccc"
    hover_color "#ffffff"
    size 18
    bold True
    align (0.5, 0.5)

init python:
    def ch5_turn_hours(amount):
        # Вращение основной стрелки манометра по кругу от 1 до 12
        store.ch5_clock_hours = (store.ch5_clock_hours + amount - 1) % 12 + 1
        # TODO: missing audio: renpy.play("sfx/multitool_click.opus", channel="sound")
        
    def ch5_turn_minutes(amount):
        # Вращение тонкой стрелки манометра
        new_min = store.ch5_clock_minutes + amount
        if new_min >= 60:
            hours_change = new_min // 60
            store.ch5_clock_minutes = new_min % 60
            store.ch5_clock_hours = (store.ch5_clock_hours + hours_change - 1) % 12 + 1
        elif new_min < 0:
            hours_change = (abs(new_min) + 59) // 60
            store.ch5_clock_minutes = (new_min % 60 + 60) % 60
            store.ch5_clock_hours = (store.ch5_clock_hours - hours_change - 1) % 12 + 1
        else:
            store.ch5_clock_minutes = new_min
        # TODO: missing audio: renpy.play("sfx/multitool_click.opus", channel="sound")

# Экран интерактивной калибровки гидравлики
screen ch5_hydraulic_puzzle_screen():
    modal True
    
    # Затемнение заднего плана
    add Solid("#0a0b09ee")
    
    # Основное окно промышленного пульта
    frame:
        align (0.5, 0.5)
        xysize (1000, 800)
        background Frame(Solid("#141612f2"), 10, 10)
        padding (30, 30)
        
        vbox:
            spacing 25
            xfill True
            
            # Заголовок пульта
            vbox:
                spacing 5
                xalign 0.5
                text _("ПУЛЬТ СБРОСА ГИДРАВЛИКИ СТЕНДА №4") color "#e6b85c" size 28 bold True xalign 0.5 outlines [(2, "#261b08", 0, 0)]
                text _("СТАТУС: АВАРИЙНЫЙ ЗАЖИМ МАНИПУЛЯТОРА") color "#d95b43" size 16 bold True xalign 0.5
            
            # Разделительная линия
            add Solid("#d99b3844") ysize 2 xalign 0.5 xsize 900
            
            # АНАЛОГОВЫЙ МАНОМЕТР / ЦИФЕРБЛАТ
            fixed:
                xysize (360, 360)
                xalign 0.5
                
                frame:
                    background Solid("#1b1e18ee")
                    xysize (340, 340)
                    align (0.5, 0.5)
                    add Solid("#a87d32", xsize=340, ysize=4) align (0.5, 0.0)
                    add Solid("#a87d32", xsize=340, ysize=4) align (0.5, 1.0)
                    add Solid("#a87d32", xsize=4, ysize=340) align (0.0, 0.5)
                    add Solid("#a87d32", xsize=4, ysize=340) align (1.0, 0.5)
                
                # Сетка шкалы
                add Solid("#d99b3818", xsize=1, ysize=300) align (0.5, 0.5)
                add Solid("#d99b3818", xsize=300, ysize=1) align (0.5, 0.5)
                
                # Вычисление углов стрелок
                $ hour_angle = (store.ch5_clock_hours % 12) * 30 + store.ch5_clock_minutes * 0.5
                $ minute_angle = store.ch5_clock_minutes * 6
                
                # ОСНОВНАЯ СТРЕЛКА (Короткая, толстая, янтарная)
                add Solid("#e6b85c", xsize=8, ysize=90):
                    xpos 180
                    ypos 180
                    anchor (0.5, 1.0)
                    transform_anchor True
                    rotate hour_angle
                    subpixel True
                    
                # ТОНКАЯ СТРЕЛКА (Длинная, зелёная)
                add Solid("#98d48b", xsize=4, ysize=130):
                    xpos 180
                    ypos 180
                    anchor (0.5, 1.0)
                    transform_anchor True
                    rotate minute_angle
                    subpixel True
                    
                # Центральная ось
                add Solid("#d8d8d0", xsize=14, ysize=14):
                    xpos 180
                    ypos 180
                    anchor (0.5, 0.5)
            
            # ИНФОРМАЦИОННАЯ ПАНЕЛЬ СТАТУСА
            if store.ch5_robotics_last_attempt is not None:
                frame:
                    background Solid("#d95b4322")
                    padding (15, 12)
                    xalign 0.5
                    xsize 800
                    vbox:
                        spacing 5
                        xfill True
                        if getattr(store, 'ch5_robotics_reset_occurred', False):
                            text _("АВАРИЙНЫЙ СБРОС КЛАПАНА: ПРЕВЫШЕН ЛИМИТ ПОПЫТОК") color "#e87058" size 16 bold True xalign 0.5
                            text _("Вентили сбились. Давление перед сбросом: [store.ch5_robotics_last_attempt] PSI") color "#e8b4a8" size 14 xalign 0.5
                        else:
                            text _("ОТКЛОНЕНИЕ ДАВЛЕНИЯ В МАГИСТРАЛИ") color "#e87058" size 16 bold True xalign 0.5
                            text _("Текущее показание: [store.ch5_robotics_last_attempt] PSI | Номинал сброса: 314 PSI") color "#e8b4a8" size 14 xalign 0.5
            else:
                frame:
                    background Solid("#d99b3818")
                    padding (15, 12)
                    xalign 0.5
                    xsize 800
                    vbox:
                        spacing 5
                        xfill True
                        text _("СТАТУС КОНТУРА: ЗАЖИМ ПОД НАГРУЗКОЙ") color "#e6b85c" size 15 bold True xalign 0.5
                        text _("На шильдике выбито: выровнять стрелки манометра на контрольное число Пи (3,14).") color "#d4c8a8" size 13 xalign 0.5
            
            # УПРАВЛЕНИЕ ВЕНТИЛЯМИ
            hbox:
                xalign 0.5
                spacing 80
                
                # ВЕНТИЛЬ А: КРУПНЫЙ ШАГ
                vbox:
                    spacing 12
                    xsize 380
                    text _("Крупный вентиль\n(основная стрелка)") color "#e6b85c" size 15 bold True xalign 0.5 text_align 0.5
                    
                    hbox:
                        xalign 0.5
                        spacing 15
                        textbutton "↺ -1" action Function(ch5_turn_hours, -1) style "cyber_button"
                        textbutton "+1 ↻" action Function(ch5_turn_hours, 1) style "cyber_button"
                
                # ВЕНТИЛЬ B: ТОЧНЫЙ ШАГ
                vbox:
                    spacing 12
                    xsize 380
                    text _("Точный вентиль\n(тонкая стрелка)") color "#98d48b" size 15 bold True xalign 0.5 text_align 0.5
                    
                    hbox:
                        xalign 0.5
                        spacing 10
                        textbutton "↺ -5" action Function(ch5_turn_minutes, -5) style "cyber_button_pink"
                        textbutton "-1" action Function(ch5_turn_minutes, -1) style "cyber_button_pink"
                        textbutton "+1" action Function(ch5_turn_minutes, 1) style "cyber_button_pink"
                        textbutton "+5 ↻" action Function(ch5_turn_minutes, 5) style "cyber_button_pink"

            # Разделительная линия
            add Solid("#d99b3833") ysize 1 xalign 0.5 xsize 900
            
            # КНОПКИ ДЕЙСТВИЙ
            hbox:
                xalign 0.5
                spacing 40
                
                textbutton _("СБРОСИТЬ ЗАЖИМ") action Jump("ch5_robotics_check_calibration") style "cyber_action_button"
                textbutton _("ОТОЙТИ ОТ ПУЛЬТА") action Jump("ch5_robotics_abort") style "cyber_exit_button"


label ch5_level3_robotics:
    scene ch05_bg17_v01 with dissolve
    
    narrator "Сборочный цех. На верстаках пылились недособранные корпуса сервисных и охранных дронов."
    
    if not hasattr(store, 'ch5_robotics_solved') or not ch5_robotics_solved:
        narrator "В дальней части зала тяжёлый промышленный манипулятор застыл над лентой. В его стальных клешнях была зажата красная ампула — «Цито-В»."
        if not ch5_is_biomarker_quest_active():
            neon "{=thoughts}Красная ампула «Цито-В»... Но пока она мне ни к чему, да и вытаскивать её из заклинившего пресса незачем.{/thoughts}"
            jump ch5_level3_inner_hall_menu

        neon "Захват встал на аварийном зажиме. Дёрну ампулу руками — стекло лопнет."
        
        narrator "Я подошла к старому настенному пульту управления гидравликой."
        
        # Инициализируем положения стрелок случайно
        if not hasattr(store, 'ch5_clock_hours') or store.ch5_clock_hours is None:
            $ store.ch5_clock_hours = renpy.random.randint(1, 12)
            $ store.ch5_clock_minutes = renpy.random.randint(0, 59)
            $ store.ch5_robotics_last_attempt = None
            
        label ch5_robot_puzzle:
            call screen ch5_hydraulic_puzzle_screen
            
        label ch5_robotics_check_calibration:
            $ current_pressure = store.ch5_clock_hours * 100 + store.ch5_clock_minutes
            if store.ch5_clock_hours == 3 and store.ch5_clock_minutes == 14:
                hide screen ch5_hydraulic_puzzle_screen
                # TODO: missing audio: play sound "sfx/hydraulic_release.opus"
                narrator "Клапан с резким шипением стравил давление. Манипулятор медленно разжал стальные захваты."
                narrator "Ампула «Цито-В» скатилась на резиновую ленту конвейера."
                $ add_item(Item_ReagentA)
                $ ch5_robotics_solved = True
                
                # Чистим переменные после успешного прохождения
                $ store.ch5_clock_hours = None
                $ store.ch5_clock_minutes = None
                $ store.ch5_robotics_last_attempt = None
                $ store.ch5_robotics_fail_count = None
                $ store.ch5_robotics_reset_occurred = None
                jump ch5_level3_inner_hall_menu
            else:
                $ store.ch5_robotics_fail_count = getattr(store, 'ch5_robotics_fail_count', 0) + 1
                $ store.ch5_robotics_last_attempt = current_pressure
                # TODO: missing audio: play sound "sfx/error_buzz.opus"
                
                if store.ch5_robotics_fail_count % 2 == 0:
                    $ store.ch5_clock_hours = renpy.random.randint(1, 12)
                    $ store.ch5_clock_minutes = renpy.random.randint(0, 59)
                    $ store.ch5_robotics_reset_occurred = True
                    with hpunch
                    narrator "Аварийный клапан сорвался от перепада — стрелки манометра сбились в случайное положение."
                else:
                    $ store.ch5_robotics_reset_occurred = False
                    
                jump ch5_robot_puzzle
                
        label ch5_robotics_abort:
            hide screen ch5_hydraulic_puzzle_screen
            jump ch5_level3_inner_hall_menu
    else:
        narrator "Манипулятор безжизненно опущен. Ампулу «Цито-В» я уже забрала."
        jump ch5_level3_inner_hall_menu
