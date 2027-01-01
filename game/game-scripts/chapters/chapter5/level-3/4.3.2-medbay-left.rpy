# --- ЛЕВОЕ КРЫЛО (ХИМЛАБОРАТОРИЯ, ДИСПЕНСЕР, КАБИНЕТ ГЛАВВРАЧА) ---

label ch5_level3_medbay_left_corridor:
    scene ch05_bg13_v01
    
    narrator "Левый коридор. На стенах висят потёртые таблички к кабинету Главного Врача и Химлаборатории."
    
label ch5_level3_medbay_left_menu:
    scene ch05_bg13_v01
    menu:
        "Осмотреть окно химической лаборатории":
            scene ch05_cg48_v01 with dissolve
            if store.ch5_medbay_mop_propped:
                narrator "Швабра прочно расклинила приоткрытую дверь лаборатории. Пройти внутрь можно без труда."
                menu:
                    "Войти в Химлабораторию":
                        jump ch5_level3_medbay_chemlab
                    "Остаться в коридоре":
                        jump ch5_level3_medbay_left_menu
            else:
                narrator """
                    За толстым смотровым стеклом стоит лабораторный химический синтезатор. Дотянуться до него снаружи нельзя.
                    
                    Сама дверь химлаборатории дёргается в судорожном сбое: раз в несколько секунд створка отходит на пару сантиметров и тут же с глухим лязгом захлопывается обратно.
                    
                    Протиснуться в такую щель невозможно.
                """
                
                if ch5_knows_about_biomarker():
                    $ store.ch5_medbay_door_glitching_seen = True
                    neon "{=thoughts}Внутри синтезатор, на котором можно собрать биомаркер. Но привод двери заклинило. Если загнать в щель что-то длинное и железное, пока она приоткрывается...{/thoughts}"
                    
                    menu:
                        "Подпереть дверь найденной шваброй" if has_item("mop"):
                            # TODO: missing audio: play sound "sfx/hydraulic_release.opus"
                            narrator "Я выждала момент, когда створка дёрнулась в сторону, и с размаху вогнала металлическую ручку швабры в щель."

                            scene ch05_cg49_v01 with hpunch
                            # TODO: missing audio: play sound "sfx/glass_shatter.opus"
                            narrator "Привод с противным скрежетом вжался в трубу, слегка согнул её, затрещал реле — и встал намертво. Образовался проём, в который можно протиснуться боком."
                            $ remove_item("mop")
                            $ store.ch5_medbay_mop_propped = True
                            neon "Сработало. Теперь можно пройти внутрь."
                            jump ch5_level3_medbay_left_menu
                            
                        "Попробовать применить Чип Администратора" if has_item("admin_chip"):
                            # TODO: missing audio: play sound "sfx/error_buzz.opus"
                            narrator "Я приложила Чип Администратора к считывателю. Панель сухо пискнула красным, а дверь продолжила дёргаться."
                            neon "Чистая механика — привод замкнуло, электронный пропуск не поможет."
                            jump ch5_level3_medbay_left_menu
                            
                        "Назад":
                            jump ch5_level3_medbay_left_menu
                else:
                    neon "{=thoughts}Привод двери неисправен, но ломиться внутрь без конкретной цели незачем.{/thoughts}"
                    jump ch5_level3_medbay_left_menu

        "Войти в Химлабораторию" if store.ch5_medbay_mop_propped:
            jump ch5_level3_medbay_chemlab

        "Осмотреть Диспенсер реагентов":
            scene ch05_cg41_v01 with dissolve
            if not ch5_is_biomarker_quest_active():
                narrator """
                    Настенный автомат выдачи медицинских ампул. На тусклом зелёном экране мигает перечень реагентов и катализаторов.
                """
                neon "{=thoughts}Диспенсер реактивов. Пока не знаю, что именно мне здесь нужно.{/thoughts}"
                jump ch5_level3_medbay_left_menu

            narrator """
                Настенный автомат выдачи медицинских ампул. Для выдачи требуется рабочая карта с ненулевым служебным лимитом.
            """
            
            if not store.ch5_medbay_brochure_read:
                neon "{=thoughts}Моя поддельная карта к слоту подходит, но лимита на ней хватит ровно на одну ампулу. Брать вслепую — глупо, сначала нужно точно знать нужный катализатор.{/thoughts}"
                jump ch5_level3_medbay_left_menu
            else:
                if store.ch5_medbay_reagent_d_dispensed:
                    narrator "Лоток пуст. Нужную ампулу я уже забрала."
                    jump ch5_level3_medbay_left_menu
                else:
                    narrator "По инструкции из МРТ, для стабильной сборки образца нужен именно «Реагент-D»."
                    menu:
                        "Авторизовать карту и получить Реагент-D":
                            # TODO: missing audio: play sound "sfx/ticket_print.opus"
                            narrator "Автомат глухо проскрипел, списал остаток лимита с карты и уронил в металлический лоток герметичную фиолетовую ампулу."
                            $ add_item(Item_ReagentD)
                            $ store.ch5_medbay_reagent_d_dispensed = True
                            neon "Есть. Баланс на карте обнулился, зато нужный катализатор у меня."
                            jump ch5_level3_medbay_left_menu
                        "Отмена":
                            jump ch5_level3_medbay_left_menu

        "Пройти дальше по коридору":
            jump ch5_level3_medbay_chief_office

        "Пройти направо по соединительному коридору":
            $ store.ch5_medbay_transition_used = True
            jump ch5_level3_medbay_right_corridor

        "Вернуться в Главный холл":
            jump ch5_level3_medbay_main_menu
