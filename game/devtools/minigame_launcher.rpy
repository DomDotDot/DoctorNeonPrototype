################################################################################
## Dev-only Minigame Navigator & Isolated Test Sandbox
## Доступен исключительно при config.developer == True (исключён из релизных сборок)
##
## Архитектура без багов (без jump из активной игры):
##   - Каждая мини-игра запускается в полностью изолированном Replay-контексте
##     (renpy.call_replay), поэтому стек вызовов, сохранения, RollbackLog,
##     инвентарь и переменные текущей главы остаются на 100% нетронутыми.
##   - Переключение между мини-играми и перезапуск выполняются через внешний
##     цикл (pending_next + renpy.end_replay) в константном сторе dev_minigames
##     (_constant = True): предыдущий контекст, все его экраны и таймеры
##     полностью уничтожаются до старта следующего.
##   - Точки входа: F9 / Alt+M, «Настройки → Данные → Developer», консоль Shift+O:
##     open_minigame_launcher() / test_minigame("ch5_nexus_gamma").
################################################################################

init python in dev_minigames:
    _constant = True

    import random as _py_random

    # -------------------------------------------------------------------------
    # Состояние сессии и настройки песочницы (не сериализуются в сохранения)
    # -------------------------------------------------------------------------
    session_active = False
    pending_next = None
    active_tab = "minigames"

    # Настройки запуска
    skip_intro = True
    safe_achievements = True
    gamma_with_timer = False
    show_spoilers = False
    hud_expanded = False

    # Временная пауза 150с таймера «Нексуса» на время открытия модального лаунчера
    _paused_timer_remaining = None

    # Оригинальные ссылки на хуки достижений (для reload-safe перехвата)
    _orig_hooks = {}

    # -------------------------------------------------------------------------
    # Вспомогательные функции подготовки состояния внутри песочницы
    # -------------------------------------------------------------------------
    def _silent_give_item(item_name):
        st = renpy.store
        item = getattr(st, item_name, None)
        if item is None:
            return
        inv = getattr(st, "inventory_list", None)
        if inv is None:
            st.inventory_list = []
            inv = st.inventory_list
        if item not in inv:
            inv.append(item)

    def _init_ch3_defaults():
        st = renpy.store
        st.s1 = "Осмотреть ключ-карту"
        st.s2 = "К тому шкафчику, что баррикадой стоит у прохода"
        st.s3 = "На лестницу, ведущую на второй этаж"
        st.s4 = "Войти в Хим. лабораторию"

        st.hall_examined = False
        st.locker_broken = False
        st.has_motor_oil = False
        st.factory_gate_open = False
        st.inspected_gate_mechanism = False
        st.tried_to_talk_to_thugs = False

        st.provocation_count = 0
        st.bouncer_talk_count = 0
        st.thugs_listen_count = 0
        st.knows_bouncer_secret = False
        st.can_provoke = False
        st.bouncer_provoked_by_daughter = False

        st.has_torn_sheet = False
        st.has_keycard = False
        st.inspected_keycard_barcode = False
        st.found_code_clue = False
        st.chemlab_door_unlocked = False
        st.has_sugar = False
        st.has_yeast = False
        st.has_equipment_idea = False

    # -------------------------------------------------------------------------
    # Пресеты для каждой мини-игры, головоломки и квест-хаба
    # Возвращают dict: {"label": <target>, "bg": <bg_or_None>, "show_timer": bool}
    # -------------------------------------------------------------------------
    def _prep_ch5_robotics_hydraulic(direct):
        st = renpy.store
        st.ch5_level3_examined = True
        st.ch5_monorail_terminal_seen = True
        st.ch5_robotics_solved = False
        if direct:
            st.ch5_hydraulic_init()
            return {"label": "ch5_robot_puzzle", "bg": "ch05_bg17_v01"}
        return {"label": "ch5_level3_robotics", "bg": None}

    def _prep_ch5_hop_bulls_cows(direct):
        st = renpy.store
        st.ch5_level3_examined = True
        st.ch5_monorail_terminal_seen = True
        st.ch5_coolant_idea_unlocked = True
        st.ch5_hop_ticket = _py_random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + "-" + str(_py_random.randint(10, 99))
        st.ch5_hop_current_ticket = "A-01"
        st.ch5_hop_pin = st.generate_unique_pin()
        st.ch5_hop_hacked = False
        st.ch5_hop_chip_received = False
        st.ch5_hop_coolant_received = False
        st.ch5_hop_ticket_correct = True
        st.ch5_hop_guess_count = 0
        if direct:
            st.ch5_hop_ticket_taken = True
            return {"label": "ch5_hop_minigame", "bg": "ch05_bg20_v01"}
        st.ch5_hop_ticket_taken = False
        return {"label": "ch5_level3_hop_office", "bg": None}

    def _prep_ch5_nexus_alpha(direct):
        st = renpy.store
        st.ch5_satellite_clue_found = True
        st.ch5_monorail_access = True
        st.ch5_satellite_reception_examined = True
        st.ch5_corridor_alpha_solved = False
        _silent_give_item("Item_AdminChip")
        if direct:
            rounds, correct_pat, final_opts = st.ch5_generate_alpha_puzzle()
            st.ch5_alpha_rounds = rounds
            st.ch5_alpha_correct_pattern = correct_pat
            st.ch5_alpha_final_options = final_opts
            st.ch5_alpha_current_round = 0
            return {"label": "ch5_corridor_alpha_puzzle_loop", "bg": "ch05_bg24_v01"}
        return {"label": "ch5_corridor_alpha", "bg": None}

    def _prep_ch5_nexus_beta(direct):
        st = renpy.store
        st.ch5_satellite_clue_found = True
        st.ch5_monorail_access = True
        st.ch5_satellite_reception_examined = True
        st.ch5_corridor_alpha_solved = True
        st.ch5_corridor_beta_solved = False
        st.ch5_corridor_gamma_solved = False
        st.ch5_generators_failed_occurred = False
        st.beta_lever_red = False
        st.beta_lever_blue = False
        st.beta_lever_yellow = False
        st.ch5_corridor_beta_show_timer_dialogue = False
        st.ch5_logic_tutorial_seen = bool(direct)
        _silent_give_item("Item_AdminChip")
        if direct:
            st.ch5_logic_init()
            return {"label": "ch5_corridor_beta_puzzle", "bg": "ch05_bg24_v01"}
        return {"label": "ch5_corridor_beta", "bg": None}

    def _prep_ch5_nexus_logic_tutorial(direct):
        st = renpy.store
        st.ch5_satellite_clue_found = True
        st.ch5_monorail_access = True
        st.ch5_satellite_reception_examined = bool(direct)
        st.ch5_corridor_alpha_solved = True
        st.ch5_corridor_beta_solved = False
        st.ch5_logic_tutorial_seen = False
        st.ch5_logic_tutorial_completed = False
        _silent_give_item("Item_AdminChip")
        if direct:
            return {"label": "ch5_run_logic_tutorial", "bg": "ch05_bg23_v01"}
        return {"label": "ch5_satellite_reception", "bg": None}

    def _prep_ch5_nexus_gamma(direct):
        st = renpy.store
        st.ch5_satellite_clue_found = True
        st.ch5_monorail_access = True
        st.ch5_satellite_reception_examined = True
        st.ch5_corridor_alpha_solved = True
        st.ch5_corridor_beta_solved = True
        st.ch5_corridor_gamma_solved = False
        st.ch5_corridor_gamma_powered = False
        st.ch5_generators_failed_occurred = False
        _silent_give_item("Item_AdminChip")

        use_timer = bool(gamma_with_timer)
        if use_timer:
            st.ch5_satellite_timer_active = True
            st.ch5_satellite_timer_start = renpy.time.time()
            st.ch5_satellite_timer_duration = float(getattr(st, "NEXUS_TIMER_DURATION", 150.0))

        if direct:
            st.ch5_dbd_init()
            return {"label": "ch5_corridor_gamma_generator_loop", "bg": "black", "show_timer": use_timer}
        return {"label": "ch5_corridor_gamma", "bg": None, "show_timer": use_timer}

    def _prep_ch5_sibyl_quiz(direct):
        st = renpy.store
        st.ch5_satellite_clue_found = True
        st.ch5_monorail_access = True
        st.ch5_satellite_reception_examined = True
        st.ch5_corridor_alpha_solved = True
        st.ch5_corridor_beta_solved = True
        st.ch5_corridor_gamma_solved = True
        st.ch5_core_corridor_open = True
        st.ch5_ai_core_complete = False
        st.ch5_morgue_sibyl_log_read = True
        _silent_give_item("Item_AdminChip")
        if direct:
            st.ch5_ai_questions = st.select_random_questions(3)
            st.ch5_ai_current_question = 0
            st.ch5_ai_wrong_attempts = 0
            st.ch5_sibyl_hint_used = False
            return {"label": "ch5_ai_core_ask_question", "bg": "ch05_cg52_v03"}
        return {"label": "ch5_ai_core_verification", "bg": None}

    def _prep_ch5_sibyl_final_only(direct):
        st = renpy.store
        _prep_ch5_sibyl_quiz(False)
        st.ch5_sibyl_hint_used = False
        if direct:
            return {"label": "ch5_ai_core_final_input", "bg": "ch05_cg52_v03"}
        return {"label": "ch5_ai_core_final_question", "bg": "ch05_cg52_v05"}

    def _prep_ch5_bar_keypad(direct):
        st = renpy.store
        st.ch5_level2_examined = True
        st.ch5_visited_bar = True
        st.ch5_got_uniform = True
        st.ch5_bar_code_existance_known = True
        st.ch5_bar_code_known = True
        st.ch5_bar_unlocked = False
        st.ch5_bar_uniform_harassed = bool(direct)
        _silent_give_item("Item_BartenderUniform")
        if direct:
            return {"label": "ch5_station_bar_menu", "bg": "ch05_bg02_v01"}
        return {"label": "ch5_station_bar_scene", "bg": None}

    def _prep_ch5_library_terminal(direct):
        st = renpy.store
        st.ch5_level2_examined = True
        st.ch5_visited_library = True
        _silent_give_item("Item_MaintenanceKeycard")
        if direct:
            return {"label": "ch5_library_terminal_choice_menu", "bg": "ch05_cg16_v01"}
        return {"label": "ch5_library_terminal_menu", "bg": None}

    def _prep_ch5_dorms_timepuzzle(direct):
        st = renpy.store
        st.ch5_level2_examined = True
        st.ch5_dorms_time = 0
        st.ch5_dorms_searched = False
        st.ch5_dorms_event_triggered = False
        st.ch5_got_uniform = False
        if direct:
            return {"label": "ch5_level2_dorms_room_menu", "bg": "ch05_bg10_v01"}
        return {"label": "ch5_level2_dorms_room", "bg": None}

    def _prep_ch5_chemlab_synth(direct):
        st = renpy.store
        st.ch5_level3_examined = True
        st.ch5_monorail_terminal_seen = True
        st.ch5_medbay_empty_spray_taken = True
        _silent_give_item("Item_ReagentA")
        _silent_give_item("Item_ReagentB")
        _silent_give_item("Item_Coolant")
        _silent_give_item("Item_ReagentD")
        _silent_give_item("Item_EmptySpray")
        if direct:
            return {"label": "ch5_level3_medbay_chemlab_menu", "bg": "ch05_cg43_v01"}
        return {"label": "ch5_level3_medbay_chemlab", "bg": None}

    def _prep_ch3_bouncer_chase(direct):
        st = renpy.store
        st.hall_examined = True
        st.provocation_count = 3
        st.can_provoke = True
        st.knows_bouncer_secret = True
        st.bouncer_provoked_by_daughter = False
        return {"label": "ch3_chase_start", "bg": "bg chapter_3_start-mainhall"}

    def _prep_ch3_chemlab_keypad(direct):
        st = renpy.store
        st.hall_examined = True
        st.locker_broken = True
        st.factory_gate_open = True
        st.found_code_clue = True
        st.chemlab_door_unlocked = False
        if direct:
            return {"label": "ch3_explore_long_corridor", "bg": "bg chapter_3_long-hall-hall"}
        return {"label": "ch3_long_corridor", "bg": None}

    def _prep_ch5_hub_nexus(direct):
        st = renpy.store
        st.ch5_satellite_clue_found = True
        st.ch5_monorail_access = True
        st.ch5_satellite_reception_examined = bool(direct)
        _silent_give_item("Item_AdminChip")
        if direct:
            return {"label": "ch5_satellite_reception_menu", "bg": "ch05_bg23_v01"}
        return {"label": "ch5_satellite_reception", "bg": None}

    def _prep_ch5_hub_nexus_bc(direct):
        st = renpy.store
        st.ch5_satellite_clue_found = True
        st.ch5_monorail_access = True
        st.ch5_satellite_reception_examined = True
        st.ch5_corridor_alpha_solved = True
        st.ch5_corridor_beta_solved = False
        st.ch5_corridor_gamma_solved = False
        _silent_give_item("Item_AdminChip")
        return {"label": "ch5_satellite_reception_menu", "bg": "ch05_bg23_v01"}

    def _prep_ch5_hub_level2(direct):
        st = renpy.store
        st.ch5_level2_examined = bool(direct)
        if direct:
            return {"label": "ch5_level2_main_hall_menu", "bg": "ch05_bg01_v01"}
        return {"label": "ch5_level2_main_hall", "bg": None}

    def _prep_ch5_hub_level3(direct):
        st = renpy.store
        st.ch5_elevator_powered = True
        st.ch5_level3_examined = bool(direct)
        st.ch5_yellow_alert_known = bool(direct)
        st.ch5_satellite_clue_found = bool(direct)
        st.ch5_monorail_terminal_seen = bool(direct)
        if direct:
            return {"label": "ch5_level3_main_hall_menu", "bg": "ch05_bg11_v01"}
        return {"label": "ch5_level3_main_hall", "bg": None}

    def _prep_ch3_hub_factory(direct):
        return {"label": "ch3_hall_explore", "bg": "bg chapter_3_start-mainhall"}

    # -------------------------------------------------------------------------
    # Реестр всех мини-игр, головоломок и квест-хабов
    # -------------------------------------------------------------------------
    MINIGAME_ENTRIES = [
        # --- Вкладка 1: Основные мини-игры ---
        {
            "id": "ch5_robotics_hydraulic",
            "tab": "minigames",
            "chapter": "Глава 5 · Ур. 3",
            "tag": "Hold & Balance",
            "title": "Гидравлика: калибровка 314 PSI",
            "desc": "Робототехника. 3-этапный физический симулятор Hold-and-Balance на 60 FPS GPU-манометре, целостность ампулы «Цито-В» и Game Over.",
            "init_kind": "ch5",
            "prepare": _prep_ch5_robotics_hydraulic,
        },
        {
            "id": "ch5_hop_bulls_cows",
            "tab": "minigames",
            "chapter": "Глава 5 · Ур. 3",
            "tag": "3×4 Панель + PIN",
            "title": "Отдел Кадров: «Быки и Коровы»",
            "desc": "Физическая 3×4 орбитальная панель с живым журналом попыток, детективными пометками цифр, ачивками ≤7 / ≥15 ходов и талоном Автоматона.",
            "init_kind": "ch5",
            "prepare": _prep_ch5_hop_bulls_cows,
        },
        {
            "id": "ch5_nexus_alpha",
            "tab": "minigames",
            "chapter": "Глава 5 · Нексус A",
            "tag": "Последовательность",
            "title": "Коридор A: Модуль Паттернов",
            "desc": "5 раундов выбора букв греческого алфавита по порядку и итоговое определение правила интервала.",
            "init_kind": "ch5",
            "prepare": _prep_ch5_nexus_alpha,
        },
        {
            "id": "ch5_nexus_beta",
            "tab": "minigames",
            "chapter": "Глава 5 · Нексус B",
            "tag": "Логическая плата",
            "title": "Коридор B: Модуль Логики",
            "desc": "3-каскадная процедурная логическая плата с 5 чипами (AND/OR/XOR/NOT/NAND), защитой от КЗ, двойной фазой A/B и стартом 150с таймера.",
            "init_kind": "ch5",
            "prepare": _prep_ch5_nexus_beta,
        },
        {
            "id": "ch5_nexus_gamma",
            "tab": "minigames",
            "chapter": "Глава 5 · Нексус C",
            "tag": "DbD 3 Тумблера",
            "title": "Коридор C: DbD-генератор",
            "desc": "Кольцевой DbD Skill Check (33/26.6 мс Perfect, 3–6 Perfect под остаток до 60с): Classic, Glyph и Wiggle. Опционально со 150с таймером.",
            "init_kind": "ch5",
            "prepare": _prep_ch5_nexus_gamma,
        },
        {
            "id": "ch5_sibyl_quiz",
            "tab": "minigames",
            "chapter": "Глава 5 · Нексус D",
            "tag": "Загадки + Levenshtein",
            "title": "Ядро ИИ: Верификация СИВИЛЛЫ",
            "desc": "3 случайные загадки с нечётким сравнением опечаток и подсказками после 3 ошибок + финальный вопрос «Кто вы?».",
            "init_kind": "ch5",
            "prepare": _prep_ch5_sibyl_quiz,
        },

        # --- Вкладка 2: Коды, терминалы и локальные головоломки ---
        {
            "id": "ch5_nexus_logic_tutorial",
            "tab": "puzzles",
            "chapter": "Глава 5 · Нексус",
            "tag": "Обучение (3 шага)",
            "title": "Планшет Такахаши: Тренажёр чипов",
            "desc": "Офлайн-обучение без таймера перед Модулем B: AND/OR + шина, XOR/NAND + NOT, защита от КЗ и двойная фаза A/B.",
            "init_kind": "ch5",
            "prepare": _prep_ch5_nexus_logic_tutorial,
        },
        {
            "id": "ch5_sibyl_final_only",
            "tab": "puzzles",
            "chapter": "Глава 5 · Нексус D",
            "tag": "Ввод текста",
            "title": "СИВИЛЛА: финальный вопрос «Кто вы?»",
            "desc": "Прямой вход к 4-му вопросу для быстрой проверки лорных реакций, запрещённых слов и ачивок.",
            "init_kind": "ch5",
            "prepare": _prep_ch5_sibyl_final_only,
        },
        {
            "id": "ch5_bar_keypad",
            "tab": "puzzles",
            "chapter": "Глава 5 · Ур. 2",
            "tag": "3×4 Код 2039",
            "title": "Бар: кодовый замок подсобки",
            "desc": "Форма бармена и подсказка года основания Веритаса активны — тест орбитальной 3×4 кодовой панели (2039) с 3D-кейкапами и DTMF.",
            "init_kind": "ch5",
            "prepare": _prep_ch5_bar_keypad,
        },
        {
            "id": "ch5_library_terminal",
            "tab": "puzzles",
            "chapter": "Глава 5 · Ур. 2",
            "tag": "Артикулы",
            "title": "Библиотека: терминал архива",
            "desc": "Поиск скрытых статей по артикулам (4246, tl-15, tears, inert) и трекинг ачивки «Книжный Червь».",
            "init_kind": "ch5",
            "prepare": _prep_ch5_library_terminal,
        },
        {
            "id": "ch5_dorms_timepuzzle",
            "tab": "puzzles",
            "chapter": "Глава 5 · Ур. 2",
            "tag": "Тайм-пазл",
            "title": "Дормы: тайм-пазл (7 / 10 мин)",
            "desc": "Каюта персонала с накоплением минут, подслушиванием на 7-й минуте и скрытой ачивкой на 10-й минуте.",
            "init_kind": "ch5",
            "prepare": _prep_ch5_dorms_timepuzzle,
        },
        {
            "id": "ch5_chemlab_synth",
            "tab": "puzzles",
            "chapter": "Глава 5 · Ур. 3",
            "tag": "Инвентарь + Крафт",
            "title": "Химлаборатория: синтез Биомаркера",
            "desc": "Все 5 компонентов (Цито-В, Ген-Связь, Охладитель, Реагент-D, пробирка CMO) уже в инвентаре (M).",
            "init_kind": "ch5",
            "prepare": _prep_ch5_chemlab_synth,
        },
        {
            "id": "ch3_bouncer_chase",
            "tab": "puzzles",
            "chapter": "Глава 3 · Завод",
            "tag": "Погоня / Выбор",
            "title": "Глава 3: Погоня от вышибалы",
            "desc": "Развязка провокации вышибалы (3 ветки побега, Game Over и переключатель ачивки «Запретная тема» в инспекторе).",
            "init_kind": "ch3",
            "prepare": _prep_ch3_bouncer_chase,
        },
        {
            "id": "ch3_chemlab_keypad",
            "tab": "puzzles",
            "chapter": "Глава 3 · Завод",
            "tag": "3×4 Код 1984",
            "title": "Глава 3: Код химлаборатории",
            "desc": "Заводская потёртая 3×4 кодовая панель (1984) с реалистично затёртыми кейкапами 1/9/8/4, ретро-ЖК экраном, диодами и DTMF.",
            "init_kind": "ch3",
            "prepare": _prep_ch3_chemlab_keypad,
        },

        # --- Вкладка 3: Квест-хабы для сквозных проверок ---
        {
            "id": "ch5_hub_nexus",
            "tab": "hubs",
            "chapter": "Глава 5 · Ур. 4",
            "tag": "Цепочка A→B→C→D",
            "title": "Спутник «Нексус» (полный цикл)",
            "desc": "Приёмный отсек с нуля: проверка всей последовательности Коридоров A, B, C, таймера и Ядра СИВИЛЛЫ.",
            "init_kind": "ch5",
            "prepare": _prep_ch5_hub_nexus,
        },
        {
            "id": "ch5_hub_nexus_bc",
            "tab": "hubs",
            "chapter": "Глава 5 · Ур. 4",
            "tag": "Связка B→C (150с)",
            "title": "Спутник «Нексус»: забег B → C",
            "desc": "Коридор A уже пройден — сразу проверяем забег по плате B и генератору C на общем 150-секундном таймере.",
            "init_kind": "ch5",
            "prepare": _prep_ch5_hub_nexus_bc,
        },
        {
            "id": "ch5_hub_level2",
            "tab": "hubs",
            "chapter": "Глава 5 · Ур. 2",
            "tag": "Квест-хаб",
            "title": "Орбиталь, Уровень 2: Главный холл",
            "desc": "Свободный обход Бара, Библиотеки, Карго, Дормов, Часовни и Лифта с рабочим инвентарём (M).",
            "init_kind": "ch5",
            "prepare": _prep_ch5_hub_level2,
        },
        {
            "id": "ch5_hub_level3",
            "tab": "hubs",
            "chapter": "Глава 5 · Ур. 3",
            "tag": "Квест-хаб",
            "title": "Орбиталь, Уровень 3: Научный блок",
            "desc": "Свободный обход Медбея, Робототехники, Отдела Кадров, Отдела Исследований и Монорельса.",
            "init_kind": "ch5",
            "prepare": _prep_ch5_hub_level3,
        },
        {
            "id": "ch3_hub_factory",
            "tab": "hubs",
            "chapter": "Глава 3 · Завод",
            "tag": "Квест-хаб",
            "title": "Аномик: Главный холл завода",
            "desc": "Весь квест Главы 3 с нуля с корректной инициализацией всех переменных старта главы.",
            "init_kind": "ch3",
            "prepare": _prep_ch3_hub_factory,
        },
    ]

    ENTRIES_BY_ID = {e["id"]: e for e in MINIGAME_ENTRIES}

    def get_entry(entry_id):
        return ENTRIES_BY_ID.get(entry_id)

    def get_entries_for_tab(tab_id):
        return [e for e in MINIGAME_ENTRIES if e["tab"] == tab_id]

    def get_active_entry():
        cur_id = getattr(renpy.store, "_dev_sandbox_entry_id", None)
        return ENTRIES_BY_ID.get(cur_id)

    # -------------------------------------------------------------------------
    # Аудио-снимок и восстановление при выходе из песочницы
    # -------------------------------------------------------------------------
    def _snapshot_audio():
        snap = {
            "main_menu": bool(getattr(renpy.store, "main_menu", False)),
            "channels": {},
        }
        for ch in ("music", "ambient", "ambient1"):
            try:
                snap["channels"][ch] = renpy.music.get_playing(channel=ch)
            except Exception:
                snap["channels"][ch] = None
        return snap

    def _restore_audio(snap):
        for ch in ("sound", "voice", "ambient", "ambient1"):
            try:
                renpy.music.stop(channel=ch, fadeout=0.15)
            except Exception:
                pass

        if snap.get("main_menu", False):
            play_mm = getattr(renpy.store, "play_main_menu_music", None)
            if callable(play_mm):
                try:
                    play_mm()
                    return
                except Exception:
                    pass

        for ch, track in snap.get("channels", {}).items():
            try:
                if track:
                    renpy.music.play(track, channel=ch, loop=True, if_changed=True)
                else:
                    renpy.music.stop(channel=ch, fadeout=0.15)
            except Exception:
                pass

    # -------------------------------------------------------------------------
    # Управление паузой 150-секундного таймера при открытии окна лаунчера (F9)
    # -------------------------------------------------------------------------
    def on_launcher_show():
        global _paused_timer_remaining
        st = renpy.store
        if getattr(st, "_dev_sandbox_active", False) and getattr(st, "ch5_satellite_timer_active", False):
            try:
                elapsed = renpy.time.time() - float(getattr(st, "ch5_satellite_timer_start", renpy.time.time()))
                duration = float(getattr(st, "ch5_satellite_timer_duration", getattr(st, "NEXUS_TIMER_DURATION", 150.0)))
                _paused_timer_remaining = max(0.5, duration - elapsed)
                st.ch5_satellite_timer_active = False
            except Exception:
                _paused_timer_remaining = None

    def on_launcher_hide():
        global _paused_timer_remaining
        st = renpy.store
        if _paused_timer_remaining is not None and getattr(st, "_dev_sandbox_active", False):
            try:
                duration = float(getattr(st, "ch5_satellite_timer_duration", getattr(st, "NEXUS_TIMER_DURATION", 150.0)))
                st.ch5_satellite_timer_start = renpy.time.time() - (duration - _paused_timer_remaining)
                st.ch5_satellite_timer_active = True
            except Exception:
                pass
        _paused_timer_remaining = None

    # -------------------------------------------------------------------------
    # Главный изолированный цикл запуска / переключения / выхода
    # -------------------------------------------------------------------------
    def start_session(entry_id, overrides=None):
        """
        Запускает мини-игру в чистом Replay-контексте.
        Если песочница уже активна — планирует переключение и чисто завершает
        текущий Replay-контекст (без вложенных контекстов и без jump).
        """
        global session_active, pending_next, _paused_timer_remaining

        if not renpy.config.developer:
            return None

        if entry_id not in ENTRIES_BY_ID:
            renpy.notify("DEV: Неизвестный ID мини-игры: {}".format(entry_id))
            return None

        req = {"id": entry_id, "overrides": dict(overrides or {})}

        # Уже внутри песочницы -> чистый teardown + перезаход в новой итерации
        if getattr(renpy.store, "_dev_sandbox_active", False) or session_active:
            _paused_timer_remaining = None
            pending_next = req
            if renpy.get_screen("dev_minigame_launcher"):
                renpy.hide_screen("dev_minigame_launcher")
            renpy.end_replay()
            return None

        # Вход снаружи (Main Menu / Настройки / Пауза / Активная глава)
        if renpy.get_screen("dev_minigame_launcher"):
            renpy.hide_screen("dev_minigame_launcher")

        saved_audio = _snapshot_audio()
        session_active = True
        pending_next = None
        next_req = req

        try:
            while next_req is not None:
                pending_next = None
                _paused_timer_remaining = None
                cur_id = next_req["id"]
                cur_overrides = dict(next_req.get("overrides") or {})

                renpy.call_replay(
                    "_dev_minigame_sandbox_entry",
                    scope={
                        "_dev_sandbox_active": True,
                        "_dev_sandbox_entry_id": cur_id,
                        "_dev_sandbox_overrides": cur_overrides,
                        "_rollback": False,
                    },
                )
                next_req = pending_next
        finally:
            pending_next = None
            _paused_timer_remaining = None
            session_active = False
            _restore_audio(saved_audio)
            try:
                renpy.restart_interaction()
            except Exception:
                pass

        return None

    def restart_current():
        cur_id = getattr(renpy.store, "_dev_sandbox_entry_id", None)
        cur_ovr = getattr(renpy.store, "_dev_sandbox_overrides", None)
        if cur_id:
            start_session(cur_id, cur_ovr)

    def exit_sandbox():
        global pending_next, _paused_timer_remaining
        _paused_timer_remaining = None
        pending_next = None
        if renpy.get_screen("dev_minigame_launcher"):
            renpy.hide_screen("dev_minigame_launcher")
        if getattr(renpy.store, "_in_replay", False):
            renpy.end_replay()

    # -------------------------------------------------------------------------
    # Опции и переключатели лаунчера / HUD
    # -------------------------------------------------------------------------
    def set_tab(tab_id):
        global active_tab
        active_tab = tab_id
        renpy.restart_interaction()

    def toggle_skip_intro():
        global skip_intro
        skip_intro = not skip_intro
        renpy.restart_interaction()

    def toggle_safe_achievements():
        global safe_achievements
        safe_achievements = not safe_achievements
        renpy.restart_interaction()

    def toggle_gamma_with_timer():
        global gamma_with_timer
        gamma_with_timer = not gamma_with_timer
        renpy.restart_interaction()

    def toggle_spoilers():
        global show_spoilers
        show_spoilers = not show_spoilers
        renpy.restart_interaction()

    def toggle_hud_expanded():
        global hud_expanded
        hud_expanded = not hud_expanded
        renpy.restart_interaction()

    # -------------------------------------------------------------------------
    # Интерактивные инструменты отладки в HUD (действуют только в песочнице)
    # -------------------------------------------------------------------------
    def timer_add_seconds(delta=30.0):
        st = renpy.store
        if not getattr(st, "_dev_sandbox_active", False):
            return
        if getattr(st, "ch5_satellite_timer_active", False):
            st.ch5_satellite_timer_start = float(st.ch5_satellite_timer_start) + float(delta)
            renpy.notify("DEV: Таймер Нексуса +{}с".format(int(delta)))
            renpy.restart_interaction()

    def timer_set_remaining(seconds=5.0):
        st = renpy.store
        if not getattr(st, "_dev_sandbox_active", False):
            return
        duration = float(getattr(st, "ch5_satellite_timer_duration", getattr(st, "NEXUS_TIMER_DURATION", 150.0)))
        st.ch5_satellite_timer_duration = duration
        st.ch5_satellite_timer_start = renpy.time.time() - (duration - float(seconds))
        st.ch5_satellite_timer_active = True
        if not renpy.get_screen("global_satellite_timer_screen"):
            renpy.show_screen("global_satellite_timer_screen")
        renpy.notify("DEV: Остаток таймера выставлен на {}с".format(seconds))
        renpy.restart_interaction()

    def timer_stop():
        st = renpy.store
        if not getattr(st, "_dev_sandbox_active", False):
            return
        st.ch5_satellite_timer_active = False
        if renpy.get_screen("global_satellite_timer_screen"):
            renpy.hide_screen("global_satellite_timer_screen")
        renpy.notify("DEV: Таймер Нексуса остановлен")
        renpy.restart_interaction()

    def hydraulic_set_near_solution():
        st = renpy.store
        if not getattr(st, "_dev_sandbox_active", False):
            return
        st.ch5_clock_hours = 3
        st.ch5_clock_minutes = 13
        renpy.notify("DEV: Выставлено 3:13 (313 PSI) — один клик +1 до победы")
        renpy.restart_interaction()

    def toggle_hop_ticket_correct():
        st = renpy.store
        if not getattr(st, "_dev_sandbox_active", False):
            return
        st.ch5_hop_ticket_correct = not getattr(st, "ch5_hop_ticket_correct", True)
        renpy.restart_interaction()

    def toggle_ch3_daughter_flag():
        st = renpy.store
        if not getattr(st, "_dev_sandbox_active", False):
            return
        st.bouncer_provoked_by_daughter = not getattr(st, "bouncer_provoked_by_daughter", False)
        renpy.restart_interaction()

    def grant_ch5_all_items():
        st = renpy.store
        if not getattr(st, "_dev_sandbox_active", False):
            return
        for item_name in (
            "Item_MaintenanceKeycard",
            "Item_ChargedBattery",
            "Item_BartenderUniform",
            "Item_BlankChip",
            "Item_ReagentA",
            "Item_ReagentB",
            "Item_Coolant",
            "Item_BioSpray",
            "Item_AdminChip",
            "Item_ReagentD",
            "Item_Mop",
            "Item_EmptySpray",
        ):
            _silent_give_item(item_name)
        st.inventory_allowed = True
        renpy.notify("DEV: Все квестовые предметы Главы 5 выданы в инвентарь (M)")
        renpy.restart_interaction()

    # -------------------------------------------------------------------------
    # Живые диагностические строки для шторки инспектора
    # -------------------------------------------------------------------------
    def get_live_debug_lines():
        st = renpy.store
        entry_id = getattr(st, "_dev_sandbox_entry_id", "")
        lines = []

        if entry_id == "ch5_robotics_hydraulic":
            eng_h = getattr(st, "_ch5_hydraulic_engine", None)
            if eng_h is not None:
                tgt, tol, _ = eng_h.stage_spec()
                lines.append(("Этап / Цель", "{}/3  ({:.0f} ± {:.0f} PSI)".format(eng_h.stage, tgt, tol)))
                lines.append(("Давление / Целостность", "{:.1f} PSI  |  {}%".format(eng_h.psi, int(round(eng_h.integrity)))))
                lines.append(("Нагрев демпфера", "{}%{}".format(int(round(eng_h.damper_heat)), " (ПЕРЕГРЕВ)" if eng_h.damper_overheated else "")))
                if show_spoilers:
                    lines.append(("Профиль стенда", "Дрейф {:+.0f} · Волна {:.2f} Гц".format(eng_h.leak_accel, eng_h.wave_freq)))

        elif entry_id == "ch5_hop_bulls_cows":
            lines.append(("Талон / Текущий", "{} / {}".format(
                getattr(st, "ch5_hop_ticket", "—"),
                getattr(st, "ch5_hop_current_ticket", "—")
            )))
            lines.append(("Попыток ввода", str(getattr(st, "ch5_hop_guess_count", 0))))
            lines.append(("Тема талона верна", "Да" if getattr(st, "ch5_hop_ticket_correct", True) else "Нет (тест А-38)"))
            if show_spoilers:
                lines.append(("PIN (спойлер)", str(getattr(st, "ch5_hop_pin", "—"))))

        elif entry_id == "ch5_nexus_alpha":
            rnd = getattr(st, "ch5_alpha_current_round", 0)
            lines.append(("Раунд", "{}/5".format(min(5, rnd + 1))))
            if show_spoilers:
                rounds = getattr(st, "ch5_alpha_rounds", None)
                if rounds and 0 <= rnd < len(rounds):
                    ans = renpy.translate_string(rounds[rnd]["correct"])
                    lines.append(("Буква (спойлер)", ans))
                pat = getattr(st, "ch5_alpha_correct_pattern", None)
                if pat:
                    lines.append(("Правило (спойлер)", renpy.translate_string(pat)))

        elif entry_id in ("ch5_nexus_beta", "ch5_hub_nexus", "ch5_hub_nexus_bc"):
            lines.append(("Стойки A / B / C", "{} / {} / {}".format(
                "OK" if getattr(st, "ch5_corridor_alpha_solved", False) else "—",
                "OK" if getattr(st, "ch5_corridor_beta_solved", False) else "—",
                "OK" if getattr(st, "ch5_corridor_gamma_solved", False) else "—",
            )))
            eng_b = getattr(st, "_ch5_logic_engine", None)
            if eng_b is not None:
                c_idx = int(getattr(st, "ch5_logic_cascade", 1))
                lines.append(("Каскад платы B", "{}/3{}".format(c_idx, " (Фаза {})".format(eng_b.phase) if c_idx == 3 else "")))
                lines.append(("Статус КЗ / Готово", "{} / {}".format(
                    "АВАРИЯ КЗ" if getattr(st, "ch5_logic_kz", False) else "норма",
                    "OK" if getattr(st, "ch5_logic_ready", False) else "нет",
                )))
                if show_spoilers:
                    lines.append(("Решение B (спойлер)", eng_b.get_spoiler_summary()))

        elif entry_id == "ch5_nexus_logic_tutorial":
            lines.append(("Шаг тренажёра", "{}/3".format(int(getattr(st, "ch5_logic_tut_step", 1)))))
            lines.append(("Статус шага", "OK" if getattr(st, "ch5_logic_tut_ready", False) else "не собран"))

        elif entry_id == "ch5_nexus_gamma":
            t_idx = int(getattr(st, "ch5_dbd_tumbler", 1))
            t_names = {1: "1/3 Classic", 2: "2/3 Glyph", 3: "3/3 Wiggle"}
            lines.append(("Тумблер", t_names.get(t_idx, "1/3 Classic")))
            lines.append(("Заряд генератора", "{}%".format(getattr(st, "ch5_dbd_progress", 0))))
            lines.append(("Скорость / Overdrive", "{:.2f}x  ({:.1f}с)".format(
                float(getattr(st, "ch5_dbd_speed_mult", 1.0)),
                float(getattr(st, "ch5_dbd_overdrive_rem", 0.0)),
            )))
            req_p = int(getattr(st, "ch5_dbd_required_perfects", 6))
            lines.append(("Perfect / Good / Miss", "{} (цель {}+) / {} / {}".format(
                int(getattr(st, "ch5_dbd_perfect_hits", 0)),
                req_p,
                int(getattr(st, "ch5_dbd_good_hits", 0)),
                int(getattr(st, "ch5_dbd_miss_count", 0)),
            )))
            lines.append(("Сбросы таймера", "Были" if getattr(st, "ch5_generators_failed_occurred", False) else "Нет (ачивка OK)"))

        elif entry_id in ("ch5_sibyl_quiz", "ch5_sibyl_final_only"):
            q_idx = getattr(st, "ch5_ai_current_question", 0)
            lines.append(("Вопрос", "{}/4".format(min(4, q_idx + 1))))
            lines.append(("Подсказка использована", "Да" if getattr(st, "ch5_sibyl_hint_used", False) else "Нет"))
            if show_spoilers:
                cur_q = getattr(st, "ch5_current_q", None)
                if entry_id == "ch5_sibyl_quiz" and isinstance(cur_q, dict) and q_idx < 3:
                    ans_list = cur_q.get("answers", [])
                    if ans_list:
                        lines.append(("Ответ (спойлер)", renpy.translate_string(ans_list[0][1])))
                else:
                    lines.append(("Лор-имена (спойлер)", "неон, хошико, вакуум, акане, селестия"))

        elif entry_id == "ch5_bar_keypad":
            lines.append(("Подсобка", "Открыта" if getattr(st, "ch5_bar_unlocked", False) else "Закрыта"))
            if show_spoilers:
                lines.append(("Код подсобки (спойлер)", "2039"))

        kp_eng = getattr(st, "_keypad_engine", None)
        if kp_eng is not None:
            lines.append(("3×4 Панель / Скин", "{} ({})".format(kp_eng.mode, kp_eng.skin)))
            lines.append(("Буфер ввода", kp_eng.buffer if kp_eng.buffer else "—"))
            if show_spoilers:
                lines.append(("Верный код (спойлер)", str(kp_eng.target_code)))
            if show_spoilers:
                lines.append(("Код (спойлер)", "2039"))

        elif entry_id == "ch5_library_terminal":
            if show_spoilers:
                lines.append(("Артикулы (спойлер)", "4246, tl-15, tears, inert"))

        elif entry_id == "ch5_dorms_timepuzzle":
            lines.append(("Минут в каюте", "{} (событие: 7, ачивка: 10)".format(getattr(st, "ch5_dorms_time", 0))))

        elif entry_id == "ch3_bouncer_chase":
            lines.append(("Триггер дочери", "ВКЛ (тест ачивки)" if getattr(st, "bouncer_provoked_by_daughter", False) else "выкл"))
            if show_spoilers:
                lines.append(("Выживание (спойлер)", "Вариант 2: к шкафчику"))

        elif entry_id == "ch3_chemlab_keypad":
            lines.append(("Дверь химлаб.", "Открыта" if getattr(st, "chemlab_door_unlocked", False) else "Закрыта"))
            if show_spoilers:
                lines.append(("Код (спойлер)", "1984"))

        # Общий индикатор таймера Нексуса (если активен)
        if getattr(st, "ch5_satellite_timer_active", False):
            try:
                elapsed = renpy.time.time() - float(st.ch5_satellite_timer_start)
                rem = max(0.0, float(st.ch5_satellite_timer_duration) - elapsed)
                lines.append(("Таймер Нексуса", "{:.1f} сек.".format(rem)))
            except Exception:
                pass

        return lines

    def is_muting_achievements():
        return (
            renpy.config.developer
            and bool(safe_achievements)
            and bool(getattr(renpy.store, "_dev_sandbox_active", False))
        )


