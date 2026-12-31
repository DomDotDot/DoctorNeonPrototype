# --- КОРИДОР B: МОДУЛЬ ЛОГИКИ (3-каскадная сигнальная плата + ТАЙМЕР 150с) ---
# Логика 3-каскадной логической платы (ch5_logic_init, screen ch5_lever_puzzle_screen)
# вынесена в game/modules/minigames/ch5_logic_board.rpy.

label ch5_corridor_beta:
    scene ch05_bg24_v01 with dissolve

    if ch5_corridor_beta_solved:
        narrator "Стойка B гудит ровно. Все три логических каскада на плате замкнуты, затворы открыты."
        jump ch5_satellite_reception_menu

    narrator """
        Коридор B — Модуль Логики.

        Узкий технический проход с распахнутой сервисной стойкой на стене. Вместо обычных рубильников внутри закреплена трёхуровневая сигнальная плата с пустыми контактными сокетами, входными шинами и лотком сменных логических чипов.

        Рядом на алюминиевой табличке выбита памятка:
    """

    narrator """
        «МОДУЛЬ ЛОГИКИ — СТОЙКА B.

        Три каскада синхронизации затворов (I, II, III). Вставьте нужные чипы AND, OR, XOR, NOT, NAND и подайте импульс на целевые выходы, не допуская короткого замыкания.

        ВНИМАНИЕ: первое переключение шины или установка чипа запускает аварийный отсчёт — 150 секунд до перегрузки контура. Ошибка при замыкании каскада снимает 5 секунд.»
    """

    neon """
        {=thoughts}Три каскада, сменные чипы и сто пятьдесят секунд сразу после первого касания. Хорошо, что сама плата открыта — сначала посмотрю схему, потом замкну.{/thoughts}
    """

    if not getattr(store, "ch5_logic_tutorial_seen", False):
        narrator "Перед переходом в боевой режим на сервисном дисплее стойки открылся встроенный офлайн-тренажёр логических чипов."
        call ch5_run_logic_tutorial from _call_ch5_run_logic_tutorial_beta

    $ ch5_logic_init()

label ch5_corridor_beta_puzzle:
    call screen ch5_lever_puzzle_screen
    $ res = _return

    if res == "solved" or res == "skipped":
        if res == "skipped":
            $ store.ch5_nexus_bc_skipped = True
            $ minigame_skip_arm_beta_timer()
        narrator """
            За стеной тяжело лязгнули все три затвора. Стойка B дёрнулась и ровно набрала обороты.
            
            Лампа сменилась на зелёную: «СТОЙКА B — В СЕТИ».
        """
        $ ch5_corridor_beta_solved = True
        neon "Вторая есть! Остался коридор C — бегом, пока держится таймер!"
        jump ch5_satellite_reception_menu

    elif res == "abort":
        jump ch5_satellite_reception_menu

    jump ch5_corridor_beta_puzzle
