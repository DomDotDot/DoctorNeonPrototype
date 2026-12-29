label ch3_chase_start:

    if provocation_count < 3:
        narrator "Часовой всё еще держит себя в руках. Нужно довести его до точки кипения."
        jump ch3_hall_explore

    narrator "Он несся через зал, сметая обломки ящиков на своем пути. На принятие решения оставались доли секунды!"

    menu:
        "К выходу!":
            narrator """
            Я рванула к внешнему выходу, вцепилась обеими руками в массивный железный брус и навалилась всем весом.

            Запоры не поддались ни на миллиметр. Намертво.
            """
            show neon at center with easeinleft
            show neon shadowed with Dissolve(2.0)
            neon "Заперто..."
            jump game_over_bouncer

        "[s2!t]":
            narrator """
            Я метнулась в правый угол к покосившемуся шкафу, пригибаясь к самому полу.

            Тяжелые шаги верзилы сотрясали кафельные плиты за моей спиной. В самый последний миг я резко ушла скольжением в сторону.

            Громила не успел затормозить. Его кулак с размаху врезался в железную дверцу шкафа.
            """
            narrator "Раздался оглушительный треск рвущегося металла. Сварной шов лопнул, и дверца с грохотом отлетела к моим ногам."
            jump ch3_bouncer_success

        "[s3!t]":
            narrator """
            Я бросилась к лестничному маршу на второй этаж.

            На щербатых ступенях подошва поехала по маслянистой грязи. Я потеряла равновесие и рухнула вперед, больно ударившись ребрами о бетон.

            Тяжелая рука опустилась на шею, намертво прижимая меня к перекрытию.
            """
            jump game_over_bouncer

label ch3_bouncer_success:
    "Часовой" """
    Ну ладно... черт с тобой.

    Надеюсь, ты уяснила, что так делать не стоит.

    А иначе ты будешь как этот шкаф.
    """
    
    narrator "Он яростно пнул искореженный шкаф тяжелым носком ботинка и, тяжело дыша, вернулся к посту у входа."
    
    $ locker_broken = True
    narrator "Он ушел. А в разорванном чреве шкафа открылся пролом, сулящий нужный мне инструмент."
    jump ch3_cabinet_door

label game_over_bouncer:
    $ gameover_capture_scene()
    stop music fadeout 1.0
    stop ambient fadeout 0.8
    scene black with dissolve
    $ track_failure("bouncer_chase")
    
    if getattr(store, 'bouncer_provoked_by_daughter', False):
        $ grant_achievement("bouncer_daughter_game_over")
    
    "Часовой" "Попалась." with vpunch
    pause(1.0)

    $ _ch3_go = gameover_ch3_bouncer_kwargs()
    call show_game_over(**_ch3_go) from _call_show_game_over_ch3_bouncer

    if _return == "retry":
        scene bg chapter_3_start-mainhall with diamond_wipe_fast
        jump ch3_chase_start

    jump chapter_3_rpy