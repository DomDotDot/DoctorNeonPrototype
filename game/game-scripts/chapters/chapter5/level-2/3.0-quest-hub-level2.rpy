# --- ГЛАВА 5: КВЕСТ УРОВЕНЬ 2 ---

init python:
    # Инициализация предметов для Главы 5
    Item_MaintenanceKeycard = Item("maintenance_keycard", _("Сервисная карта"), _("Ключ-карта технического персонала Орбитали."), "images/items/keycard.png")
    Item_UnchargedBattery = Item("uncharged_battery", _("Разряженная батарея"), _("Тяжёлая аккумуляторная ячейка для крупной техники. Полностью пуста."), "images/items/battery.png")
    Item_ChargedBattery = Item("charged_battery", _("Заряженная батарея"), _("Аккумуляторная ячейка, тёплая от заряда."), "images/items/battery.png")
    Item_BartenderUniform = Item("bartender_uniform", _("Униформа бармена"), _("Рабочий комбинезон персонала бара 'Космический Ветер'. Пахнет дешёвым виски и потом."), "images/items/uniform_bartender.png")

label ch5_quest_init:
    # Вызывается один раз перед началом квеста
    $ inventory_allowed = True
    $ inventory_list = []
    
    show screen inventory_listener
    
    # Флаги Уровня 2
    $ ch5_level2_examined = False
    $ ch5_cargo_solved = False
    $ ch5_library_examined = False
    $ ch5_bar_code_existance_known = False
    $ ch5_bar_code_known = False
    $ ch5_bar_unlocked = False
    $ ch5_ejection_examined = False
    $ ch5_elevator_powered = False
    $ ch5_bartender_talked = False
    
    # Флаги саб-квестов и сюжетных вставок семьи
    $ ch5_cargo_first_visit = True
    $ ch5_visited_bar = False
    $ ch5_visited_chapel = False
    $ ch5_visited_library = False
    $ ch5_dorms_article_found = False
    $ ch5_chapel_priest_state = 0
    $ ch5_read_folklore = False
    $ ch5_priest_reject_points = 0
    $ ch5_chapel_realization_triggered = False
    $ store.ch5_argon_radio1_done = False
    $ store.ch5_argon_radio2_done = False
    $ store.ch5_meryl_trauma_flashback_done = False
    
    # Флаги Дормов
    $ ch5_dorms_time = 0
    $ ch5_dorms_searched = False
    $ ch5_dorms_event_triggered = False
    $ ch5_bar_fight_agreed = False
    $ ch5_got_uniform = False
    
    # Флаги Уровня 3 (монорельс + спутник + морг)
    $ ch5_level3_examined = False
    $ ch5_yellow_alert_known = False
    $ ch5_monorail_access = False
    $ ch5_ai_core_complete = False
    $ ch5_server_unlocked = False
    $ store.ch5_entered_server_room = False
    $ store.ch5_bar_uniform_harassed = False
    $ store.ch5_morgue_unlocked = False
    $ store.ch5_morgue_bodies_examined = False
    $ store.ch5_morgue_bio_log_read = False
    $ store.ch5_morgue_sibyl_log_read = False
    $ store.ch5_ai_asked_morgue_exile = False
    
    # Флаги спутника
    $ ch5_satellite_reception_examined = False
    $ ch5_corridor_alpha_solved = False
    $ ch5_corridor_beta_solved = False
    $ ch5_corridor_gamma_solved = False
    $ store.ch5_corridor_gamma_powered = False
    $ ch5_core_corridor_open = False
    $ ch5_satellite_timer_active = False
    $ ch5_satellite_timer_start = 0.0
    $ ch5_satellite_timer_duration = 150.0
    $ ch5_logic_tutorial_seen = False
    $ ch5_logic_tutorial_completed = False
    $ _minigame_skip_ctx = None
    $ ch5_nexus_bc_skipped = False
    $ ch5_sibyl_riddles_skipped = False
    
    # Лорные флаги спутника
    $ ch5_ai_asked_alert = False
    $ ch5_ai_asked_personnel = False
    $ ch5_ai_asked_omega = False
    $ ch5_ai_asked_erebus = False
    return

