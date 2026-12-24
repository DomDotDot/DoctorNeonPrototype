# --- ОТДЕЛ КАДРОВ (HoP OFFICE) ---

init python:
    import random
    
    def generate_unique_pin(length=4):
        digits = list("0123456789")
        random.shuffle(digits)
        return "".join(digits[:length])
        
    def check_bulls_and_cows(secret, guess):
        bulls = 0
        cows = 0
        for i in range(len(secret)):
            if guess[i] == secret[i]:
                bulls += 1
            elif guess[i] in secret:
                cows += 1
        return bulls, cows

label ch5_level3_coolant_receive:
    if not ch5_is_biomarker_quest_active():
        neon "{=thoughts}Просто так ломать старую железку смысла нет.{/thoughts}"
        return

    neon "{=thoughts}В его гидравлике та же зелёная охлаждающая жидкость, что вытекла из разбитого медробота в Травматологии. Без неё синтезатор в Медбее не запустится... Проверить, можно ли открутить трубку на его руке прямо через прорезь стойки.{/thoughts}"
    menu:
        "Попытаться дотянуться до трубки охладителя у Автоматона":
            narrator "Я наклонилась к пыльной щели под перегородкой, потянувшись к резиновому шлангу на ржавом суставе манипулятора."
            scene ch05_cg46_v02 with dissolve
            "Автоматон" "ВНИМАНИЕ. НАРУШЕНИЕ ПЕРИМЕТРА ОКНА. ПРОТОКОЛ СОХРАННОСТИ ИМУЩЕСТВА..."
            narrator """
                Синяя линза резко налилась красным. Ржавая клешня дёрнулась быстрее, чем я успела отдёрнуть руку, и с металлическим лязгом сомкнулась у меня на рукаве, зажимая запястье о край стола.
                
                Приводы завыли, подтягивая меня к стеклу.
            """
            # TODO: missing audio: play sound "sfx/glass_shatter.opus"
            scene black with Dissolve(0.125)
            narrator """
                Свободной рукой я вслепую нащупала тяжёлую металлическую ножку опрокинутого стула и с размаху ударила по мутному стеклу и корпусу — раз, второй, прямо в красную линзу.
            """
            # TODO: missing audio: play sound "sfx/hydraulic_release.opus"
            narrator """
                Треснувшее стекло осыпалось на папки. Внутри коробки что-то хрустнуло; я с усилием вывернула заклинивший локтевой сустав, выдирая перебитую трубку вместе с куском клешни, чтобы освободить рукав.
                
                Автоматон дёрнулся, сыпанул искрами и тяжело осел на старый офисный стул с тонким затихающим писком.
                
                Я торопливо подставила пустую пробирку под тёплую зелёную струю, заливающую пыльный стол.
            """
            $ add_item(Item_Coolant)
            
            show ch05_cg47_v01 with { "master" : Dissolve(10.0) }
            with { "effect": dissolve }

            $ store.ch5_hop_coolant_received = True
            narrator "Я закрыла крышку пробирки, вытерла ладонь о куртку и секунду молча смотрела на разбитую линзу и оборванные провода. Во рту остался неприятный сухой привкус."
            neon "{=whisper}Прости... но другого выхода не было.{/whisper}"
        "Не трогать":
            neon "{=thoughts}Пока не буду лезть к нему.{/thoughts}"
return

label ch5_level3_hop_office:
    scene ch05_bg18_v01 with dissolve
    
    narrator "Отдел Кадров. Просторный пыльный зал с рядами пустых кресел ожидания. В глубине, за мутной стеклянной перегородкой среди стопок бумажных папок, неподвижно сидел ржавый коробчатый силуэт."
    
    if not hasattr(store, 'ch5_hop_ticket'):
        $ store.ch5_hop_ticket = random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + "-" + str(random.randint(10, 99))
        $ store.ch5_hop_current_ticket = "A-01"
        $ store.ch5_hop_pin = generate_unique_pin()
        $ store.ch5_hop_hacked = False
        $ store.ch5_hop_chip_received = False
        $ store.ch5_hop_coolant_received = False

    if ch5_hop_coolant_received:
        narrator "За разбитой перегородкой на стуле застыл разбитый Автоматон в луже зелёного охладителя. Больше он никого не примет."
        jump ch5_level3_main_hall_menu

    if store.ch5_hop_chip_received and not store.ch5_hop_coolant_received and getattr(store, 'ch5_coolant_idea_unlocked', False):
        narrator "Я снова подошла к окну Автоматона."
        call ch5_level3_coolant_receive from _call_ch5_level3_coolant_receive
                