# ==============================================================================
# Регистрация глобального dev-оверлея, консольных хелперов и перехвата ачивок
# ==============================================================================
init 2 python:
    if config.developer:
        if "dev_minigame_sandbox_hud" not in config.always_shown_screens:
            config.always_shown_screens.append("dev_minigame_sandbox_hud")

        # Хелперы для консоли разработчика (Shift+O)
        def open_minigame_launcher():
            if config.developer:
                renpy.show_screen("dev_minigame_launcher")

        def test_minigame(entry_id):
            if config.developer:
                dev_minigames.start_session(entry_id)

        # Reload-safe перехват хуков достижений на время безопасного теста в песочнице
        def _dev_wrap_ach_hook(func_name, label_prefix):
            orig = getattr(store, func_name, None)
            if orig is None:
                return
            if getattr(orig, "_dev_sandbox_wrapped", False):
                return
            dev_minigames._orig_hooks[func_name] = orig

            def _wrapped(*args, **kwargs):
                if dev_minigames.is_muting_achievements():
                    target_id = args[0] if args else "?"
                    extra = ""
                    if func_name == "grant_achievement":
                        ach_obj = getattr(store, "get_achievement", lambda x: None)(target_id)
                        if ach_obj is not None:
                            try:
                                extra = " («{}»)".format(ach_obj.get_display_name())
                            except Exception:
                                pass
                    renpy.notify("SANDBOX • {}: {}{}".format(label_prefix, target_id, extra))
                    return None
                return dev_minigames._orig_hooks[func_name](*args, **kwargs)

            _wrapped._dev_sandbox_wrapped = True
            setattr(store, func_name, _wrapped)

        _dev_wrap_ach_hook("grant_achievement", "Ачивка")
        _dev_wrap_ach_hook("add_achievement_progress", "Прогресс ачивки")
        _dev_wrap_ach_hook("set_achievement_progress", "Прогресс ачивки")
        _dev_wrap_ach_hook("track_failure", "Счётчик неудач")
        _dev_wrap_ach_hook("track_library_book", "Книга архива")


