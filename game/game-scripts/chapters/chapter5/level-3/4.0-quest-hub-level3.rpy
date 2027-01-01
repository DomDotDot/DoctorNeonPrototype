# --- ГЛАВА 5: КВЕСТ УРОВЕНЬ 3 ---

init python:
    Item_BlankChip = Item("blank_chip", _("Сервисный Чип"), _("Пустой чип без цифровой подписи."), "images/items/chip_blank.png")
    Item_ReagentA = Item("reagent_a", _("Ампула 'Цито-В'"), _("Красная ампула с биологически активной основой."), "images/items/flask_red.png")
    Item_ReagentB = Item("reagent_b", _("Ампула 'Ген-Связь'"), _("Синяя жидкость, холодная на ощупь."), "images/items/flask_blue.png")
    Item_Coolant = Item("coolant", _("Охлаждающая жидкость"), _("Промышленный охладитель из автоматона. Подойдёт для термостабилизации в синтезаторе."), "images/items/flask_green.png")
    Item_BioSpray = Item("bio_spray", _("Биомаркер"), _("Синтезированный аэрозоль на основе образца Главврача. Обманет ДНК-сканер монорельса."), "images/items/spray.png")
    Item_AdminChip = Item("admin_chip", _("Чип Администратора"), _("Обладает высшим уровнем доступа 'Омега'."), "images/items/chip_admin.png")
    Item_ReagentD = Item("reagent_d", _("Реагент-D"), _("Био-связующий катализатор из диспенсера."), "images/items/flask_purple.png")
    Item_Mop = Item("mop", _("Швабра"), _("Прочная техническая швабра с металлической ручкой."), "images/items/mop.png")
    Item_EmptySpray = Item("empty_spray", _("Распылитель и пробирка CMO"), _("Пустой лабораторный аэрозоль и калибровочная пробирка с образцом крови Главврача."), "images/items/spray.png")

    def ch5_is_biomarker_quest_active():
        return (
            getattr(store, 'ch5_monorail_terminal_seen', False)
            or getattr(store, 'ch5_satellite_clue_found', False)
            or getattr(store, 'ch5_medbay_empty_spray_taken', False)
        )

    def ch5_knows_about_biomarker():
        return getattr(store, 'ch5_monorail_terminal_seen', False) or getattr(store, 'ch5_satellite_clue_found', False)

label ch5_level3_main_hall:
    scene ch05_bg11_v01 with dissolve
    play music "music/BGM/Caduceus.opus" loop volume 0.25
    
    narrator """
        Уровень 3. Тусклые белые коридоры, сухой больничный свет и ни одного живого человека.
        
        Сюда пускали только научный персонал уровня «Бета» и выше — но сейчас палуба казалась вымершей.
    """

label ch5_level3_main_hall_menu:
    scene ch05_bg11_v01
    if not renpy.music.is_playing("music"):
        play music "music/BGM/Caduceus.opus" loop volume 0.25

    # Радиовыход Аргона #2: срыв гипер-опеки против гиперконтроля Неон
    if not getattr(store, "ch5_argon_radio2_done", False):
        if (
            getattr(store, "ch5_morgue_bodies_examined", False)
            or getattr(store, "ch5_morgue_bio_log_read", False)
            or getattr(store, "ch5_trauma_medbot_seen", False)
        ):
            $ store.ch5_argon_radio2_done = True
            # TODO: missing audio: play sound "sfx/radio_static_connect.opus"
            narrator "Наушник резко дёрнулся сухим треском. На частоте «Омега» снова вышел Аргон — голос звучал напряжённо и срывался на хрип."
            argon "{=whisper}Неон! Чёрт возьми, ты на третьем? На пульте лифта горит тихий карантин! Весь научный этаж пустой!{/whisper}"
            if getattr(store, "ch5_morgue_bodies_examined", False) or getattr(store, "ch5_morgue_bio_log_read", False):
                neon "{=whisper}Тише, Аргон. Карантин в Медблоке — липовый. Они прятали тут следы «Улья»... тела из опытов. И отключили главный ИИ.{/whisper}"
            else:
                neon "{=whisper}Тише, Аргон. Персонал вывели в спешке, но Серверная заперта карантинным протоколом. Мне нужно добраться до узла связи ИИ.{/whisper}"
            argon "{=whisper}Какого чёрта?! Всё, сворачивайся! Спускайся к лифту, прямо сейчас! Мэрил сидит в тепле на Земле и рисует стрелки на картах, а ты одна ходишь по мёртвому этажу! Я сказал — уходи оттуда!{/whisper}"
            neon "{=whisper}Нет.{/whisper}"
            narrator "Слово вылетело сухим и резким — чужим, будто за меня ответила сама Мэрил. Я сжала ремень сумки, сдерживая упрямое желание всё закончить самой, пока никто больше не пострадал."
            neon "{=whisper}Если я сейчас уйду, мы не откроем Серверную, не выйдем на Мэрил и не узнаем, что на «Эребе». Не ломай план, Аргон. Я сама закрою этот этаж.{/whisper}"
            argon "{=whisper}Ты упрямая до дури... Точь-в-точь как она...{/whisper}"
            narrator "Канал оборвался. Я медленно выдохнула и оглядела пустой коридор."
    
    menu:
        "Осмотреться":
            narrator """
                Прямо по курсу — «Отдел Исследований» за толстыми стеклянными створками.

                Слева — Травматология и неприметная дверь Отдела Кадров.

                Справа — Медицинский блок. Судя по табличкам, изнутри можно пройти в Радиологию, Операционные и Отдел Генетики.

                Дальше за Отделом Исследований тянется дальний холл — туда ведут указатели к Серверной и цеху Робототехники.
            """

            $ ch5_level3_examined = True

            if ch5_yellow_alert_known:
                narrator "На стене молча мигает жёлтая сигнальная лампа. Указатель к шлюзу Монорельса ведёт за Отдел Исследований, в противоположную от Серверной сторону."
            jump ch5_level3_main_hall_menu
            
        "Пойти в Отдел Исследований" if ch5_level3_examined:
            jump ch5_level3_research
            
        "Зайти в Травматологию" if ch5_level3_examined:
            if getattr(store, 'ch5_trauma_unlocked_from_inside', False):
                jump ch5_level3_trauma
            else:
                neon "Створка заперта изнутри на механическую защёлку. По схеме туда можно пройти в обход, через Медицинский блок."
                jump ch5_level3_main_hall_menu
            
        "Зайти в Медицинский блок" if ch5_level3_examined:
            jump ch5_level3_medbay

        "Зайти в Отдел Кадров" if ch5_level3_examined:
            jump ch5_level3_hop_office
            
        "Пройти в дальний холл" if ch5_level3_examined:
            jump ch5_level3_inner_hall

