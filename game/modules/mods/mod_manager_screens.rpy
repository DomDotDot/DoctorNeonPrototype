# ==============================================================================
# Semitone Resonance — Менеджер модификаций и коммьюнити-контента
# Единый стиль «Сумеречная гортензия»
# ==============================================================================

screen mod_manager_screen():
    tag menu
    zorder 50
    modal True

    use ui_menu_backdrop(dim_alpha=0.66)
    key "game_menu" action Return()

    fixed:
        align (0.5, 0.5)
        xsize 1380
        ysize 920
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 1380
            ysize 854

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (42, 26)

                fixed:
                    xfill True
                    yfill True

                    # Заголовок (со сдвигом от гортензии) и мастер-переключатель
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
                                vbox:
                                    spacing 2
                                    text _("Коммьюнити-контент и моды") style "twilight_title_text" text_align 0.0
                                    text _("Сторонние модификации, модули и пользовательские переводы") style "twilight_hint_text"

                            if persistent.community_content_enabled:
                                textbutton _("Включено (Выключить)"):
                                    action Function(disable_community_content)
                                    style "twilight_button_ok"
                                    xsize 260
                                    ysize 46
                                    xalign 1.0
                            else:
                                textbutton _("Выключено (Включить)"):
                                    action Show("community_content_warning_modal")
                                    style "twilight_button_secondary"
                                    xsize 260
                                    ysize 46
                                    xalign 1.0

                        use ui_section_divider()

                    if not persistent.community_content_enabled:
                        frame:
                            xpos 0
                            ypos 100
                            style "twilight_card"
                            xfill True
                            ysize 702
                            padding (40, 40)

                            vbox:
                                align (0.5, 0.5)
                                spacing 18

                                add "gui/icons/ic_lock.png" at ui_icon_tf(48, UI_STATUS_WARN)
                                text _("Коммьюнити-контент отключён") font UI_FONT_DISPLAY_BOLD size 30 color UI_STATUS_WARN xalign 0.5
                                text _("Сторонние модификации и пользовательские локализации скрыты и не загружаются в память игры.\nЧтобы просмотреть установленные дополнения и активировать их, включите поддержку ниже."):
                                    font UI_FONT_BODY
                                    size 20
                                    color UI_TEXT_SECONDARY
                                    text_align 0.5
                                    xalign 0.5

                                null height 8

                                hbox:
                                    xalign 0.5
                                    spacing 18
                                    textbutton _("Включить коммьюнити-контент"):
                                        action Show("community_content_warning_modal")
                                        style "twilight_button_ok"
                                        xsize 340
                                        ysize 52

                                    button:
                                        style "twilight_button_secondary"
                                        xsize 260
                                        ysize 52
                                        action Function(open_mods_folder)
                                        hbox:
                                            align (0.5, 0.5)
                                            spacing 10
                                            add "gui/icons/ic_folder.png" at ui_icon_interactive(20)
                                            text _("Папка mods/") style "twilight_button_secondary_text"

                    else:
                        $ all_mods = get_discovered_mods()
                        $ filtered_mods = get_filtered_mods()
                        $ enabled_count = len(getattr(persistent, "enabled_mods", []))

                        vbox:
                            xpos 0
                            ypos 100
                            spacing 12
                            xfill True

                            # Поиск, фильтры и сортировка
                            frame:
                                style "twilight_card"
                                padding (16, 12)
                                xfill True

                                hbox:
                                    spacing 12
                                    yalign 0.5
                                    xfill True

                                    # Поиск
                                    hbox:
                                        spacing 6
                                        yalign 0.5

                                        $ search_btn_text = mod_search_query if mod_search_query else _("Поиск...")
                                        button:
                                            style "twilight_mini_btn"
                                            padding (14, 8)
                                            action Show("mod_search_modal")
                                            hbox:
                                                spacing 8
                                                yalign 0.5
                                                add "gui/icons/ic_search.png" at ui_icon_tf(18, UI_ACCENT_ICE if mod_search_query else UI_TEXT_MUTED)
                                                text search_btn_text font UI_FONT_MEDIUM size 18 color (UI_ACCENT_ICE if mod_search_query else UI_TEXT_SECONDARY)

                                        if mod_search_query:
                                            button:
                                                style "twilight_mini_btn"
                                                xsize 38
                                                ysize 38
                                                padding (0, 0)
                                                action Function(clear_mod_search_query)
                                                tooltip _("Очистить поиск")
                                                add "gui/icons/ic_close.png" at ui_icon_tf(16, UI_STATUS_DANGER)

                                    # Фильтры
                                    hbox:
                                        spacing 6
                                        yalign 0.5

                                        for _fid, _flbl in [("all", _("Все")), ("translation", _("Переводы")), ("asset_replacement", _("Ассеты")), ("modular", _("Модули")), ("active", _("Активные"))]:
                                            button:
                                                style "twilight_mini_btn"
                                                selected (mod_category_filter == _fid)
                                                padding (12, 8)
                                                action Function(set_mod_category_filter, _fid)
                                                text _flbl style "twilight_mini_btn_text" size 17

                                    # Сортировка
                                    $ sort_label = _("По приоритету") if mod_sort_mode == "priority" else (_("По имени A-Z") if mod_sort_mode == "name" else _("По автору"))
                                    textbutton sort_label:
                                        style "twilight_mini_btn"
                                        text_style "twilight_mini_btn_text"
                                        xalign 1.0
                                        yalign 0.5
                                        action Function(cycle_mod_sort_mode)

                            # Статистика
                            hbox:
                                xfill True
                                yalign 0.5
                                text _("Показано: {0} из {1}  •  Активно: {2}").format(len(filtered_mods), len(all_mods), enabled_count):
                                    style "twilight_hint_text"
                                    yalign 0.5

                                if getattr(persistent, "mod_priorities", None):
                                    textbutton _("Сбросить приоритеты"):
                                        action Function(reset_mod_priorities)
                                        style "twilight_mini_btn"
                                        text_style "twilight_mini_btn_text"
                                        xalign 1.0

                        # Список модов (точная высота вьюпорта)
                        viewport:
                            xpos 0
                            ypos 216
                            scrollbars "vertical"
                            mousewheel True
                            draggable True
                            xfill True
                            ysize 586
                            side_spacing 14

                            if len(filtered_mods) == 0:
                                vbox:
                                    xalign 0.5
                                    yalign 0.5
                                    spacing 14
                                    null height 80
                                    add "gui/icons/ic_search.png" at ui_icon_tf(42, UI_TEXT_MUTED)
                                    text _("Модификации не найдены.") font UI_FONT_SEMIBOLD size 22 color UI_TEXT_PRIMARY xalign 0.5
                                    text _("Попробуйте изменить запрос поиска или выбранный фильтр.") font UI_FONT_BODY size 18 color UI_TEXT_MUTED xalign 0.5
                            else:
                                vbox:
                                    spacing 12
                                    xfill True

                                    for mod in filtered_mods:
                                        $ mod_id = mod["id"]
                                        $ is_active = is_mod_enabled(mod_id)
                                        $ icon_disp = get_mod_icon_displayable(mod)
                                        $ mod_type = mod.get("type", "general")
                                        $ cur_priority = get_mod_priority(mod_id)
                                        $ has_custom_pri = mod_id in getattr(persistent, "mod_priorities", {})
                                        $ has_settings = mod.get("has_settings", False)

                                        frame:
                                            background (UI_FRAME_CARD_SEL if is_active else UI_FRAME_CARD_IDLE)
                                            xfill True
                                            padding (16, 12)

                                            hbox:
                                                spacing 16
                                                yalign 0.5
                                                xfill True

                                                # Управление приоритетом
                                                vbox:
                                                    xsize 46
                                                    yalign 0.5
                                                    spacing 2

                                                    button:
                                                        style "twilight_mini_btn"
                                                        xsize 38
                                                        ysize 26
                                                        padding (0, 0)
                                                        xalign 0.5
                                                        action Function(adjust_mod_priority, mod_id, 1)
                                                        tooltip _("Повысить приоритет")
                                                        add "gui/icons/ic_up.png" at ui_icon_interactive(14)

                                                    text str(cur_priority):
                                                        font UI_FONT_BOLD
                                                        size 16
                                                        color (UI_ACCENT_ICE if has_custom_pri else UI_TEXT_MUTED)
                                                        xalign 0.5

                                                    button:
                                                        style "twilight_mini_btn"
                                                        xsize 38
                                                        ysize 26
                                                        padding (0, 0)
                                                        xalign 0.5
                                                        action Function(adjust_mod_priority, mod_id, -1)
                                                        tooltip _("Понизить приоритет")
                                                        add "gui/icons/ic_down.png" at ui_icon_interactive(14)

                                                # Превью-иконка 1:1
                                                frame:
                                                    xsize 76
                                                    ysize 76
                                                    padding (4, 4)
                                                    background (Solid("#9cd5ff33") if is_active else Solid("#0b162ecc"))
                                                    yalign 0.5

                                                    if icon_disp:
                                                        add icon_disp xsize 68 ysize 68 fit "contain" align (0.5, 0.5)
                                                    else:
                                                        add ("gui/icons/ic_globe.png" if mod_type == "translation" else "gui/icons/ic_puzzle.png") at ui_icon_tf(34, UI_ACCENT_ICE)

                                                # Информация о моде
                                                vbox:
                                                    spacing 4
                                                    xsize 680
                                                    yalign 0.5

                                                    hbox:
                                                        spacing 10
                                                        yalign 0.5
                                                        text mod["name"] font UI_FONT_BOLD size 22 color (UI_ACCENT_ICE if is_active else UI_TEXT_PRIMARY)
                                                        text ("v" + mod["version"]) font UI_FONT_MEDIUM size 17 color UI_TEXT_MUTED yalign 0.5

                                                        if mod_type == "translation":
                                                            text _("[[ПЕРЕВОД]]") substitute False font UI_FONT_BOLD size 15 color UI_ACCENT_ICE yalign 0.5
                                                        elif mod_type == "modular":
                                                            text _("[[МОДУЛЬ]]") substitute False font UI_FONT_BOLD size 15 color UI_STATUS_OK yalign 0.5
                                                        elif mod_type == "asset_replacement":
                                                            text _("[[АССЕТЫ]]") substitute False font UI_FONT_BOLD size 15 color UI_STATUS_WARN yalign 0.5
                                                        elif mod_type == "script":
                                                            text _("[[СЦЕНАРИЙ]]") substitute False font UI_FONT_BOLD size 15 color "#d8b4fe" yalign 0.5
                                                        else:
                                                            text _("[[МОД]]") substitute False font UI_FONT_BOLD size 15 color UI_TEXT_MUTED yalign 0.5

                                                    text (_("Автор: ") + mod["author"]) font UI_FONT_BODY size 18 color UI_TEXT_SECONDARY

                                                    if mod.get("description"):
                                                        text mod["description"] font UI_FONT_BODY size 17 color UI_TEXT_MUTED

                                                # Действия справа
                                                hbox:
                                                    xalign 1.0
                                                    yalign 0.5
                                                    spacing 10

                                                    if has_settings:
                                                        button:
                                                            style "twilight_mini_btn"
                                                            xsize 46
                                                            ysize 44
                                                            padding (0, 0)
                                                            action Show("mod_settings_screen", mod=mod)
                                                            tooltip _("Настройки модификации")
                                                            add "gui/icons/ic_settings.png" at ui_icon_interactive(22)

                                                    if is_active:
                                                        textbutton _("Активен"):
                                                            action Function(toggle_mod, mod_id)
                                                            style "twilight_button_ok"
                                                            xsize 160
                                                            ysize 44
                                                    else:
                                                        textbutton _("Отключён"):
                                                            action Function(toggle_mod, mod_id)
                                                            style "twilight_button_secondary"
                                                            xsize 160
                                                            ysize 44

            use ui_panel_hydrangeas(tl_size=150, br_size=115)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 872
            xsize 1380
            ysize 48

            hbox:
                spacing 12
                yalign 0.5

                button:
                    style "twilight_mini_btn"
                    padding (16, 10)
                    action Function(open_mods_folder)
                    hbox:
                        spacing 8
                        yalign 0.5
                        add "gui/icons/ic_folder.png" at ui_icon_interactive(18)
                        text _("Папка модов") style "twilight_mini_btn_text"

                button:
                    style "twilight_mini_btn"
                    padding (16, 10)
                    action Function(rescan_mods)
                    hbox:
                        spacing 8
                        yalign 0.5
                        add "gui/icons/ic_reset.png" at ui_icon_interactive(18)
                        text _("Обновить") style "twilight_mini_btn_text"

            textbutton _("Назад"):
                action Return()
                style "twilight_button_secondary"
                xsize 190
                ysize 44
                xalign 1.0
                yalign 0.5


