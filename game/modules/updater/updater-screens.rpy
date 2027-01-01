# ==============================================================================
# Экраны системы обновлений — Единый стиль «Сумеречная гортензия»
# ==============================================================================

screen updater_prompt_screen():
    modal True
    zorder 300

    add Solid("#050b18cc")

    fixed:
        align (0.5, 0.5)
        xsize 760
        ysize 400

        frame:
            background UI_FRAME_PANEL
            xfill True
            yfill True
            padding (46, 36)

            vbox:
                spacing 18
                xfill True
                yalign 0.5

                text _("Доступно обновление") style "twilight_title_text" size 36 xalign 0.5
                use ui_section_divider(width=500)

                $ new_ver = updater_state['new_version']
                text _("Найдена новая версия игры: [new_ver!t]") font UI_FONT_BOLD size 23 color UI_ACCENT_ICE xalign 0.5
                text _("Хотите скачать и установить её сейчас?") font UI_FONT_BODY size 20 color UI_TEXT_SECONDARY xalign 0.5

                null height 10

                hbox:
                    xalign 0.5
                    spacing 24
                    textbutton _("Обновить") action Return("update") style "twilight_button_ok" xsize 240 ysize 50
                    textbutton _("Позже") action Return("cancel") style "twilight_button_secondary" xsize 240 ysize 50

        use ui_panel_hydrangeas(tl_size=130, br_size=100)


screen updater_catalog_screen():
    modal True
    zorder 300

    timer 0.1 repeat True action Function(renpy.restart_interaction)
    add Solid("#050b18cc")

    fixed:
        align (0.5, 0.5)
        xsize 1160
        ysize 840

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 1160
            ysize 772

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (44, 28)

                if updater_state["status"] in ["downloading", "running", "error"]:
                    vbox:
                        spacing 18
                        xfill True
                        yalign 0.5

                        text _("Обновление до версии [updater_state['new_version']]") style "twilight_title_text" size 34 xalign 0.5
                        use ui_section_divider()
                        null height 24

                        if updater_state["status"] == "downloading":
                            $ cur_fmt = "{:.1f}".format(updater_state['mb_cur'])
                            $ tot_fmt = "{:.1f}".format(updater_state['mb_total'])
                            text _("Загрузка установщика: [cur_fmt] из [tot_fmt] МБ") xalign 0.5 font UI_FONT_SEMIBOLD size 24 color UI_TEXT_PRIMARY

                            bar:
                                value updater_state['progress']
                                range 1.0
                                ysize 18
                                xsize 760
                                xalign 0.5
                                style "twilight_progress_bar"

                        elif updater_state["status"] == "running":
                            text _("Запуск мастера установки...") xalign 0.5 color UI_STATUS_OK font UI_FONT_BOLD size 28
                            text _("Сейчас игра будет автоматически закрыта.") xalign 0.5 font UI_FONT_BODY size 20 color UI_TEXT_SECONDARY
                            timer 1.5 action Quit(confirm=False)

                        elif updater_state["status"] == "error":
                            text _("Ошибка обновления") color UI_STATUS_DANGER xalign 0.5 font UI_FONT_DISPLAY_BOLD size 34
                            text "[updater_state['error_msg']!t]" font UI_FONT_BODY size 20 xalign 0.5 color UI_TEXT_SECONDARY

                else:
                    fixed:
                        xfill True
                        yfill True

                        vbox:
                            xpos 0
                            ypos 0
                            xfill True
                            spacing 14

                            vbox:
                                xalign 0.5
                                spacing 4
                                text _("Доступные версии игры") style "twilight_title_text" xalign 0.5
                                text _("Выберите канал и сборку для скачивания.") style "twilight_subtitle_text" xalign 0.5

                            use ui_section_divider()

                            hbox:
                                xalign 0.5
                                spacing 20
                                $ is_stable = updater_state["selected_track"] == "stable"
                                $ is_early = updater_state["selected_track"] == "early"

                                textbutton _("Stable Releases"):
                                    style "twilight_tab_btn"
                                    text_style "twilight_tab_text"
                                    xsize 280
                                    ysize 50
                                    selected is_stable
                                    action SetDict(updater_state, "selected_track", "stable")

                                textbutton _("Early Access"):
                                    style "twilight_tab_btn"
                                    text_style "twilight_tab_text"
                                    xsize 280
                                    ysize 50
                                    selected is_early
                                    action SetDict(updater_state, "selected_track", "early")

                        viewport:
                            xpos 0
                            ypos 164
                            scrollbars "vertical"
                            mousewheel True
                            draggable True
                            xfill True
                            ysize 552
                            side_spacing 14

                            vbox:
                                spacing 12
                                xfill True
                                $ rel_list = updater_state["releases"].get(updater_state["selected_track"], [])

                                if not rel_list:
                                    null height 100
                                    text _("В этом канале нет доступных версий.") xalign 0.5 color UI_TEXT_MUTED font UI_FONT_BODY size 22

                                for item in rel_list:
                                    $ is_sel = (updater_state["selected_release"] == item)
                                    $ has_exe = item["exe_url"] is not None

                                    button:
                                        action SetDict(updater_state, "selected_release", item)
                                        xfill True
                                        padding (22, 16)
                                        background (UI_FRAME_CARD_SEL if is_sel else UI_FRAME_CARD_IDLE)
                                        hover_background UI_FRAME_CARD_HOVER
                                        hover_sound UI_SFX_CARD_HOVER
                                        activate_sound UI_SFX_CARD_CLICK

                                        hbox:
                                            spacing 20
                                            xfill True
                                            yalign 0.5
                                            vbox:
                                                spacing 3
                                                xfill True
                                                text "[item['name']!t]" font UI_FONT_BOLD size 22 color (UI_ACCENT_ICE if is_sel else UI_TEXT_PRIMARY)
                                                text _("Версия: [item['version']]") font UI_FONT_BODY size 18 color UI_TEXT_SECONDARY

                                            frame:
                                                xalign 1.0
                                                yalign 0.5
                                                background (Solid(UI_STATUS_OK_BG) if has_exe else Solid(UI_STATUS_DANGER_BG))
                                                padding (14, 6)
                                                if has_exe:
                                                    text _("Установщик доступен") color UI_STATUS_OK font UI_FONT_BOLD size 17
                                                else:
                                                    text _("Нет установщика") color UI_STATUS_DANGER font UI_FONT_BOLD size 17

            use ui_panel_hydrangeas(tl_size=145, br_size=110)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 790
            xsize 1160
            ysize 50

            if updater_state["status"] == "downloading":
                textbutton _("Отмена загрузки"):
                    action [Function(cancel_update), Return("cancel")]
                    style "twilight_button_danger"
                    xsize 300
                    ysize 50
                    xalign 0.5
                    yalign 0.5
            elif updater_state["status"] == "error":
                textbutton _("Закрыть"):
                    action Return("cancel")
                    style "twilight_button_secondary"
                    xsize 260
                    ysize 50
                    xalign 0.5
                    yalign 0.5
            elif updater_state["status"] != "running":
                hbox:
                    xalign 0.5
                    yalign 0.5
                    spacing 24

                    $ sel_item = updater_state.get("selected_release")
                    $ can_install = sel_item and sel_item.get("exe_url")

                    textbutton _("Установить"):
                        action If(can_install, true=Function(start_game_update, sel_item), false=None)
                        style ("twilight_button_ok" if can_install else "twilight_button_secondary")
                        sensitive bool(can_install)
                        xsize 280
                        ysize 50

                    textbutton _("Закрыть") action Return("close") style "twilight_button_secondary" xsize 220 ysize 50


