# --- РОБОТОТЕХНИКА ---
# Логика 3-этапной калибровки гидравлики (314 PSI, Hold-and-Balance, screen ch5_hydraulic_puzzle_screen)
# вынесена в game/modules/minigames/ch5_hydraulic_pi.rpy, а экран Game Over — в minigame_gameover.rpy.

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
        
        label ch5_robot_puzzle:
            $ ch5_hydraulic_init()
            call screen ch5_hydraulic_puzzle_screen
            $ _hyd_res = _return
            if _hyd_res == "released" or _hyd_res == "skipped":
                jump ch5_robotics_check_calibration
            elif _hyd_res == "shattered":
                $ track_failure("hydraulic_shatter")
                $ _hyd_go = ch5_hydraulic_gameover_kwargs()
                call show_game_over(**_hyd_go) from _call_show_game_over_ch5_hydraulic
                if _return == "retry":
                    jump ch5_robot_puzzle
                jump ch5_robotics_abort
            jump ch5_robotics_abort
            
        label ch5_robotics_check_calibration:
            narrator "Клапан с резким шипением стравил давление. Манипулятор медленно разжал стальные захваты."
            narrator "Ампула «Цито-В» скатилась на резиновую ленту конвейера."
            $ add_item(Item_ReagentA)
            $ ch5_robotics_solved = True
            jump ch5_level3_inner_hall_menu
                
        label ch5_robotics_abort:
            hide screen ch5_hydraulic_puzzle_screen
            jump ch5_level3_inner_hall_menu
    else:
        narrator "Манипулятор безжизненно опущен. Ампулу «Цито-В» я уже забрала."
        jump ch5_level3_inner_hall_menu