################################################################################
## Экран настроек отдельного мода
################################################################################

screen mod_settings_screen(mod):
    modal True
    zorder 250

    add Solid("#050b18cc")

    fixed:
        align (0.5, 0.5)
        xsize 960
        ysize 720

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 960
            ysize 654

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (42, 26)

                $ schema = mod.get("settings_schema") or {}
                $ options = schema.get("options", [])
                $ _has_mod_desc = bool(schema.get("description"))

                fixed:
                    xfill True
                    yfill True

                    vbox:
                        xpos 0
                        ypos 0
                        xfill True
                        spacing 12

                        frame:
                            background None
                            padding (UI_HEADER_FLOWER_PAD, 0, 0, 0)
                            hbox:
                                spacing 12
                                yalign 0.5
                                add "gui/icons/ic_settings.png" at ui_icon_tf(26, UI_ACCENT_ICE)
                                text (_("Настройки: ") + mod["name"]) font UI_FONT_DISPLAY_BOLD size 30 color UI_TEXT_PRIMARY yalign 0.5

                        if _has_mod_desc:
                            text schema["description"] font UI_FONT_BODY size 18 color UI_TEXT_SECONDARY

                        use ui_section_divider()

                    viewport:
                        xpos 0
                        ypos (104 if _has_mod_desc else 70)
                        scrollbars "vertical"
                        mousewheel True
                        draggable True
                        xfill True
                        ysize (498 if _has_mod_desc else 532)
                        side_spacing 12

                        if len(options) == 0:
                            vbox:
                                xalign 0.5
                                yalign 0.5
                                null height 100
                                text _("У этого мода нет доступных параметров конфигурации.") font UI_FONT_BODY size 20 color UI_TEXT_MUTED xalign 0.5
                        else:
                            vbox:
                                spacing 12
                                xfill True

                                for opt in options:
                                    $ opt_id = opt.get("id")
                                    $ opt_name = opt.get("name", opt_id)
                                    $ opt_type = opt.get("type", "toggle")
                                    $ opt_desc = opt.get("description", "")
                                    $ cur_val = get_mod_setting(mod["id"], opt_id, opt.get("default"))

                                    frame:
                                        style "twilight_card"
                                        xfill True

                                        hbox:
                                            xfill True
                                            yalign 0.5
                                            spacing 16

                                            vbox:
                                                xsize 520
                                                spacing 3
                                                text opt_name font UI_FONT_SEMIBOLD size 20 color UI_TEXT_PRIMARY
                                                if opt_desc:
                                                    text opt_desc font UI_FONT_BODY size 17 color UI_TEXT_SECONDARY

                                            frame:
                                                xalign 1.0
                                                yalign 0.5
                                                background None

                                                if opt_type == "toggle":
                                                    textbutton (_("ВКЛ") if cur_val else _("ВЫКЛ")):
                                                        action Function(toggle_mod_setting, mod["id"], opt_id)
                                                        style ("twilight_button_ok" if cur_val else "twilight_button_secondary")
                                                        xsize 140
                                                        ysize 42

                                                elif opt_type == "slider":
                                                    $ min_v = opt.get("min", 0)
                                                    $ max_v = opt.get("max", 100)
                                                    $ step_v = opt.get("step", 5)

                                                    hbox:
                                                        spacing 8
                                                        yalign 0.5

                                                        textbutton "−":
                                                            action Function(adjust_slider_setting, mod["id"], opt_id, -step_v, min_v, max_v)
                                                            style "twilight_mini_btn"
                                                            text_style "twilight_mini_btn_text"
                                                            xsize 42

                                                        text str(cur_val) font UI_FONT_BOLD size 19 color UI_ACCENT_ICE yalign 0.5 xsize 54 text_align 0.5

                                                        textbutton "+":
                                                            action Function(adjust_slider_setting, mod["id"], opt_id, step_v, min_v, max_v)
                                                            style "twilight_mini_btn"
                                                            text_style "twilight_mini_btn_text"
                                                            xsize 42

                                                elif opt_type == "choice":
                                                    $ choices_list = opt.get("choices", [])
                                                    python:
                                                        choice_val = cur_val.get("value", cur_val.get("label")) if isinstance(cur_val, dict) else cur_val
                                                        display_label = choice_val
                                                        for c in choices_list:
                                                            if isinstance(c, dict):
                                                                if c.get("value") == choice_val:
                                                                    display_label = c.get("label", choice_val)
                                                                    break
                                                            elif c == choice_val:
                                                                display_label = c
                                                                break
                                                        safe_choice_text = str(display_label).replace("{", "{{").replace("}", "}}").replace("[", "[[").replace("]", "]]")

                                                    textbutton safe_choice_text:
                                                        action Function(cycle_choice_setting, mod["id"], opt_id, choices_list)
                                                        style "twilight_mini_btn"
                                                        text_style "twilight_mini_btn_text"

                                                elif opt_type == "input":
                                                    $ safe_input_val = str(cur_val).replace("{", "{{").replace("}", "}}").replace("[", "[[").replace("]", "]]")
                                                    textbutton ("« " + safe_input_val + " »"):
                                                        action Show("mod_text_input_modal", title=_("Изменить: ") + opt_name, current_val=str(cur_val), mod_id=mod["id"], opt_id=opt_id)
                                                        style "twilight_mini_btn"
                                                        text_style "twilight_mini_btn_text"

            use ui_panel_hydrangeas(tl_size=135, br_size=105)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 672
            xsize 960
            ysize 48

            hbox:
                xalign 0.5
                yalign 0.5
                spacing 24

                textbutton _("Сбросить по умолчанию"):
                    action Function(reset_mod_settings, mod["id"])
                    style "twilight_button_secondary"
                    xsize 280
                    ysize 46

                textbutton _("Закрыть"):
                    action Hide("mod_settings_screen")
                    style "twilight_button"
                    xsize 220
                    ysize 46

    key "game_menu" action Hide("mod_settings_screen")


