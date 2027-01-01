label ch5_level2_cargo:
    scene ch05_bg08_v01 with fade
    
    if ch5_cargo_solved:
        narrator "В Карго гремят погрузчики. Аргон где-то там, держит на глазу док с «Эребом». Не стоит маячить рядом."
        jump ch5_level2_main_hall_menu
        
    if ch5_cargo_first_visit:
        $ ch5_cargo_first_visit = False
        if getattr(store, 'ch5_visited_bar', False) and getattr(store, 'ch5_visited_chapel', False) and getattr(store, 'ch5_visited_library', False):
            $ grant_achievement("cultural_walk")
        # TODO: missing audio: play sound "sfx/footsteps_heavy_metal.opus"
        narrator "Только я свернула в грузовой коридор, как мимо прошли двое рабочих в тяжёлых монтажных жилетах, шумно споря на ходу."
        "Рабочий 1" "Да я тебе говорю, почитай ты новый мануал по транзиту! Артикул — TL-15."
        "Рабочий 2" "На черта он мне сдался? Я погрузчик и без их бумажек вожу."
        "Рабочий 1" "При чём тут погрузчик, идиот?! Прошлая смена на шаттле не запустила термическую продувку при входе в плотный Туман. И всё — борт накрыло перепадом и сожгло к чертям, даже до посадочного поля не дотянули!"
        "Рабочий 2" "Твою мать... Ладно, запишу. Арт. TL-15, говоришь? Гляну на перерыве..."
        narrator "Их голоса затихли между штабелями контейнеров."
        neon "{=thoughts}Артикул TL-15... Мануал по транзитной логистике. Стоит пробить по архиву.{/thoughts}"
        
    narrator """
        Зона Карго. Штабеля опечатанных контейнеров, лязг гидравлических погрузчиков и хриплая перебранка грузчиков.
    """

label ch5_level2_cargo_menu:
    
    menu:
        "Обыскать шкафчики и комбинезон" if ch5_bartender_talked and not ch5_cargo_solved:
            narrator "Замок на техническом шкафчике оказался старым и разболтанным — крышка клеммника держалась на одном винте."
            neon "Снять кожух, замкнуть управляющую пару напрямую... и реле отпустит."
            # TODO: missing audio: play sound "sfx/multitool_click.opus"
            narrator "Короткий щелчок — дверца приоткрылась."
            narrator "В карманах спецовки оказалось пусто, но на самом дне шкафчика, под мотком изоленты, нашлась забытая карта."
            $ add_item(Item_MaintenanceKeycard)
            $ ch5_cargo_solved = True
            jump ch5_level2_cargo_menu
        
        "Осмотреться" if not ch5_bartender_talked:
            narrator "Слишком много людей и рядов одинаковых шкафчиков. Ковыряться в них наугад — верный способ нарваться на патруль."
            neon "{=thoughts}Сначала нужно понять, что именно и где искать. Может, в баре или холле кто-то проговорится.{/thoughts}"
            jump ch5_level2_cargo_menu
            
        "Вернуться в холл":
            jump ch5_level2_main_hall_menu
