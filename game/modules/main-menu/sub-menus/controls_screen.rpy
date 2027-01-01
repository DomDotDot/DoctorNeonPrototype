################################################################################
## Интерактивный экран управления (Controls / Help Screen)
## Semitone Resonance — Единый стиль «Сумеречная гортензия»
################################################################################

default active_controls_device = "keyboard"
default hovered_control_key = ""
default selected_control_key = "enter"

init -1 python:
    CONTROLS_INFO = {
        # --- КЛАВИАТУРА ---
        "enter": {
            "title": _("Продвижение диалога и выбор"),
            "badge": "Enter",
            "category": _("Диалог и сюжет"),
            "desc": _("Продвигает диалог вперёд, подтверждает выбранные пункты в меню и вариантах ответа."),
            "device": "keyboard"
        },
        "space": {
            "title": _("Продвижение без выбора"),
            "badge": "Space",
            "category": _("Диалог и сюжет"),
            "desc": _("Быстро листает диалог вперёд, но предотвращает случайный выбор вариантов в меню ответов."),
            "device": "keyboard"
        },
        "ctrl": {
            "title": _("Быстрый пропуск (удержание)"),
            "badge": "Ctrl",
            "category": _("Диалог и сюжет"),
            "desc": _("Удерживайте для ускоренной перемотки уже прочитанного ранее текста диалогов."),
            "device": "keyboard"
        },
        "tab": {
            "title": _("Режим авто-пропуска"),
            "badge": "Tab",
            "category": _("Диалог и сюжет"),
            "desc": _("Включает или выключает непрерывный режим авто-пропуска текста до следующего выбора."),
            "device": "keyboard"
        },
        "pgup": {
            "title": _("Откат назад (Rollback)"),
            "badge": "Page Up",
            "category": _("Диалог и сюжет"),
            "desc": _("Возвращает повествование на предыдущие реплики, если вы случайно пропустили фразу."),
            "device": "keyboard"
        },
        "pgdown": {
            "title": _("Возврат вперёд"),
            "badge": "Page Down",
            "category": _("Диалог и сюжет"),
            "desc": _("Возвращает вперёд по сюжету после использования отката назад."),
            "device": "keyboard"
        },
        "arrows": {
            "title": _("Навигация по интерфейсу"),
            "badge": _("Стрелки"),
            "category": _("Интерфейс и меню"),
            "desc": _("Перемещение курсора и фокуса между кнопками, меню и вариантами сюжетных выборов."),
            "device": "keyboard"
        },
        "esc": {
            "title": _("Игровое меню / Пауза"),
            "badge": "Esc",
            "category": _("Интерфейс и меню"),
            "desc": _("Открывает меню паузы (сохранение, загрузка, настройки) или возвращает назад."),
            "device": "keyboard"
        },
        "h": {
            "title": _("Скрыть интерфейс"),
            "badge": "H",
            "category": _("Интерфейс и меню"),
            "desc": _("Скрывает текст диалогов и весь интерфейс, позволяя насладиться фоном или артом."),
            "device": "keyboard"
        },
        "s": {
            "title": _("Снимок экрана (Скриншот)"),
            "badge": "S",
            "category": _("Система"),
            "desc": _("Делает моментальный снимок экрана и сохраняет его в директорию игры."),
            "device": "keyboard"
        },
        "v": {
            "title": _("Синтезатор речи (TTS)"),
            "badge": "V",
            "category": _("Доступность"),
            "desc": _("Включает встроенный синтезатор речи Ren'Py для чтения реплик вслух."),
            "device": "keyboard"
        },
        "shift_a": {
            "title": _("Меню специальных возможностей"),
            "badge": "Shift + A",
            "category": _("Доступность"),
            "desc": _("Открывает расширенные настройки доступности: крупный шрифт, высокий контраст, озвучка."),
            "device": "keyboard"
        },

        # --- МЫШЬ ---
        "lmb": {
            "title": _("Левый клик (ЛКМ)"),
            "badge": _("ЛКМ"),
            "category": _("Мышь"),
            "desc": _("Основное действие: продвижение текста диалога, активация кнопок интерфейса и выбор ответов."),
            "device": "mouse"
        },
        "rmb": {
            "title": _("Правый клик (ПКМ)"),
            "badge": _("ПКМ"),
            "category": _("Мышь"),
            "desc": _("Открытие меню паузы во время игры или возврат назад из настроек и подменю."),
            "device": "mouse"
        },
        "mmb": {
            "title": _("Клик колёсиком (СКМ)"),
            "badge": _("СКМ"),
            "category": _("Мышь"),
            "desc": _("Быстро скрывает диалоговое окно и все элементы пользовательского интерфейса."),
            "device": "mouse"
        },
        "wheelup": {
            "title": _("Колёсико вверх"),
            "badge": _("Колесо вверх"),
            "category": _("Мышь"),
            "desc": _("Откат диалога назад: просмотр предыдущих прочитанных реплик сюжета."),
            "device": "mouse"
        },
        "wheeldown": {
            "title": _("Колёсико вниз"),
            "badge": _("Колесо вниз"),
            "category": _("Мышь"),
            "desc": _("Возврат вперёд по диалогу после выполненного отката назад."),
            "device": "mouse"
        },

        # --- ГЕЙМПАД ---
        "gp_a": {
            "title": _("Действие / Выбор (A / X)"),
            "badge": "A / Cross",
            "category": _("Геймпад: Действия"),
            "desc": _("Продвижение диалога, подтверждение действия в меню и выбор сюжетных развилок."),
            "device": "gamepad"
        },
        "gp_b": {
            "title": _("Назад / Меню (B / O)"),
            "badge": "B / Circle",
            "category": _("Геймпад: Интерфейс"),
            "desc": _("Открытие меню паузы во время игры или возврат в предыдущее меню."),
            "device": "gamepad"
        },
        "gp_x": {
            "title": _("Пропуск диалогов (X / Square)"),
            "badge": "X / Square",
            "category": _("Геймпад: Действия"),
            "desc": _("Ускоренная перемотка уже прочитанного текста при удержании кнопки."),
            "device": "gamepad"
        },
        "gp_y": {
            "title": _("Скрыть интерфейс (Y / Triangle)"),
            "badge": "Y / Triangle",
            "category": _("Геймпад: Интерфейс"),
            "desc": _("Скрывает текст диалога и все экранные панели для чистого обзора арта."),
            "device": "gamepad"
        },
        "gp_dpad": {
            "title": _("Крестовина (D-Pad)"),
            "badge": "D-Pad",
            "category": _("Геймпад: Навигация"),
            "desc": _("Точная навигация по кнопкам меню, настройкам и вариантам сюжетного выбора."),
            "device": "gamepad"
        },
        "gp_lstick": {
            "title": _("Левый стик (L-Stick)"),
            "badge": "L-Stick",
            "category": _("Геймпад: Навигация"),
            "desc": _("Плавная навигация по экранным элементам и перемещение курсора интерфейса."),
            "device": "gamepad"
        },
        "gp_rstick": {
            "title": _("Правый стик (R-Stick)"),
            "badge": "R-Stick",
            "category": _("Геймпад: Навигация"),
            "desc": _("Прокрутка списков, истории диалогов и журнала событий."),
            "device": "gamepad"
        },
        "gp_lb": {
            "title": _("Левый бампер (LB / L1)"),
            "badge": "LB / L1",
            "category": _("Геймпад: Сюжет"),
            "desc": _("Откат диалога назад на одну или несколько реплик."),
            "device": "gamepad"
        },
        "gp_rb": {
            "title": _("Правый бампер (RB / R1)"),
            "badge": "RB / R1",
            "category": _("Геймпад: Сюжет"),
            "desc": _("Возврат вперёд по диалогу после использования отката назад."),
            "device": "gamepad"
        },
        "gp_lt": {
            "title": _("Левый триггер (LT / L2)"),
            "badge": "LT / L2",
            "category": _("Геймпад: Сюжет"),
            "desc": _("Аналоговый триггер для отката реплик диалога назад во времени."),
            "device": "gamepad"
        },
        "gp_rt": {
            "title": _("Правый триггер (RT / R2)"),
            "badge": "RT / R2",
            "category": _("Геймпад: Действия"),
            "desc": _("Удобное листание диалога указательным пальцем без перемещения кисти."),
            "device": "gamepad"
        },
        "gp_start": {
            "title": _("Кнопка Start (Меню)"),
            "badge": "Start",
            "category": _("Геймпад: Система"),
            "desc": _("Вызов игрового меню паузы, сохранений, загрузок и настроек."),
            "device": "gamepad"
        },
        "gp_back": {
            "title": _("Кнопка Back (Гид)"),
            "badge": "Back",
            "category": _("Геймпад: Система"),
            "desc": _("Системное меню контроллера и вспомогательные функции Ren'Py."),
            "device": "gamepad"
        },
    }

    KB_CATEGORIES = [
        (_("Диалог и сюжет"), ["enter", "space", "ctrl", "tab", "pgup", "pgdown"]),
        (_("Интерфейс и навигация"), ["arrows", "esc", "h"]),
        (_("Система и доступность"), ["s", "v", "shift_a"])
    ]

    MOUSE_CATEGORIES = [
        (_("Основные действия"), ["lmb", "rmb"]),
        (_("Колёсико мыши"), ["mmb", "wheelup", "wheeldown"])
    ]

    GP_CATEGORIES = [
        (_("Диалог и действия"), ["gp_a", "gp_rt", "gp_x", "gp_lb", "gp_lt", "gp_rb"]),
        (_("Навигация и меню"), ["gp_dpad", "gp_lstick", "gp_rstick", "gp_b", "gp_y"]),
        (_("Система и калибровка"), ["gp_start", "gp_back"])
    ]

    KB_ROW1 = [
        ("esc", "Esc", 58, True),
        (None, "", 16, False),
        ("f1", "F1", 45, False), ("f2", "F2", 45, False), ("f3", "F3", 45, False), ("f4", "F4", 45, False),
        (None, "", 16, False),
        ("f5", "F5", 45, False), ("f6", "F6", 45, False), ("f7", "F7", 45, False), ("f8", "F8", 45, False),
        (None, "", 16, False),
        ("f9", "F9", 45, False), ("f10", "F10", 45, False), ("f11", "F11", 45, False), ("f12", "F12", 45, False),
    ]
    KB_ROW2 = [
        ("tilde", "` ~", 42, False),
        ("1", "1", 42, False), ("2", "2", 42, False), ("3", "3", 42, False), ("4", "4", 42, False),
        ("5", "5", 42, False), ("6", "6", 42, False), ("7", "7", 42, False), ("8", "8", 42, False),
        ("9", "9", 42, False), ("0", "0", 42, False), ("minus", "-", 42, False), ("eq", "=", 42, False),
        ("back", "Back", 82, False)
    ]
    KB_ROW3 = [
        ("tab", "Tab", 68, True),
        ("q", "Q", 42, False), ("w", "W", 42, False), ("e", "E", 42, False), ("r", "R", 42, False),
        ("t", "T", 42, False), ("y", "Y", 42, False), ("u", "U", 42, False), ("i", "I", 42, False),
        ("o", "O", 42, False), ("p", "P", 42, False), ("lb", "[[", 42, False), ("rb", "]", 42, False),
        ("slash", "\\", 48, False)
    ]
    KB_ROW4 = [
        ("caps", "Caps", 78, False),
        ("shift_a", "A", 42, True),
        ("s", "S", 42, True),
        ("d", "D", 42, False), ("f", "F", 42, False), ("g", "G", 42, False),
        ("h", "H", 42, True),
        ("j", "J", 42, False), ("k", "K", 42, False), ("l", "L", 42, False),
        ("semi", ";", 42, False), ("quote", "'", 42, False),
        ("enter", "Enter", 90, True)
    ]
    KB_ROW5 = [
        ("shift_a", "Shift", 100, True),
        ("z", "Z", 42, False), ("x", "X", 42, False), ("c", "C", 42, False),
        ("v", "V", 42, True),
        ("b", "B", 42, False), ("n", "N", 42, False), ("m", "M", 42, False),
        ("comma", ",", 42, False), ("dot", ".", 42, False), ("qmark", "/", 42, False),
        ("shift_r", "Shift", 108, False)
    ]
    KB_ROW6 = [
        ("ctrl", "Ctrl", 68, True),
        ("win", "Win", 46, False),
        ("alt", "Alt", 46, False),
        ("space", _("Space (Пробел)"), 270, True),
        ("alt_r", "Alt", 46, False),
        ("win_r", "Win", 46, False),
        ("ctrl_r", "Ctrl", 68, True)
    ]