# ==============================================================================
# Изолированная точка входа песочницы (исполняется внутри renpy.call_replay)
# ==============================================================================
label _dev_minigame_sandbox_entry:
    if not config.developer:
        $ renpy.end_replay()

    stop music
    stop sound
    stop ambient
    stop ambient1
    stop voice

    $ _dev_entry = dev_minigames.get_entry(getattr(store, "_dev_sandbox_entry_id", None))
    if _dev_entry is None:
        $ renpy.end_replay()

    if _dev_entry["init_kind"] == "ch5":
        call ch5_quest_init from _call_dev_sandbox_ch5_quest_init
    elif _dev_entry["init_kind"] == "ch3":
        $ dev_minigames._init_ch3_defaults()

    $ _dev_overrides = getattr(store, "_dev_sandbox_overrides", {}) or {}
    $ _dev_direct = _dev_overrides.get("skip_intro", dev_minigames.skip_intro)
    $ _dev_launch = _dev_entry["prepare"](_dev_direct)
    $ _dev_bg = _dev_launch.get("bg")
    $ _dev_target = _dev_launch.get("label")

    if _dev_bg:
        scene expression _dev_bg

    if _dev_launch.get("show_timer", False):
        show screen global_satellite_timer_screen

    if _dev_target and renpy.has_label(_dev_target):
        jump expression _dev_target

    $ renpy.end_replay()
    return