# --- ДАЛЬНИЙ ХОЛЛ (Робототехника и Серверная) ---
label ch5_level3_inner_hall:
    if not getattr(store, 'ch5_medbay_door_glitching_seen', False):
        $ store.ch5_inner_hall_visited_before_glitch = True
    
    if getattr(store, 'ch5_level3_mop_taken', False):
        scene ch05_bg15_v02 with dissolve
    else:
        scene ch05_bg15_v01 with dissolve
    
    narrator "Освещение здесь было тусклее. В глубине коридора темнела массивная клёпаная дверь Серверной."
    
label ch5_level3_inner_hall_menu:
    if getattr(store, 'ch5_level3_mop_taken', False):
        scene ch05_bg15_v02 with dissolve
    else:
        scene ch05_bg15_v01 with dissolve
    menu:
        "Зайти в лабораторию Робототехники":
            jump ch5_level3_robotics
            
        "Осмотреть швабру на полу" if getattr(store, 'ch5_medbay_door_glitching_seen', False) and not has_item("mop") and not getattr(store, 'ch5_level3_mop_taken', False):
            if getattr(store, 'ch5_inner_hall_visited_before_glitch', False):
                neon "Раньше прошла мимо и не обратила внимания. А сейчас стальная ручка этой швабры как раз выдержит заевшую дверь химлаборатории."
            else:
                neon "Крепкая металлическая ручка. Как раз хватит, чтобы заклинить хлопающую дверь в химлаборатории."
            $ add_item(Item_Mop)
            $ store.ch5_level3_mop_taken = True
            jump ch5_level3_inner_hall_menu
            
        "Подойти к дверям Серверной":
            if ch5_server_unlocked:
                narrator "Замок Серверной отпущен. Жёлтый огонёк над рамой сменился ровным зелёным. Можно выходить на связь с Мэрил."
                menu:
                    "Войти в Серверную":
                        call chapter5_after_quest from _call_chapter5_after_quest
                    "Вернуться":
                        jump ch5_level3_inner_hall_menu
            else:
                if not ch5_yellow_alert_known:
                    narrator "Тяжёлая стальная переборка. Я приложила свой поддельный ID к считывателю."
                    
                    # TODO: missing audio: play sound "sfx/alarm_klaxon_single.opus"
                    
                    narrator """
                        Индикатор сухо мигнул жёлтым. На потёртом экране высветилось сообщение:

                        «ВНИМАНИЕ. Станция переведена в режим ТИХОЙ ЖЁЛТОЙ ТРЕВОГИ (Код: Карантин-7).
                        
                        Доступ к критическим узлам заблокирован по протоколу безопасности.
                        
                        Стыковка внешних бортов запрещена до снятия тревоги.
                        
                        Для экстренного пересмотра обратитесь к Ядру Коммуникации ИИ.»
                    """
                    
                    $ ch5_yellow_alert_known = True
                    
                    neon """
                        {=thoughts}Тихая жёлтая тревога... Карантин. Вот почему «Эреб» висит снаружи и не может пристыковаться.{/thoughts}
                        
                        {=thoughts}И Серверную закрыл бортовой ИИ — мультитулом такой замок не снять.{/thoughts}
                        
                        {=thoughts}«Ядро Коммуникации ИИ»... Надо проверить терминал СИВИЛЛЫ в Отделе Исследований.{/thoughts}
                    """
                    jump ch5_level3_inner_hall_menu
                else:
                    narrator "Серверная всё ещё держит жёлтую блокировку. Нужно добраться до Ядра Коммуникации СИВИЛЛЫ."
                    jump ch5_level3_inner_hall_menu
                
        "Вернуться в главный коридор 3 Уровня":
            jump ch5_level3_main_hall_menu