################################################################################
## Стили экрана управления («Сумеречная гортензия»)
################################################################################

style controls_device_frame is twilight_card:
    padding (20, 16)

style controls_inspector_frame is twilight_card:
    padding (22, 16)

style controls_catalog_frame is twilight_card:
    padding (20, 16)

style controls_action_btn is button:
    xfill True
    yminimum 58
    background UI_FRAME_CARD_IDLE
    hover_background UI_FRAME_CARD_HOVER
    selected_idle_background UI_FRAME_CARD_SEL
    selected_hover_background UI_FRAME_BTN_HOVER
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_CLICK
    padding (16, 10)


################################################################################
## Главный экран управления (help / controls_screen)
################################################################################

screen controls_screen(return_screen=None):
    tag menu
    use help(return_screen=return_screen)

screen help(return_screen=None):
    tag menu
    zorder 25
    modal True

    $ _back_action = ShowMenu(return_screen) if return_screen else (ShowMenu("about_menu") if main_menu else Return())

    on "show" action Function(grant_achievement, "novice")
    on "replace" action Function(grant_achievement, "novice")

    use ui_menu_backdrop(dim_alpha=0.66)
    key "game_menu" action _back_action

    $ cur_active_key = hovered_control_key if hovered_control_key else selected_control_key

    fixed:
        align (0.5, 0.5)
        xsize 1680
        ysize 960
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 1680
            ysize 894

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (40, 26)

                fixed:
                    xfill True
                    yfill True

                    # ВЕРХНЯЯ СТРОКА: Заголовок (со сдвигом от гортензии) и переключение устройств
                    vbox:
                        xpos 0
                        ypos 0
                        xfill True
                        spacing 14

                        hbox:
                            xfill True
                            yalign 0.5

                            frame:
                                background None
                                padding (UI_HEADER_FLOWER_PAD, 0, 0, 0)
                                yalign 0.5
                                text _("Схема управления") style "twilight_title_text" text_align 0.0

                            hbox:
                                xalign 1.0
                                yalign 0.5
                                spacing 10

                                use ui_tab_icon_btn(
                                    "gui/icons/ic_keyboard.png",
                                    _("Клавиатура"),
                                    (active_controls_device == "keyboard"),
                                    [SetVariable("active_controls_device", "keyboard"), SetVariable("selected_control_key", "enter"), SetVariable("hovered_control_key", "")],
                                    btn_width=215
                                )
                                use ui_tab_icon_btn(
                                    "gui/icons/ic_mouse.png",
                                    _("Мышь"),
                                    (active_controls_device == "mouse"),
                                    [SetVariable("active_controls_device", "mouse"), SetVariable("selected_control_key", "lmb"), SetVariable("hovered_control_key", "")],
                                    btn_width=185
                                )
                                use ui_tab_icon_btn(
                                    "gui/icons/ic_gamepad.png",
                                    _("Геймпад"),
                                    (active_controls_device == "gamepad"),
                                    [SetVariable("active_controls_device", "gamepad"), SetVariable("selected_control_key", "gp_a"), SetVariable("hovered_control_key", "")],
                                    btn_width=205
                                )

                        use ui_section_divider()

                    # ЦЕНТРАЛЬНАЯ ОБЛАСТЬ: Визуализатор + Инспектор (слева) и Каталог (справа)
                    hbox:
                        xpos 0
                        ypos 74
                        spacing 20
                        xfill True
                        ysize 768

                        vbox:
                            xsize 1020
                            spacing 12

                            if active_controls_device == "keyboard":
                                use keyboard_visual(cur_active_key)
                            elif active_controls_device == "mouse":
                                use mouse_visual(cur_active_key)
                            else:
                                use gamepad_visual(cur_active_key)

                            use key_inspector_card(cur_active_key)

                        frame:
                            style "controls_catalog_frame"
                            xsize 560
                            ysize 768

                            fixed:
                                xfill True
                                yfill True

                                vbox:
                                    xpos 0
                                    ypos 0
                                    xfill True
                                    spacing 10

                                    hbox:
                                        xfill True
                                        yalign 0.5
                                        text _("Каталог действий") style "twilight_section_title"
                                        text _("Наведите для подсветки") font UI_FONT_BODY size 16 color UI_TEXT_MUTED xalign 1.0 yalign 0.5

                                    use ui_section_divider()

                                viewport:
                                    xpos 0
                                    ypos 48
                                    scrollbars "vertical"
                                    mousewheel True
                                    draggable True
                                    pagekeys True
                                    xfill True
                                    ysize 688
                                    side_spacing 10

                                    vbox:
                                        spacing 14
                                        xfill True

                                        $ categories = KB_CATEGORIES if active_controls_device == "keyboard" else (MOUSE_CATEGORIES if active_controls_device == "mouse" else GP_CATEGORIES)
                                        for cat_title, key_ids in categories:
                                            vbox:
                                                spacing 6
                                                xfill True

                                                text cat_title font UI_FONT_BOLD size 18 color UI_ACCENT_ICE

                                                for kid in key_ids:
                                                    if kid in CONTROLS_INFO:
                                                        $ item = CONTROLS_INFO[kid]
                                                        $ is_sel = (cur_active_key == kid)
                                                        button:
                                                            style "controls_action_btn"
                                                            selected is_sel
                                                            action [SetVariable("selected_control_key", kid), SetVariable("hovered_control_key", kid)]
                                                            hovered SetVariable("hovered_control_key", kid)
                                                            unhovered SetVariable("hovered_control_key", "")

                                                            hbox:
                                                                xfill True
                                                                yalign 0.5
                                                                spacing 10

                                                                text __(item["title"]) substitute False:
                                                                    font UI_FONT_SEMIBOLD
                                                                    size 18
                                                                    color ("#ffffff" if is_sel else UI_TEXT_PRIMARY)
                                                                    yalign 0.5

                                                                frame:
                                                                    xalign 1.0
                                                                    yalign 0.5
                                                                    background (Solid(UI_ACCENT_ICE) if is_sel else Solid("#0d1a34"))
                                                                    padding (10, 4)
                                                                    text __(item["badge"]) substitute False:
                                                                        font UI_FONT_BOLD
                                                                        size 16
                                                                        color ("#091326" if is_sel else UI_ACCENT_ICE)

            use ui_panel_hydrangeas(tl_size=145, br_size=110)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 912
            xsize 1680
            ysize 48

            text _("Нажимайте на клавиши схемы или выбирайте действия из каталога справа для просмотра описания."):
                style "twilight_footer_hint_text"
                yalign 0.5

            textbutton _("Назад"):
                action _back_action
                style "twilight_button_secondary"
                xsize 190
                ysize 44
                xalign 1.0
                yalign 0.5