# ==============================================================================
# Глобальный слушатель хоткея (F9 / Alt+M) + Плавающий Dev Sandbox HUD
# ==============================================================================
screen dev_minigame_sandbox_hud():
    if config.developer:
        zorder 460

        key "K_F9" action ToggleScreen("dev_minigame_launcher")
        key "alt_K_m" action ToggleScreen("dev_minigame_launcher")

        if getattr(store, "_dev_sandbox_active", False):
            $ _hud_entry = dev_minigames.get_active_entry()
            $ _hud_title = _hud_entry["title"] if _hud_entry else "Песочница"
            $ _hud_id = _hud_entry["id"] if _hud_entry else ""
            $ _hud_expanded = dev_minigames.hud_expanded

            if _hud_expanded:
                timer 0.25 action Function(renpy.restart_interaction) repeat True

            vbox:
                align (0.01, 0.012)
                spacing 6

                # Компактная верхняя капсула управления
                frame:
                    background Solid("#091326e6")
                    padding (12, 6)
                    xalign 0.0

                    hbox:
                        spacing 8
                        yalign 0.5

                        frame:
                            background Solid("#163561f0")
                            padding (8, 3)
                            yalign 0.5
                            text "DEV SANDBOX" font UI_FONT_BOLD size 13 color UI_ACCENT_ICE

                        text _hud_title font UI_FONT_SEMIBOLD size 15 color UI_TEXT_PRIMARY yalign 0.5 substitute False

                        textbutton "↻":
                            style "twilight_mini_btn"
                            ysize 30
                            xsize 34
                            padding (0, 0)
                            text_size 16
                            tooltip "Перезапустить текущую мини-игру с чистого состояния"
                            action Function(dev_minigames.restart_current)

                        textbutton "Мини-игры (F9)":
                            style "twilight_mini_btn"
                            ysize 30
                            padding (10, 2)
                            text_size 14
                            tooltip "Переключиться на другую мини-игру"
                            action ToggleScreen("dev_minigame_launcher")

                        textbutton ("Инспектор ▲" if _hud_expanded else "Инспектор ▼"):
                            style "twilight_mini_btn"
                            ysize 30
                            padding (10, 2)
                            text_size 14
                            selected _hud_expanded
                            tooltip "Показать/скрыть отладочные переменные, спойлеры и контролы таймера"
                            action Function(dev_minigames.toggle_hud_expanded)

                        textbutton "✕ Выход":
                            style "twilight_button_danger"
                            xsize 104
                            ysize 30
                            padding (8, 2)
                            text_size 14
                            tooltip "Закрыть песочницу и вернуться в исходную точку без изменений"
                            action Function(dev_minigames.exit_sandbox)

                # Раскрываемая шторка отладочного инспектора
                if _hud_expanded:
                    frame:
                        background Solid("#091326f2")
                        padding (14, 12)
                        xsize 430
                        xalign 0.0

                        vbox:
                            spacing 8
                            xfill True

                            hbox:
                                xfill True
                                yalign 0.5
                                text "Отладка состояния" font UI_FONT_BOLD size 15 color UI_ACCENT_ICE yalign 0.5
                                textbutton ("Спойлеры: ВКЛ" if dev_minigames.show_spoilers else "Спойлеры: ВЫКЛ"):
                                    style "twilight_mini_btn"
                                    xalign 1.0
                                    ysize 28
                                    padding (10, 2)
                                    text_size 13
                                    selected dev_minigames.show_spoilers
                                    action Function(dev_minigames.toggle_spoilers)

                            frame:
                                background Solid(UI_DIVIDER_COLOR)
                                xfill True
                                ysize 1
                                padding (0, 0)

                            $ _dbg_lines = dev_minigames.get_live_debug_lines()
                            if _dbg_lines:
                                for _k, _v in _dbg_lines:
                                    hbox:
                                        xfill True
                                        spacing 10
                                        text (_k + ":") font UI_FONT_MEDIUM size 14 color UI_TEXT_MUTED substitute False
                                        text _v font UI_FONT_SEMIBOLD size 14 color UI_TEXT_PRIMARY xalign 1.0 text_align 1.0 substitute False
                            else:
                                text "Специфичных переменных для текущего экрана нет." font UI_FONT_BODY size 13 color UI_TEXT_MUTED

                            # Контекстные dev-кнопки под конкретную мини-игру
                            if _hud_id == "ch5_robotics_hydraulic" and renpy.get_screen("ch5_hydraulic_puzzle_screen"):
                                frame:
                                    background Solid(UI_DIVIDER_COLOR)
                                    xfill True
                                    ysize 1
                                    padding (0, 0)
                                text "Отладка гидравлики (314 PSI):" font UI_FONT_MEDIUM size 13 color UI_TEXT_MUTED
                                hbox:
                                    spacing 6
                                    xfill True
                                    textbutton "Этап I":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_hydraulic_dev_stage, 1)
                                    textbutton "Этап II":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_hydraulic_dev_stage, 2)
                                    textbutton "Этап III":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_hydraulic_dev_stage, 3)
                                hbox:
                                    spacing 6
                                    xfill True
                                    textbutton "Тест Game Over":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_hydraulic_dev_shatter)
                                    textbutton "Сразу победа":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_hydraulic_dev_win)

                            if _hud_id == "ch5_hop_bulls_cows":
                                frame:
                                    background Solid(UI_DIVIDER_COLOR)
                                    xfill True
                                    ysize 1
                                    padding (0, 0)
                                textbutton "Переключить тему талона (верная / А-38)":
                                    style "twilight_mini_btn"
                                    xfill True
                                    ysize 30
                                    text_size 13
                                    action Function(dev_minigames.toggle_hop_ticket_correct)

                            if renpy.get_screen("keypad_modal_screen"):
                                frame:
                                    background Solid(UI_DIVIDER_COLOR)
                                    xfill True
                                    ysize 1
                                    padding (0, 0)
                                text "Отладка 3×4 кодовой панели:" font UI_FONT_MEDIUM size 13 color UI_TEXT_MUTED
                                textbutton "Ввести верный код (Авто)":
                                    style "twilight_mini_btn"
                                    xfill True
                                    ysize 30
                                    text_size 13
                                    action Function(keypad_dev_autofill)

                            if _hud_id == "ch3_bouncer_chase":
                                frame:
                                    background Solid(UI_DIVIDER_COLOR)
                                    xfill True
                                    ysize 1
                                    padding (0, 0)
                                textbutton "Переключить флаг дочери (ачивка «Запретная тема»)":
                                    style "twilight_mini_btn"
                                    xfill True
                                    ysize 30
                                    text_size 13
                                    action Function(dev_minigames.toggle_ch3_daughter_flag)

                            if _hud_id in ("ch5_nexus_beta", "ch5_hub_nexus", "ch5_hub_nexus_bc") and renpy.get_screen("ch5_lever_puzzle_screen"):
                                frame:
                                    background Solid(UI_DIVIDER_COLOR)
                                    xfill True
                                    ysize 1
                                    padding (0, 0)
                                text "Отладка логической платы B:" font UI_FONT_MEDIUM size 13 color UI_TEXT_MUTED
                                hbox:
                                    spacing 6
                                    xfill True
                                    textbutton "Каскад I":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_logic_dev_jump, 1)
                                    textbutton "Каскад II":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_logic_dev_jump, 2)
                                    textbutton "Каскад III":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_logic_dev_jump, 3)
                                hbox:
                                    spacing 6
                                    xfill True
                                    textbutton "Новая схема":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_logic_dev_reroll)
                                    textbutton "Авто-сборка":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_logic_dev_autosolve)

                            if _hud_id == "ch5_nexus_gamma":
                                frame:
                                    background Solid(UI_DIVIDER_COLOR)
                                    xfill True
                                    ysize 1
                                    padding (0, 0)
                                text "Переключение тумблеров DbD-генератора:" font UI_FONT_MEDIUM size 13 color UI_TEXT_MUTED
                                hbox:
                                    spacing 6
                                    xfill True
                                    textbutton "Т1 (0%)":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_dbd_dev_jump, 0.0)
                                    textbutton "Т2 Glyph":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_dbd_dev_jump, 34.0)
                                    textbutton "Т3 Wiggle":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_dbd_dev_jump, 67.0)
                                    textbutton "96%":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_dbd_dev_jump, 96.0)

                            if renpy.get_screen("ch5_logic_tutorial_screen"):
                                frame:
                                    background Solid(UI_DIVIDER_COLOR)
                                    xfill True
                                    ysize 1
                                    padding (0, 0)
                                text "Отладка тренажёра Такахаши:" font UI_FONT_MEDIUM size 13 color UI_TEXT_MUTED
                                hbox:
                                    spacing 6
                                    xfill True
                                    textbutton "Шаг 1":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_logic_tutorial_dev_jump, 1)
                                    textbutton "Шаг 2":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_logic_tutorial_dev_jump, 2)
                                    textbutton "Шаг 3":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_logic_tutorial_dev_jump, 3)
                                    textbutton "Авто":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 12
                                        action Function(ch5_logic_tutorial_dev_autosolve)

                            if _hud_id in ("ch5_nexus_beta", "ch5_nexus_gamma", "ch5_hub_nexus", "ch5_hub_nexus_bc"):
                                frame:
                                    background Solid(UI_DIVIDER_COLOR)
                                    xfill True
                                    ysize 1
                                    padding (0, 0)
                                text "Управление 150с таймером Нексуса:" font UI_FONT_MEDIUM size 13 color UI_TEXT_MUTED
                                hbox:
                                    spacing 6
                                    xfill True
                                    textbutton "+30с":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 13
                                        action Function(dev_minigames.timer_add_seconds, 30.0)
                                    textbutton "Оставить 5с":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 13
                                        action Function(dev_minigames.timer_set_remaining, 5.0)
                                    textbutton "Стоп":
                                        style "twilight_mini_btn"
                                        xfill True
                                        ysize 28
                                        text_size 13
                                        action Function(dev_minigames.timer_stop)

                            if _hud_entry and _hud_entry.get("init_kind") == "ch5":
                                frame:
                                    background Solid(UI_DIVIDER_COLOR)
                                    xfill True
                                    ysize 1
                                    padding (0, 0)
                                textbutton "Выдать все квестовые предметы Гл. 5 (M)":
                                    style "twilight_mini_btn"
                                    xfill True
                                    ysize 30
                                    text_size 13
                                    action Function(dev_minigames.grant_ch5_all_items)

                            hbox:
                                xfill True
                                text ("Ачивки: БЕЗОПАСНЫЙ ТЕСТ" if dev_minigames.safe_achievements else "Ачивки: ПИШУТСЯ В PERSISTENT"):
                                    font UI_FONT_BOLD
                                    size 12
                                    color (UI_STATUS_OK if dev_minigames.safe_achievements else UI_STATUS_WARN)


