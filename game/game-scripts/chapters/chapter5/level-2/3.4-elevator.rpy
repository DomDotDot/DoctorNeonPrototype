label ch5_level2_elevator:
    scene ch05_bg07_v01 with fade
    
    if ch5_elevator_powered:
        narrator "Лифт работает. Индикаторы на панели горят ровным зелёным светом."
        menu:
            "Ехать на Уровень 3":
                jump ch5_level3_main_hall
            "Вернуться в холл":
                jump ch5_level2_main_hall_menu
    else:
        narrator "Я подошла к дверям лифта. Панель вызова потухла — питание снято."
        neon "Лестничный пролёт наглухо перекрыт гермодверями. Единственный путь наверх — эта шахта."
        narrator "Я заглянула в технический щиток рядом со створками. Крышка была откинута, слот пуст."
        neon "Кто-то вытащил резервную батарею. Придётся найти замену и зарядить её, иначе на третий уровень не подняться."
        
        if has_item("charged_battery"):
            menu:
                "Установить Заряженную батарею":
                    $ remove_item("charged_battery")
                    $ ch5_elevator_powered = True
                    # TODO: missing audio: play sound "sfx/power_up.opus"
                    narrator "Я с усилием загнала тяжёлую батарею в паз. Щёлкнуло реле, за обшивкой глухо загудел привод, и на панели зажёгся зелёный сигнал."
                    jump ch5_level2_elevator
                "Вернуться в холл":
                    jump ch5_level2_main_hall_menu
        else:
            jump ch5_level2_main_hall_menu