################################################################################
## Модальное окно поиска
################################################################################

screen mod_search_modal():
    modal True
    zorder 350

    on "show" action Function(ui_sfx_play, "panel_open")
    add Solid("#050b18cc")
    default search_input = mod_search_query

    fixed:
        align (0.5, 0.5)
        xsize 680
        ysize 340

        frame:
            background UI_FRAME_PANEL
            xfill True
            yfill True
            padding (42, 32)

            vbox:
                spacing 16
                xfill True
                yalign 0.5

                text _("Поиск модификаций") font UI_FONT_DISPLAY_BOLD size 28 color UI_ACCENT_ICE xalign 0.5
                text _("Введите часть названия, автора или описания:") font UI_FONT_BODY size 18 color UI_TEXT_SECONDARY xalign 0.5

                frame:
                    style "twilight_inset_frame"
                    xfill True
                    input:
                        value ScreenVariableInputValue("search_input")
                        length 35
                        font UI_FONT_BODY
                        size 22
                        color UI_TEXT_PRIMARY

                hbox:
                    spacing 16
                    xalign 0.5

                    textbutton _("Применить"):
                        action [Function(set_mod_search_query, search_input), Hide("mod_search_modal")]
                        style "twilight_button"
                        xsize 180
                        ysize 46

                    textbutton _("Сбросить"):
                        action [Function(clear_mod_search_query), Hide("mod_search_modal")]
                        style "twilight_button_secondary"
                        xsize 160
                        ysize 46

                    textbutton _("Отмена"):
                        action Hide("mod_search_modal")
                        style "twilight_button_secondary"
                        xsize 160
                        ysize 46

        use ui_panel_hydrangeas(tl_size=120, br_size=90)

    key "game_menu" action [Function(ui_sfx_play, "panel_close"), Hide("mod_search_modal")]