################################################################################
## Карточка-инспектор текущей клавиши
################################################################################

screen key_inspector_card(cur_key):
    frame:
        style "controls_inspector_frame"
        xfill True
        ysize 164

        $ cur_info = CONTROLS_INFO.get(cur_key, CONTROLS_INFO["enter"])

        vbox:
            spacing 8
            xfill True
            yalign 0.5

            hbox:
                spacing 10
                yalign 0.5

                frame:
                    background Solid(UI_STATUS_INFO_BG)
                    padding (14, 5)
                    text __(cur_info["badge"]) substitute False:
                        font UI_FONT_BOLD
                        size 19
                        color UI_ACCENT_ICE

                frame:
                    background Solid("#0e1d3acc")
                    padding (12, 5)
                    text __(cur_info["category"]) substitute False:
                        font UI_FONT_MEDIUM
                        size 17
                        color UI_TEXT_SECONDARY

                $ dev_name = _("Клавиатура") if cur_info["device"] == "keyboard" else (_("Мышь") if cur_info["device"] == "mouse" else _("Геймпад"))
                frame:
                    background Solid("#091326cc")
                    padding (12, 5)
                    text __(dev_name) substitute False:
                        font UI_FONT_MEDIUM
                        size 17
                        color UI_TEXT_MUTED

            text __(cur_info["title"]) substitute False:
                font UI_FONT_BOLD
                size 22
                color UI_TEXT_PRIMARY

            text __(cur_info["desc"]) substitute False:
                font UI_FONT_BODY
                size 18
                color UI_TEXT_SECONDARY