label show_updater_prompt:
    call screen updater_prompt_screen()
    $ res = _return
    if res == "update":
        call screen updater_catalog_screen()
    return


screen update_popup_screen(note):
    modal True
    zorder 2000

    on "show" action Function(ui_sfx_play, "panel_open")
    add Solid("#050b18cc")

    fixed:
        align (0.5, 0.5)
        xsize 700
        ysize 410

        frame:
            background UI_FRAME_PANEL
            xfill True
            yfill True
            padding (44, 34)

            vbox:
                spacing 16
                xfill True
                yalign 0.5

                text _("Доступно обновление") style "twilight_title_text" size 34 xalign 0.5
                use ui_section_divider(width=460)

                text _("Текущая версия: [config.version!t]") font UI_FONT_BODY size 18 color UI_TEXT_MUTED xalign 0.5
                text "[note.title!t]" font UI_FONT_BOLD size 22 color UI_ACCENT_ICE xalign 0.5
                text _("Подробности доступны в Центре уведомлений.") font UI_FONT_BODY size 19 color UI_TEXT_SECONDARY xalign 0.5 text_align 0.5

                null height 8

                hbox:
                    spacing 22
                    xalign 0.5

                    textbutton _("Подробнее") action [Hide("update_popup_screen"), ShowMenu("notification_center")] style "twilight_button" xsize 220 ysize 48
                    textbutton _("Позже") action Hide("update_popup_screen") style "twilight_button_secondary" xsize 200 ysize 48

        use ui_panel_hydrangeas(tl_size=130, br_size=100)
