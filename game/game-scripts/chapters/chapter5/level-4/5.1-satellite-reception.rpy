# --- ГЛОБАЛЬНЫЙ ТАЙМЕР НЕКСУСА ---
# Отрисовка HUD-экрана global_satellite_timer_screen вынесена в game/modules/minigames/nexus_ui_common.rpy.
init python:
    def ch5_check_timer_and_jump():
        if store.ch5_satellite_timer_active:
            elapsed = renpy.time.time() - store.ch5_satellite_timer_start
            if elapsed >= store.ch5_satellite_timer_duration:
                renpy.hide_screen("global_satellite_timer_screen")
                renpy.hide_screen("minigame_skip_confirm")
                renpy.hide_screen("ch5_lever_puzzle_screen")
                renpy.hide_screen("ch5_dbd_generator_screen")
                renpy.jump("ch5_satellite_timer_expired")

# --- МОДУЛЬ НЕКСУС: РЕСЕПШЕН ---
label ch5_satellite_reception:
    scene ch05_bg23_v01 with fade
    stop music fadeout 2.0
    # TODO: missing audio: play ambient "ambient/derelict_hum_wind.opus" loop fadein 3.0
    
    narrator """
        Приёмный отсек «Нексуса».
        
        Пыльная круглая камера под тусклым светом аварийных ламп. На решётчатом полу скопился серый налёт металлической пыли; дышать здесь было сыро и холодно.
        
        По центру стояла старая стойка дежурного с треснувшим монитором. На стенах выцвели трафаретные указатели.
    """

label ch5_satellite_reception_menu:
    if not renpy.showing("ch05_bg23_v01"):
        scene ch05_bg23_v01 with dissolve
    
    menu:
        "Осмотреть стойку дежурного" if not ch5_satellite_reception_examined:
            narrator """
                Экран на стойке лениво мигал строкой загрузки и тут же зависал.
                
                Рядом под слоем пыли лежал служебный планшет техника. Половина памяти осыпалась, но последняя заметка уцелела:
            """
            
            narrator """
                Запись инженера Такахаши (дата повреждена):
                
                «Памятка по перезапуску стоек “Нексуса”:
                Стойки в коридорах A, B и C держат силовую переборку Ядра. Поднимать строго по порядку: A -> B -> C.
                
                ВНИМАНИЕ: как только перекинете первый рубильник в коридоре B, пойдёт аварийный отсчёт — 150 секунд до перегрузки контура. Этого хватит, чтобы выставить затворы в B, добежать до C и запустить там пусковой генератор.
                
                Не успеете — реле B и C выбьет обратно, придётся начинать со второго коридора заново.»
            """
            
            $ ch5_satellite_reception_examined = True
            
            neon "{=thoughts}По порядку: A, B, C. И сто пятьдесят секунд, как только трону рычаги во втором коридоре. Лучше не медлить.{/thoughts}"

            if not getattr(store, "ch5_logic_tutorial_seen", False):
                narrator "В нижней части экрана планшета мигала активная вкладка: «Офлайн-тренажёр логической платы стойки B»."
                call ch5_run_logic_tutorial from _call_ch5_run_logic_tutorial_reception
            jump ch5_satellite_reception_menu
        
        "Осмотреть указатели на стенах":
            narrator """
                Облупившиеся трафареты на переборках:
                
                ← Коридор A — «Модуль Паттернов»
                ↑ Коридор B — «Модуль Логики»
                → Коридор C — «Силовой Модуль»
                ↓ Коридор D — «Ядро Коммуникации»
            """
            jump ch5_satellite_reception_menu
        
        "Осмотреть доску объявлений на стене":
            narrator """
                Рядом со стойкой висела старая пробковая доска со списками смен годичной давности. К углу кнопкой была приколота пожелтевшая памятка, написанная от руки:
                
                «Сменам обслуживания: в коридоре C верхний свет давно сгорел, проводка мертва. Пока не пришлют запчасти с кольца, мы поставили там пару строительных прожекторов и вывели ручной пусковой генератор у входа.
                
                Без запуска генератора в C даже замок двери не проснётся. Жмите контакт ровно в зелёном секторе шкалы — иначе выбьет искрой.»
            """
            
            neon "{=thoughts}Обесточенный коридор и ручной пусковой генератор. Хорошо, что предупредили до того, как пойдёт таймер.{/thoughts}"
            jump ch5_satellite_reception_menu
        
        "Открыть тренажёр логической платы (планшет Такахаши)" if (ch5_satellite_reception_examined or ch5_logic_tutorial_seen) and not ch5_corridor_beta_solved:
            call ch5_run_logic_tutorial from _call_ch5_run_logic_tutorial_menu
            jump ch5_satellite_reception_menu

        "Пойти в Коридор A (Модуль Паттернов)":
            jump ch5_corridor_alpha
        
        "Пойти в Коридор B (Модуль Логики)" if ch5_corridor_alpha_solved:
            jump ch5_corridor_beta
        
        "Пойти в Коридор C (Силовой Модуль)" if ch5_corridor_beta_solved:
            jump ch5_corridor_gamma
        
        "Пойти в Коридор D (Ядро Коммуникации)" if ch5_core_corridor_open:
            jump ch5_corridor_core
        
        "Вернуться к монорельсу" if ch5_ai_core_complete:
            jump ch5_monorail_entrance
