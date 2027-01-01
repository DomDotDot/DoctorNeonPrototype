# Translation for game/modules/minigames/ch5_logic_tutorial.rpy
# Target language: EN-US

# game/modules/minigames/ch5_logic_tutorial.rpy:849
translate english_us ch5_run_logic_tutorial_2cd679d1:

    # neon "{=thoughts}Принцип понятен: как работают чипы, инвертор и защита от КЗ. Теперь можно браться за боевую стойку.{/thoughts}"
    neon "{=thoughts}Got it. I see how the chips, inverter, and short-circuit guard work. Ready for the live rack now.{/thoughts}"

translate english_us strings:

    # game/modules/minigames/ch5_logic_tutorial.rpy:65
    old "ШАГ 1/3 · БАЗОВЫЕ ВЕНТИЛИ AND / OR И ПЕРЕКЛЮЧЕНИЕ ШИН"
    new "STEP 1/3 · BASIC AND / OR GATES & BUS TOGGLES"

    # game/modules/minigames/ch5_logic_tutorial.rpy:66
    old "AND даёт 1, когда ОБА входа = 1; OR — когда ХОТЯ БЫ ОДИН = 1. Вставьте чипы и откройте оба затвора."
    new "AND outputs 1 when BOTH inputs are 1; OR when AT LEAST ONE is 1. Slot the chips and open both gates."

    # game/modules/minigames/ch5_logic_tutorial.rpy:76
    old "ШАГ 2/3 · ЧИПЫ XOR, NAND И ИНВЕРТОР NOT (1-PIN)"
    new "STEP 2/3 · XOR, NAND & NOT INVERTER (1-PIN)"

    # game/modules/minigames/ch5_logic_tutorial.rpy:77
    old "NAND выдаёт 1 даже на двух нулях; XOR на одинаковых входах даёт 0 — переверните его чипом NOT в фиолетовом слоте!"
    new "NAND outputs 1 even on two zeros; XOR outputs 0 on matching inputs. Flip it with NOT in the violet bay!"

    # game/modules/minigames/ch5_logic_tutorial.rpy:89
    old "ШАГ 3/3 · ЗАЩИТА ОТ КЗ И ДВОЙНАЯ ФАЗА (A + B)"
    new "STEP 3/3 · SHORT-CIRCUIT GUARD & DUAL PHASE (A + B)"

    # game/modules/minigames/ch5_logic_tutorial.rpy:90
    old "Красная линия КЗ вспыхнет, если S1 и S2 одновременно дадут 1. Проверьте обе фазы через «ФАЗА A / B» (Tab)!"
    new "The red short-circuit line trips if S1 and S2 both read 1. Check both phases via PHASE A / B (Tab)!"

    # game/modules/minigames/ch5_logic_tutorial.rpy:234
    old "ВЫБЕРИТЕ ЧИП В ЛОТКЕ ВНИЗУ"
    new "SELECT A CHIP FROM THE TRAY BELOW"

    # game/modules/minigames/ch5_logic_tutorial.rpy:235
    old "Кликните по чипу внизу (или нажмите его клавишу), а затем по пустому сокету."
    new "Click a chip below (or press its hotkey), then click an empty socket."

    # game/modules/minigames/ch5_logic_tutorial.rpy:357
    old "ШАГ {}/3 ПРОЙДЕН! ЗАГРУЗКА СЛЕДУЮЩЕГО ПРИМЕРА..."
    new "STEP {}/3 COMPLETE! LOADING NEXT EXERCISE..."

    # game/modules/minigames/ch5_logic_tutorial.rpy:358
    old "Схема замкнулась верно. Переходим к следующей механике платы."
    new "Circuit locked cleanly. Moving on to the next board mechanic."

    # game/modules/minigames/ch5_logic_tutorial.rpy:363
    old "ОБУЧЕНИЕ ЗАВЕРШЕНО! ВСЕ МЕХАНИКИ ОСВОЕНЫ."
    new "TRAINING COMPLETE! ALL MECHANICS COVERED."

    # game/modules/minigames/ch5_logic_tutorial.rpy:364
    old "В Коридоре B на реальной плате действуют те же правила, но уже со 150-секундным таймером."
    new "The live board in Corridor B uses the same rules, running on a 150-second timer."

    # game/modules/minigames/ch5_logic_tutorial.rpy:376
    old "ПОДСКАЗКА · ЗАПОЛНИТЕ ОБА СОКЕТА"
    new "TIP · FILL BOTH SOCKETS"

    # game/modules/minigames/ch5_logic_tutorial.rpy:377
    old "На входах S2 (1 и 0) даст 1 только OR. Значит, AND идёт в S1!"
    new "On S2 (inputs 1 and 0), only OR outputs 1. That means AND goes into S1!"

    # game/modules/minigames/ch5_logic_tutorial.rpy:379
    old "ПОДСКАЗКА · ПЕРЕКЛЮЧИТЕ «ШИНА A»"
    new "TIP · TOGGLE BUS A"

    # game/modules/minigames/ch5_logic_tutorial.rpy:380
    old "На «ШИНА A» нет замка — кликните по ней (или [1]), чтобы подать 1 на оба входа AND!"
    new "BUS A isn't locked. Click it (or press [1]) to feed 1 into both AND inputs!"

    # game/modules/minigames/ch5_logic_tutorial.rpy:382
    old "ПОДСКАЗКА · ПОМЕНЯЙТЕ ЧИПЫ МЕСТАМИ"
    new "TIP · SWAP THE TWO CHIPS"

    # game/modules/minigames/ch5_logic_tutorial.rpy:383
    old "Для S2 с входами 1 и 0 подходит OR (достаточно одной единицы), а для S1 — AND с поднятой шиной A."
    new "Use OR in S2 (inputs 1 and 0 only need one 1), and put AND in S1 with Bus A switched on."

    # game/modules/minigames/ch5_logic_tutorial.rpy:386
    old "ПОДСКАЗКА · ПОСМОТРИТЕ НА СОКЕТ S2 (0 И 0)"
    new "TIP · CHECK SOCKET S2 (0 AND 0)"

    # game/modules/minigames/ch5_logic_tutorial.rpy:387
    old "Только NAND выдаёт 1, когда оба входа равны 0 («всё, кроме 1 и 1»). Поставьте NAND в S2!"
    new "Only NAND outputs 1 when both inputs are 0 ('anything except 1 & 1'). Put NAND in S2!"

    # game/modules/minigames/ch5_logic_tutorial.rpy:389
    old "ПОДСКАЗКА · ИСПОЛЬЗУЙТЕ ИНВЕРТОР NOT"
    new "TIP · SLOT THE NOT INVERTER"

    # game/modules/minigames/ch5_logic_tutorial.rpy:390
    old "XOR на двух единицах (1 и 1) даёт 0. Кликните по фиолетовому слоту «МОСТ (1-PIN)», чтобы вставить NOT!"
    new "XOR outputs 0 on two 1s. Click the violet BRIDGE (1-PIN) bay to insert NOT!"

    # game/modules/minigames/ch5_logic_tutorial.rpy:392
    old "ПОДСКАЗКА · ПРОВЕРЬТЕ СОКЕТ S1"
    new "TIP · CHECK SOCKET S1"

    # game/modules/minigames/ch5_logic_tutorial.rpy:393
    old "Вставьте XOR в S1 (1+1→0), затем инвертор NOT превратит этот 0 в 1 для Затвора I."
    new "Slot XOR into S1 (1+1→0), then NOT flips that 0 into 1 for Gate I."

    # game/modules/minigames/ch5_logic_tutorial.rpy:396
    old "СРАБОТАЛА ЗАЩИТА ОТ КЗ (БЕЗ ШТРАФА В ТРЕНАЖЁРЕ)"
    new "SHORT-CIRCUIT GUARD TRIPPED (NO PENALTY IN TRAINER)"

    # game/modules/minigames/ch5_logic_tutorial.rpy:397
    old "Чтобы КЗ остался 0, выход S1 должен быть 0 в обеих фазах (XOR), а NOT перевернёт его для Затвора I!"
    new "Keep GUARD at 0 by making S1 output 0 in both phases (XOR), then let NOT flip it for Gate I!"

    # game/modules/minigames/ch5_logic_tutorial.rpy:399
    old "ПОДСКАЗКА · ПРОВЕРЬТЕ «ФАЗА B» (TAB)"
    new "TIP · CHECK PHASE B (TAB)"

    # game/modules/minigames/ch5_logic_tutorial.rpy:400
    old "В Фазе A всё горит, но в Фазе B шины другие — переключитесь на ФАЗА B и подберите чип, работающий для обеих!"
    new "Phase A passes, but Phase B flips the buses. Switch to PHASE B and pick chips that work for both!"

    # game/modules/minigames/ch5_logic_tutorial.rpy:402
    old "ПОДСКАЗКА · ПРОВЕРЬТЕ «ФАЗА A» (TAB)"
    new "TIP · CHECK PHASE A (TAB)"

    # game/modules/minigames/ch5_logic_tutorial.rpy:403
    old "Фаза B сходится, но в Фазе A затворы не открылись — переключитесь на ФАЗА A (Tab)."
    new "Phase B passes, but Phase A gates stay closed. Switch back to PHASE A (Tab)."

    # game/modules/minigames/ch5_logic_tutorial.rpy:405
    old "ПОДСКАЗКА · СОБЕРИТЕ СХЕМУ ДЛЯ ОБЕИХ ФАЗ"
    new "TIP · BUILD A CIRCUIT FOR BOTH PHASES"

    # game/modules/minigames/ch5_logic_tutorial.rpy:406
    old "Поставьте OR в S2 (даст 1 в обеих фазах), XOR в S1 (даст 0 в обеих фазах — КЗ не сработает!) и NOT в слот 1-PIN."
    new "Put OR in S2 (1 in both phases), XOR in S1 (0 in both phases, no short circuit), and NOT in the 1-PIN bay."

    # game/modules/minigames/ch5_logic_tutorial.rpy:604
    old "ПЛАНШЕТ ТАКАХАШИ · ТРЕНАЖЁР СТОЙКИ B  //  ОФЛАЙН-РЕЖИМ"
    new "TAKAHASHI'S TABLET · RACK B TRAINER  //  OFFLINE MODE"

    # game/modules/minigames/ch5_logic_tutorial.rpy:608
    old "УЧЕБНЫЙ СТЕНД БЕЗ ТАЙМЕРА И ШТРАФОВ — ПОПРОБУЙТЕ ВЕНТИЛИ ПЕРЕД БОЕВОЙ ПЛАТОЙ"
    new "PRACTICE BENCH WITH NO TIMER OR PENALTIES: TEST THE GATES BEFORE THE LIVE BOARD"

    # game/modules/minigames/ch5_logic_tutorial.rpy:618
    old "ШАГ 1/3"
    new "STEP 1/3"

    # game/modules/minigames/ch5_logic_tutorial.rpy:618
    old "ШАГ 2/3"
    new "STEP 2/3"

    # game/modules/minigames/ch5_logic_tutorial.rpy:618
    old "ШАГ 3/3"
    new "STEP 3/3"

    # game/modules/minigames/ch5_logic_tutorial.rpy:635
    old "ПРОПУСТИТЬ [ESC]"
    new "SKIP [ESC]"

    # game/modules/minigames/ch5_logic_tutorial.rpy:831
    old "ЗАВЕРШИТЬ\nОБУЧЕНИЕ"
    new "FINISH\nTRAINING"

    # game/modules/minigames/ch5_logic_tutorial.rpy:831
    old "ПРОВЕРИТЬ\nИ ДАЛЕЕ"
    new "VERIFY\n& NEXT"

    # game/modules/minigames/ch5_logic_tutorial.rpy:833
    old "КЗ! ПРОВЕРЬТЕ"
    new "SHORT! CHECK"

    # game/modules/minigames/ch5_logic_tutorial.rpy:833
    old "ПОДСКАЗКА [SPACE]"
    new "CHECK / TIP [SPACE]"
