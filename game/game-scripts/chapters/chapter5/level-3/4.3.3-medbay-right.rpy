# --- ПРАВОЕ КРЫЛО (РАДИОЛОГИЯ: КТ, МРТ, УЗИ) ---

label ch5_level3_medbay_right_corridor:
    scene ch05_bg19_v01 with fade
    
    # Реплики навигации Неон
    if store.ch5_medbay_transition_used:
        $ store.ch5_medbay_transition_used = False
        if getattr(store, 'ch5_medbay_radiology_visited', False):
            neon "Я здесь уже проходила, хожу кругами..."
        else:
            $ store.ch5_medbay_radiology_visited = True
    else:
        # Вошла с главного холла
        if getattr(store, 'ch5_medbay_radiology_visited', False) and not getattr(store, 'ch5_medbay_right_entered_from_main_hall', False):
            neon "Сюда можно было выйти напрямую из холла."
        $ store.ch5_medbay_right_entered_from_main_hall = True
        $ store.ch5_medbay_radiology_visited = True

    narrator "Правый коридор Медбея. Отделение радиологии. Тусклые потолочные лампы, указатели к кабинетам КТ, МРТ, УЗИ и ординаторским."
    
label ch5_level3_medbay_right_menu:
    scene ch05_bg19_v01
    menu:
        "Зайти в кабинет КТ":
            jump ch5_level3_medbay_ct_room
            
        "Зайти в кабинет МРТ":
            jump ch5_level3_medbay_mri_room
            
        "Зайти в кабинет УЗИ":
            jump ch5_level3_medbay_ultrasound_room
            
        "Зайти в кабинеты врачей":
            narrator """
                Узкие ординаторские с рядами одинаковых столов и вывернутыми ящиками. Персонал уходил в такой спешке, что на краю стола остыла недопитая кружка с рыжим ободком кофе, а у двери валялся выроненный стетоскоп.
                
                В открытом журнале дежурств последняя страница была вырвана с корнем — остался лишь обрывок на корешке: «...пациентки без личных карт, перевод из третьего оперблока строго после полуночи. С вопросами не...»
            """
            neon "{=thoughts}Обычным врачам просто заткнули рты и выгнали с этажа, когда всё пошло наперекосяк.{/thoughts}"
            jump ch5_level3_medbay_right_menu

        "Пройти налево по соединительному коридору":
            $ store.ch5_medbay_transition_used = True
            jump ch5_level3_medbay_left_corridor

        "Вернуться в Главный холл":
            jump ch5_level3_medbay_main_menu

# --- КАБИНЕТ КТ ---
label ch5_level3_medbay_ct_room:
    scene ch05_cg38_v01 with dissolve
    narrator "Кабинет компьютерной томографии. За стеклом операторской возвышалось массивное кольцо сканера; на пульте до сих пор висел последний недозакрытый снимок."
    
label ch5_level3_medbay_ct_menu:
    menu:
        "Проверить компьютер и запустить диагностику КТ":
            # TODO: missing audio: play sound "sfx/hydraulic_release.opus"
            narrator "Кольцо томографа тяжело раскрутилось, на старом мониторе мигнул прошлый архивный срез черепа — с тонкими металлическими нитями, уходящими от затылка к вискам."
            neon "{=thoughts}Снимок головы с имплантами... Это точно не обычная медкомиссия для грузчиков.{/thoughts}"
            jump ch5_level3_medbay_ct_menu
            
        "Осмотреть стол и кольцо КТ":
            narrator "На краю выдвижной платформы сохранились следы от жёстких кожаных ремней-фиксаторов, каких обычно не держат в мирной клинике. Внутри самого кольца пусто."
            jump ch5_level3_medbay_ct_menu
            
        "Назад в коридор":
            jump ch5_level3_medbay_right_corridor

# --- КАБИНЕТ УЗИ ---
label ch5_level3_medbay_ultrasound_room:
    scene ch05_bg16_v01 with dissolve
    narrator "Тесный кабинет УЗИ. Передвижной аппарат, смятая одноразовая пелёнка на кушетке и пролитый прозрачный гель на полу — будто приём оборвали посреди процедуры."
    