label ch5_hop_menu:
    scene ch05_bg18_v01 with dissolve
    if not store.ch5_hop_coolant_received:
        narrator "Над окном тускло горело электронное табло. Текущий талон: [store.ch5_hop_current_ticket]."

    menu:
        "Подойти к окну Автоматона":
            if store.ch5_hop_coolant_received:
                narrator "Он окончательно сломан."
                jump ch5_hop_menu
                
            narrator "За грязным стеклом сидел сервисный Автоматон старой модели. Его одинокий стеклянный глаз ровно и безучастно смотрел сквозь меня."
            scene ch05_cg46_v01 with dissolve
            if store.ch5_hop_chip_received and not store.ch5_hop_coolant_received:
                if getattr(store, 'ch5_coolant_idea_unlocked', False):
                    call ch5_level3_coolant_receive from _call_ch5_level3_coolant_receive_1
                else:
                    "Автоматон" "Ваш запрос закрыт. Следующий."
            elif store.ch5_hop_hacked:
                "Автоматон" "Талон [store.ch5_hop_ticket]. Пройдите к окну. Цель обращения?"
                neon "Выдача Чипа Администратора. Повышение уровня допуска."
                
                if not getattr(store, 'ch5_hop_ticket_correct', True):
                    $ grant_achievement("bureaucracy")
                    $ track_failure("bureaucracy_fail")
                    scene ch05_cg46_v02 with dissolve
                    "Автоматон" "Несоответствие кода обращения теме выданного талона. В обслуживании отказано. Возьмите новый талон."
                    neon "Здесь же ни души нет... ты серьёзно?"
                    scene ch05_cg46_v01 with dissolve
                    "Автоматон" "Регламент един для всех смен. Следующий."
                    narrator "Придётся брать правильный талон и перепрошивать табло заново."
                    $ store.ch5_hop_ticket_taken = False
                    $ store.ch5_hop_hacked = False
                    $ store.ch5_hop_ticket = random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + "-" + str(random.randint(10, 99))
                    $ store.ch5_hop_pin = generate_unique_pin()
                else:
                    "Автоматон" "Обработка... Подождите."
                    # TODO: missing audio: play sound "sfx/printer_buzz.opus"
                    narrator "Из узкой прорези под стеклом с сухим щелчком выкатился тяжёлый Чип Администратора с маркировкой «Омега»."
                    $ add_item(Item_AdminChip)
                    $ store.ch5_hop_chip_received = True
                    if getattr(store, 'ch5_medbay_entered', False):
                        neon "{=thoughts}Чип Администратора у меня. Теперь откроются и закрытые двери Медбея, и терминал СИВИЛЛЫ.{/thoughts}"
                    else:
                        neon "{=thoughts}Чип Администратора с допуском «Омега» у меня. Теперь можно проверить закрытые терминалы и двери на этаже.{/thoughts}"
                    $ store.ch5_hop_hacked = False
                    $ store.ch5_hop_ticket_taken = False
                    
                    call ch5_level3_coolant_receive from _call_ch5_level3_coolant_receive_2
            else:
                "Автоматон" "Возьмите талон в терминале и ожидайте вызова."
                neon "Зал пустой. Тут никого нет."
                "Автоматон" "Корпорация «Гелиос» соблюдает порядок учёта. Отсутствие сотрудников не отменяет регламент."
                "Автоматон" "Сейчас обслуживается талон: [store.ch5_hop_current_ticket]." 
            jump ch5_hop_menu
            
        "Взять талон в терминале" if not getattr(store, 'ch5_hop_ticket_taken', False):
            if store.ch5_hop_coolant_received:
                narrator "Талоны мне больше не нужны."
                jump ch5_hop_menu

            narrator "Потёртый экран терминала выдал пять строк стандартных корпоративных обращений."
            scene ch05_cg45_v01 with dissolve
            menu:
                "Оформление отпуска":
                    $ store.ch5_hop_ticket_correct = False
                "Выдача дубликата пустого сервисного чипа":
                    $ store.ch5_hop_ticket_correct = False
                "Жалоба на условия труда":
                    $ store.ch5_hop_ticket_correct = False
                "Запрос на повышение уровня доступа":
                    $ store.ch5_hop_ticket_correct = True
                "Увольнение по собственному желанию":
                    $ store.ch5_hop_ticket_correct = False
                    
            # TODO: missing audio: play sound "sfx/ticket_print.opus"
            narrator "Принтер коротко прожужжал и выплюнул тонкую бумажную ленту."
            narrator "На талоне пропечаталось: «[store.ch5_hop_ticket]»."
            neon "{=thoughts}Если на табло застрял чужой номер, ждать можно до конца света. Нужно перебить очередь прямо на контроллере табло.{/thoughts}"
            $ store.ch5_hop_ticket_taken = True
            jump ch5_hop_menu
            
        "Модифицировать электронное табло очереди" if getattr(store, 'ch5_hop_ticket_taken', False) and not store.ch5_hop_hacked:

            show ch05_bg20_v01 with { "master" : Fade(5.0, 2.5, 5.0) }
            with { "effect": Fade }

            narrator "Сервисный терминал управления табло. Доступ закрыт четырёхзначным PIN-кодом."
            neon "{=thoughts}Старая диагностическая прошивка сама отдаёт отклик на совпадение разрядов. Можно подобрать вручную.{/thoughts}"
            narrator "Правила подбора: 4 уникальные цифры. «Бык» — цифра угадана и стоит на своём месте. «Корова» — цифра есть в коде, но на другой позиции."
            $ store.ch5_hop_guess_count = 0
            
            label ch5_hop_minigame:
                $ player_guess = renpy.input(_("Введите 4 уникальные цифры (или 'exit' / пусто для выхода):"), length=4, allow="0123456789exitEXIT").strip()
                
                if player_guess == "" or player_guess.lower() == 'exit':
                    jump ch5_hop_menu
                    
                if len(player_guess) != 4 or not player_guess.isdigit() or len(set(player_guess)) != 4:
                    narrator "Ошибка ввода. Требуется ровно 4 УНИКАЛЬНЫЕ цифры (или введите 'exit' для выхода)."
                    jump ch5_hop_minigame
                    
                $ store.ch5_hop_guess_count += 1
                if store.ch5_hop_guess_count >= 15:
                    $ grant_achievement("fiasco_bro")

                $ b_count, c_count = check_bulls_and_cows(store.ch5_hop_pin, player_guess)
                
                if b_count == 4:
                    if store.ch5_hop_guess_count <= 7:
                        $ grant_achievement("seven_seven_seven_bulls")
                    # TODO: missing audio: play sound "sfx/access_granted_chime.opus"
                    narrator "Код принят. Открыто сервисное меню табло."
                    narrator "Я вручную вбила номер своего талона: [store.ch5_hop_ticket]."
                    # TODO: missing audio: play sound "sfx/ding_ding.opus"
                    $ store.ch5_hop_current_ticket = store.ch5_hop_ticket
                    $ store.ch5_hop_hacked = True
                    narrator "Табло щёлкнуло и перекинуло номер. Из старого динамика под потолком ровно прозвучало: «Талон [store.ch5_hop_ticket], пройдите к окну»."
                    jump ch5_hop_menu
                else:
                    # TODO: missing audio: play sound "sfx/error_buzz.opus"
                    narrator "Отклик: Быки: [b_count], Коровы: [c_count]."
                    jump ch5_hop_minigame
                    
        "Отойти в коридор":
            jump ch5_level3_main_hall_menu
