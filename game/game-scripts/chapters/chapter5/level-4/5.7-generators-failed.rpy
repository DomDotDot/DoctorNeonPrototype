# --- ТАЙМЕР ИСТЁК ---
label ch5_satellite_timer_expired:
    hide screen global_satellite_timer_screen
    hide screen minigame_skip_confirm
    hide screen ch5_lever_puzzle_screen
    hide screen ch5_dbd_generator_screen
    # TODO: missing audio: play sound "sfx/alarm_klaxon_single.opus"
    
    narrator """
        Потолок залил тревожный красный свет. Из динамиков раздался глухой механический голос:
        
        «ПЕРЕГРУЗКА КОНТУРА. АВАРИЙНЫЙ СБРОС СТОЕК B И C. ПОВТОРИТЕ ЗАПУСК.»
    """
    
    $ ch5_satellite_timer_active = False
    $ store.ch5_generators_failed_occurred = True
    $ track_failure("satellite_overload")
    $ ch5_corridor_beta_solved = False
    $ ch5_corridor_gamma_solved = False
    $ store.ch5_corridor_gamma_powered = False
    $ ch5_core_corridor_open = False
    
    neon "Чёрт! Не успела. Контур выбило — придётся начинать со второго коридора заново."
    
    jump ch5_satellite_reception_menu
