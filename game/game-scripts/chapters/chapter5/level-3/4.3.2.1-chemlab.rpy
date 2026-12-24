# --- ВНУТРЕННОСТЬ ХИМЛАБОРАТОРИИ ---

label ch5_level3_medbay_chemlab:
    scene ch05_cg43_v01 with dissolve
    
    narrator "Тесный бокс Химлаборатории. На полу хрустели осколки разбитых колб, а на столе ровно гудел старый лабораторный синтезатор."
    
label ch5_level3_medbay_chemlab_menu:
    menu:
        "Использовать химический Синтезатор":
            scene ch05_cg42_v01 with dissolve
            if has_item("bio_spray"):
                narrator "Синтезатор отработал цикл. Биомаркер уже у меня."
                jump ch5_level3_medbay_chemlab_menu
            elif has_item("reagent_a") and has_item("reagent_b") and has_item("coolant") and has_item("reagent_d") and has_item("empty_spray"):
                menu:
                    "Синтезировать Биомаркер (Цито-В + Ген-Связь + Охладитель + Реагент-D + образец и распылитель CMO)":
                        $ remove_item("reagent_a")
                        $ remove_item("reagent_b")
                        $ remove_item("coolant")
                        $ remove_item("reagent_d")
                        $ remove_item("empty_spray")
                        # TODO: missing audio: play sound "sfx/chemical_mix.opus"
                        narrator "Центрифуга загудела, перегоняя калибровочную кровь Главврача через «Цито-В» и синий белковый коннектор. Промышленный охладитель удержал температуру контура, а фиолетовый «Реагент-D» закрепил состав, чтобы он не распался на воздухе."
                        narrator "Через несколько минут клапан стравил пар, и готовая взвесь под давлением заполнила медицинский распылитель."
                        $ add_item(Item_BioSpray)
                        neon "{=thoughts}Готово. С настоящим образцом Главврача в основе ДНК-сканер на монорельсе примет этот аэрозоль без вопросов.{/thoughts}"
                        jump ch5_level3_medbay_chemlab_menu
                    "Уйти":
                        jump ch5_level3_medbay_chemlab_menu
            else:
                if not has_item("empty_spray"):
                    neon "{=thoughts}Чтобы собрать рабочий биомаркер для сканера монорельса, нужны сам биообразец Главврача с пустым распылителем, биологическая основа («Цито-В»), белковый коннектор («Ген-Связь»), охладитель для термостабилизации и связующий катализатор.{/thoughts}"
                else:
                    neon "{=thoughts}Образец Главврача и распылитель у меня есть. Осталось собрать все четыре компонента: основу («Цито-В»), коннектор («Ген-Связь»), охладитель и связующий катализатор.{/thoughts}"
                jump ch5_level3_medbay_chemlab_menu
                
        "Вернуться в Левый коридор":
            jump ch5_level3_medbay_left_corridor