# ==============================================================================
# Модальный экран выбора мини-игр (стиль «Сумеречная гортензия»)
# ==============================================================================
screen dev_minigame_launcher():
    if config.developer:
        modal True
        zorder 470

        on "show" action Function(dev_minigames.on_launcher_show)
        on "hide" action Function(dev_minigames.on_launcher_hide)

        $ _in_sb = bool(getattr(store, "_dev_sandbox_active", False))
        $ _cur_id = getattr(store, "_dev_sandbox_entry_id", None) if _in_sb else None
        $ _cur_tab = dev_minigames.active_tab
        $ _entries = dev_minigames.get_entries_for_tab(_cur_tab)

        add Solid("#050b18dd")
        key "game_menu" action Hide("dev_minigame_launcher")
        key "K_F9" action Hide("dev_minigame_launcher")
        key "alt_K_m" action Hide("dev_minigame_launcher")

        fixed:
            align (0.5, 0.5)
            xsize 1360
            ysize 900

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (36, 26)

                vbox:
                    spacing 14
                    xfill True
                    yfill True

                    # Шапка окна
                    hbox:
                        xfill True
                        yalign 0.5
                        vbox:
                            spacing 2
                            text "DEV: Навигатор мини-игр (Песочница)" style "twilight_title_text" size 32 text_align 0.0
                            if _in_sb:
                                text "Изолированный Replay-контекст активен • Переключение и перезапуск без повреждения игры" style "twilight_hint_text" size 16 color UI_STATUS_OK
                            else:
                                text "Безопасный запуск без jump • Стек вызовов, сохранения и откат текущей игры не затрагиваются (F9)" style "twilight_hint_text" size 16

                        hbox:
                            spacing 10
                            xalign 1.0
                            yalign 0.5
                            if _in_sb:
                                textbutton "Выйти из песочницы":
                                    action Function(dev_minigames.exit_sandbox)
                                    style "twilight_button_danger"
                                    xsize 220
                                    ysize 44
                            textbutton ("Продолжить" if _in_sb else "Закрыть"):
                                action Hide("dev_minigame_launcher")
                                style "twilight_button_secondary"
                                xsize 170
                                ysize 44

                    use ui_section_divider()

                    # Панель вкладок и глобальных опций запуска
                    hbox:
                        xfill True
                        spacing 12
                        yalign 0.5

                        hbox:
                            spacing 8
                            yalign 0.5
                            for _tid, _tlabel in (
                                ("minigames", "Мини-игры (6)"),
                                ("puzzles", "Коды и головоломки (8)"),
                                ("hubs", "Квест-хабы (5)"),
                            ):
                                textbutton _tlabel:
                                    style "twilight_tab_btn"
                                    ysize 42
                                    selected (_cur_tab == _tid)
                                    action Function(dev_minigames.set_tab, _tid)

                        hbox:
                            xalign 1.0
                            spacing 8
                            yalign 0.5

                            button:
                                style "twilight_chip_btn"
                                ysize 42
                                padding (12, 6)
                                selected dev_minigames.skip_intro
                                tooltip "Запускать сразу экран/механику без вводных диалогов"
                                action Function(dev_minigames.toggle_skip_intro)
                                text ("Сразу к механике: ВКЛ" if dev_minigames.skip_intro else "Сразу к механике: ВЫКЛ") style "twilight_chip_text" size 15

                            button:
                                style "twilight_chip_btn"
                                ysize 42
                                padding (12, 6)
                                selected dev_minigames.safe_achievements
                                tooltip "Блокировать запись ачивок в persistent во время теста и показывать SANDBOX-уведомления"
                                action Function(dev_minigames.toggle_safe_achievements)
                                text ("Ачивки: БЕЗОПАСНО" if dev_minigames.safe_achievements else "Ачивки: В PERSISTENT") style "twilight_chip_text" size 15

                    # Сетка карточек мини-игр (2 колонки, прокрутка)
                    vpgrid:
                        cols 2
                        spacing 14
                        xfill True
                        yfill True
                        scrollbars "vertical"
                        mousewheel True
                        draggable True

                        for _item in _entries:
                            $ _is_current = (_cur_id == _item["id"])
                            frame:
                                style ("twilight_card_ok" if _is_current else "twilight_card")
                                xsize 620
                                yminimum 184
                                padding (18, 14)

                                vbox:
                                    spacing 8
                                    xfill True

                                    # Бейджи главы и типа
                                    hbox:
                                        xfill True
                                        spacing 8
                                        yalign 0.5

                                        frame:
                                            background Solid(UI_STATUS_INFO_BG)
                                            padding (8, 3)
                                            text _item["chapter"] font UI_FONT_BOLD size 13 color UI_ACCENT_ICE

                                        frame:
                                            background Solid("#1c2b48ee")
                                            padding (8, 3)
                                            text _item["tag"] font UI_FONT_MEDIUM size 13 color UI_TEXT_SECONDARY

                                        if _is_current:
                                            frame:
                                                xalign 1.0
                                                background Solid(UI_STATUS_OK_BG)
                                                padding (8, 3)
                                                text "АКТИВНА" font UI_FONT_BOLD size 13 color UI_STATUS_OK

                                    text _item["title"] style "twilight_card_title" size 20 substitute False
                                    text _item["desc"] style "twilight_card_desc" size 15 color UI_TEXT_MUTED substitute False

                                    hbox:
                                        xfill True
                                        spacing 8
                                        yalign 1.0

                                        if _item["id"] == "ch5_nexus_gamma":
                                            button:
                                                style "twilight_mini_btn"
                                                ysize 36
                                                padding (10, 4)
                                                selected dev_minigames.gamma_with_timer
                                                tooltip "Запустить DbD-генератор с уже тикающим 150-секундным таймером"
                                                action Function(dev_minigames.toggle_gamma_with_timer)
                                                text ("+ Таймер 150с: ВКЛ" if dev_minigames.gamma_with_timer else "+ Таймер 150с: ВЫКЛ") style "twilight_mini_btn_text" size 14

                                        hbox:
                                            xalign 1.0
                                            spacing 8

                                            button:
                                                style "twilight_mini_btn"
                                                ysize 36
                                                padding (12, 4)
                                                tooltip "Запустить с самого начала сцены (включая вводный текст)"
                                                action Function(dev_minigames.start_session, _item["id"], {"skip_intro": False})
                                                text "Полная сцена" style "twilight_mini_btn_text" size 14

                                            button:
                                                style "twilight_button_ok"
                                                xsize 160
                                                ysize 36
                                                padding (12, 4)
                                                action Function(dev_minigames.start_session, _item["id"])
                                                text ("Перезапустить" if _is_current else "Запустить") style "twilight_button_ok_text" size 15