# --- ГЛАВНЫЙ ХОЛЛ (УРОВЕНЬ 2) ---
label ch5_level2_main_hall:
    scene ch05_bg01_v01 with fade
    play music "music/BGM/ComatoseExtended.opus" loop volume 0.25
    
    narrator """
        Главный холл второго уровня. Транзитная зона и паспортный контроль остались позади.
        
        Здесь было тише, но спокойнее от этого не становилось. Под высоким серым потолком монотонно гудели вытяжки, а редкие прохожие опускали глаза и ускоряли шаг.
    """
    
label ch5_level2_main_hall_menu:
    scene ch05_bg01_v01 with fade
    if not renpy.music.is_playing("music"):
        play music "music/BGM/ComatoseExtended.opus" loop volume 0.25

    # Радиовыход Аргона #1: первые трещины его стрессовой гипер-опеки
    if not getattr(store, "ch5_argon_radio1_done", False):
        python:
            _visited_l2 = sum([
                bool(getattr(store, "ch5_visited_bar", False)),
                bool(getattr(store, "ch5_visited_chapel", False)),
                bool(getattr(store, "ch5_visited_library", False)),
            ])
        if _visited_l2 >= 2 or ch5_elevator_powered:
            $ store.ch5_argon_radio1_done = True
            # TODO: missing audio: play sound "sfx/radio_static_connect.opus"
            narrator "В ухе коротко треснула статика."
            argon "{=whisper}Неон. Ты там жива вообще? Полчаса ни звука.{/whisper}"
            neon "{=whisper}Я в главном холле второго уровня. Пытаюсь добраться до лифта на научную палубу — питание сняли. Что у тебя?{/whisper}"
            argon "{=whisper}В Карго нагнали СБ-шников, у пятого дока всё перекрыто лентами. Слушай, может, к чёрту этот обход? Возвращайся сюда, пойдём вдвоём — мне не нравится, что ты там одна шляешься.{/whisper}"
            neon "{=whisper}Вдвоём мы засветимся через пять минут. Я проверю выходы, соберу доступ и поднимусь на третий. Не срывай пост, Аргон.{/whisper}"
            narrator "На линии секунду шуршали помехи. По глухому выдоху было слышно, как он сдерживается."
            argon "{=whisper}Говоришь точь-в-точь как Мэрил, знаешь? Ладно. Но если через час не выйдешь на связь — я сам поднимусь. И плевать мне на легенду.{/whisper}"
            narrator "Связь щёлкнула и стихла. Я невольно провела пальцем по краю куртки и вернулась к осмотру холла."
    
    menu:
        "Осмотреть холл" if not ch5_elevator_powered:
            narrator """
                Большое кольцевое помещение со скошенными серыми переборками.

                Направо ведёт переход к зоне Карго и грузовым лифтам — туда ушёл Аргон.

                Налево — Цифровая Библиотека.

                Прямо по курсу тускло мигает вывеска бара «Космический Ветер». Рядом с ним вход в Дормы — жилые блоки персонала.

                Чуть правее бара — маленькая Часовня и смежный технический шлюз утилизации.

                А в центре холла — пассажирский лифт, ведущий на верхние уровни станции.
            """
            $ ch5_level2_examined = True
            jump ch5_level2_main_hall_menu
            
        "Подойти к лифту" if ch5_level2_examined:
            jump ch5_level2_elevator
            
        "Пойти в зону Карго" if ch5_level2_examined:
            jump ch5_level2_cargo
            
        "Зайти в Цифровую Библиотеку" if ch5_level2_examined:
            jump ch5_level2_library
            
        "Пройти в Дормы" if ch5_level2_examined:
            jump ch5_level2_dorms
            
        "Пойти в Бар 'Космический Ветер'" if ch5_level2_examined:
            jump ch5_station_bar_scene
        
        "Зайти в космическую Часовню" if ch5_level2_examined:
            jump ch5_station_chapel_scene