################################################################################
## Модальное окно текстового ввода настройки
################################################################################

screen mod_text_input_modal(title, current_val, mod_id, opt_id):
    modal True
    zorder 350

    on "show" action Function(ui_sfx_play, "panel_open")
    add Solid("#050b18cc")
    default input_val = current_val

    fixed:
        align (0.5, 0.5)
        xsize 680
        ysize 310

        frame:
            background UI_FRAME_PANEL
            xfill True
            yfill True
            padding (42, 32)

            vbox:
                spacing 18
                xfill True
                yalign 0.5

                text title font UI_FONT_DISPLAY_BOLD size 26 color UI_ACCENT_ICE xalign 0.5

                frame:
                    style "twilight_inset_frame"
                    xfill True
                    input:
                        value ScreenVariableInputValue("input_val")
                        length 40
                        font UI_FONT_BODY
                        size 22
                        color UI_TEXT_PRIMARY

                hbox:
                    spacing 20
                    xalign 0.5

                    textbutton _("Сохранить"):
                        action [Function(set_mod_setting, mod_id, opt_id, input_val), Hide("mod_text_input_modal")]
                        style "twilight_button_ok"
                        xsize 200
                        ysize 46

                    textbutton _("Отмена"):
                        action Hide("mod_text_input_modal")
                        style "twilight_button_secondary"
                        xsize 180
                        ysize 46

        use ui_panel_hydrangeas(tl_size=120, br_size=90)

    key "game_menu" action [Function(ui_sfx_play, "panel_close"), Hide("mod_text_input_modal")]


