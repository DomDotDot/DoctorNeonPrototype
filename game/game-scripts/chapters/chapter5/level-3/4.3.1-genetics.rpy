# --- ГЕНЕТИКА ---
label ch5_level3_genetics:
    scene ch05_cg36_v01 with dissolve
    
    narrator "Отдел Генетики. В полумраке ровно гудели старые центрифуги и секвенаторы."
    
    if not hasattr(store, 'ch5_genetics_looted') or not ch5_genetics_looted:
        narrator "На краю лабораторного стола остался открытый кейс с маркированными ампулами."
        menu:
            "Осмотреть кейс":
                if not ch5_is_biomarker_quest_active():
                    neon "{=thoughts}Синяя ампула с надписью «Ген-Связь». Пока незачем тащить с собой лишнее стекло.{/thoughts}"
                    jump ch5_level3_medbay_fwd_corridor
                narrator "Холодная синяя ампула «Ген-Связь»."
                neon "Белковый коннектор для привязки образца. Забираю."
                $ add_item(Item_ReagentB)
                $ ch5_genetics_looted = True
                jump ch5_level3_genetics
            "Уйти":
                jump ch5_level3_medbay_fwd_corridor
    else:
        narrator "Столы уже осмотрены. Больше здесь ничего не осталось."
        jump ch5_level3_medbay_fwd_corridor