################################################################################
## Вспомогательные компоненты
################################################################################

screen controls_callout_chip(kid, badge_text, desc_text, x_pos, y_pos, w, h, cur_key):
    $ is_sel = (cur_key == kid)
    button:
        pos (x_pos, y_pos)
        xsize w
        ysize h
        background (UI_FRAME_BTN_SEL if is_sel else UI_FRAME_CARD_IDLE)
        hover_background UI_FRAME_BTN_HOVER
        hover_sound UI_SFX_HOVER
        activate_sound UI_SFX_CLICK
        action [SetVariable("selected_control_key", kid), SetVariable("hovered_control_key", kid)]
        hovered SetVariable("hovered_control_key", kid)
        unhovered SetVariable("hovered_control_key", "")
        padding (10, 4)

        hbox:
            align (0.5, 0.5)
            spacing 6
            text __(badge_text) substitute False:
                font UI_FONT_BOLD
                size 14
                color ("#ffffff" if is_sel else UI_ACCENT_ICE)
                yalign 0.5
            text __(desc_text) substitute False:
                font UI_FONT_BODY
                size 14
                color ("#e8f3ff" if is_sel else UI_TEXT_SECONDARY)
                yalign 0.5


screen controls_hotspot(kid, x_pos, y_pos, w, h):
    button:
        pos (x_pos, y_pos)
        xsize w
        ysize h
        background None
        hover_background Solid("#9cd5ff26")
        hover_sound UI_SFX_HOVER
        activate_sound UI_SFX_CLICK
        action [SetVariable("selected_control_key", kid), SetVariable("hovered_control_key", kid)]
        hovered SetVariable("hovered_control_key", kid)
        unhovered SetVariable("hovered_control_key", "")