label ch5_level3_medbay_ultrasound_menu:
    menu:
        "Включить аппарат УЗИ":
            narrator "Монитор зашумел серой рябью. В уголке экрана осталась нестёртая дата: три дня назад — ровно перед тем, как на станции загорелся тихий карантин."
            neon "{=thoughts}Три дня назад здесь ещё шла обычная смена. А потом этаж вычистили за час.{/thoughts}"
            jump ch5_level3_medbay_ultrasound_menu
            
        "Назад в коридор":
            jump ch5_level3_medbay_right_corridor

# --- КАБИНЕТ МРТ ---
label ch5_level3_medbay_mri_room:
    scene ch05_cg39_v01 with dissolve
    narrator "Кабинет МРТ. Почти всю стену занимал массивный цилиндр томографа с тускло горящим красным индикатором блокировки."
    
label ch5_level3_medbay_mri_menu:
    menu:
        "Попробовать запустить МРТ через компьютер":
            if store.ch5_medbay_mri_opened:
                narrator "Монитор выдал сухое предупреждение: «ВНИМАНИЕ. Посторонний ферромагнитный предмет в контуре! Запуск заблокирован во избежание повреждения обмоток»."
                neon "Обычный металлический биндер-зажим сорвал всю работу аппарата."
                jump ch5_level3_medbay_mri_menu
            else:
                narrator "Я нажала пуск на консоли. Привод глухо щёлкнул, и на экране вылезла ошибка:"
                narrator "«ОШИБКА ИНИЦИАЛИЗАЦИИ: КАПСУЛА ЗАБЛОКИРОВАНА. Аварийный замок активен. Снятие блокировки — с терминала Главного Врача»."
                neon "{=thoughts}Просто так не открыть. Блокировку придётся снимать из кабинета Главного Врача.{/thoughts}"
                jump ch5_level3_medbay_mri_menu
                
        "Осмотреть капсулу МРТ":
            if not store.ch5_medbay_mri_unlocked:
                narrator "Тяжёлая створка томографа сидит наглухо — механический рычаг держит электромагнитный фиксатор."
                neon "{=thoughts}Заперто намертво. Без терминала Главврача туда не залезть.{/thoughts}"
                jump ch5_level3_medbay_mri_menu
            else:
                if not store.ch5_medbay_mri_opened:
                    # TODO: missing audio: play sound "sfx/hydraulic_release.opus"
                    narrator "Магнитный замок снят. Я дёрнула рычаг, и створка с тяжёлым шипением отошла в сторону."
                    $ store.ch5_medbay_mri_opened = True
                    jump ch5_level3_medbay_mri_menu
                else:
                    if not store.ch5_medbay_brochure_read:
                        narrator "Внутри открытой капсулы валялись сбитые в кучу бумаги. Взгляд сразу зацепился за раскрытую папку у внутренней стенки."
                        
                        scene ch05_cg40_v01 with dissolve
                        narrator "Папку намертво притянул к остаточному полю магнита обычный металлический зажим-биндер."
                        narrator "Оторвать её руками не вышло, но нужный лист лежал прямо сверху — текст читался отчётливо."
                        narrator """
                            Выдержка из лабораторной памятки:
                            
                            «...ВНИМАНИЕ ПЕРСОНАЛУ. При стабилизации белкового коннектора “Ген-Связь” и основы “Цито-В” в химическом синтезаторе КАТЕГОРИЧЕСКИ запрещено применять стандартные солевые растворы.
                            
                            Единственным совместимым связующим катализатором является Реагент-D, выдаваемый в настенных диспенсерах по коду допуска 04.»
                        """
                        $ store.ch5_medbay_brochure_read = True
                        neon "{=thoughts}Вот почему томограф встал — кто-то уронил папку с железным зажимом. Зато теперь ясно, что брать в автомате в левом коридоре: Реагент-D.{/thoughts}"
                        jump ch5_level3_medbay_mri_menu
                    else:
                        narrator "В открытой капсуле всё так же держится на магните раскрытая папка с инструкцией про Реагент-D."
                        jump ch5_level3_medbay_mri_menu
                        
        "Назад в коридор":
            jump ch5_level3_medbay_right_corridor