################################################################################
## Модальное окно предупреждения о стороннем контенте
################################################################################

screen community_content_warning_modal():
    modal True
    zorder 300

    on "show" action Function(ui_sfx_play, "panel_open")
    add Solid("#050b18cc")

    fixed:
        align (0.5, 0.5)
        xsize 860
        ysize 540

        frame:
            background UI_FRAME_PANEL
            xfill True
            yfill True
            padding (46, 36)

            vbox:
                spacing 18
                xfill True
                yalign 0.5

                hbox:
                    xalign 0.5
                    spacing 14
                    add "gui/icons/ic_warning.png" at ui_icon_tf(30, UI_STATUS_WARN)
                    text _("Внимание: сторонний контент") font UI_FONT_DISPLAY_BOLD size 32 color UI_STATUS_WARN yalign 0.5

                use ui_section_divider(width=580)

                vbox:
                    spacing 10
                    xfill True
                    text _("Модификации и коммьюнити-контент создаются сторонними авторами.") font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                    text _("Они могут работать нестабильно, вызывать ошибки, портить сохранения или приводить к вылетам игры.") font UI_FONT_BODY size 20 color UI_TEXT_PRIMARY
                    text _("Разработчики игры не несут ответственности за работу сторонних модов.") font UI_FONT_BODY size 19 color UI_TEXT_SECONDARY
                    text _("Используйте пользовательский контент с осторожностью.") font UI_FONT_BOLD size 20 color UI_STATUS_DANGER

                text _("Вы действительно хотите включить поддержку коммьюнити-контента?") font UI_FONT_SEMIBOLD size 20 color UI_TEXT_PRIMARY xalign 0.5

                hbox:
                    xalign 0.5
                    spacing 24

                    textbutton _("Включить"):
                        action [Function(enable_community_content), Hide("community_content_warning_modal")]
                        style "twilight_button_ok"
                        xsize 240
                        ysize 52

                    textbutton _("Отмена"):
                        action Hide("community_content_warning_modal")
                        style "twilight_button_secondary"
                        xsize 240
                        ysize 52

        use ui_panel_hydrangeas(tl_size=135, br_size=105)

    key "game_menu" action Hide("community_content_warning_modal")


################################################################################
## Экраны оверлеев модов (Mod API Overlays)
################################################################################

screen mod_main_menu_overlays():
    zorder 45
    if getattr(persistent, "community_content_enabled", False):
        $ _active_overlays = get_active_mod_overlays(category="main_menu")
        for _ov in _active_overlays:
            if renpy.has_screen(_ov):
                use expression _ov

screen mod_ingame_overlays():
    zorder 75
    if getattr(persistent, "community_content_enabled", False):
        $ _active_ingame = get_active_mod_overlays(category="ingame")
        for _ov in _active_ingame:
            if renpy.has_screen(_ov):
                use expression _ov

init python:
    if "mod_ingame_overlays" not in config.overlay_screens:
        config.overlay_screens.append("mod_ingame_overlays")
