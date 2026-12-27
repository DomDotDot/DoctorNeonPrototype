# ==============================================================================
# Менеджер DLC и загружаемого контента — Единый стиль «Сумеречная гортензия»
# ==============================================================================

screen dlc_selection_screen(all_dlcs, is_first_run=False):
    modal True
    default selection_map = get_dlc_initial_selection(all_dlcs, is_first_run)

    use ui_menu_backdrop(dim_alpha=0.70)
    key "game_menu" action Return({})

    fixed:
        align (0.5, 0.5)
        xsize 1140
        ysize 820
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 1140
            ysize 750

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (44, 28)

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
                            text _("Менеджер DLC и контента") style "twilight_title_text" xalign 0.5
                            if is_first_run:
                                text _("Обнаружен первый запуск. Рекомендуется загрузить выбранные файлы.") style "twilight_subtitle_text" xalign 0.5
                            else:
                                text _("Управление дополнительными пакетами и материалами.") style "twilight_subtitle_text" xalign 0.5

                        use ui_section_divider()

                    viewport:
                        xpos 0
                        ypos 102
                        scrollbars "vertical"
                        mousewheel True
                        draggable True
                        xfill True
                        ysize 592
                        side_spacing 14

                        vbox:
                            spacing 12
                            xfill True

                            for item in all_dlcs:
                                $ dlc_status = get_dlc_status(item)
                                $ is_selected = selection_map.get(item['id'], False)

                                button:
                                    action ToggleDict(selection_map, item['id'])
                                    xfill True
                                    padding (18, 14)
                                    background (UI_FRAME_CARD_SEL if is_selected else UI_FRAME_CARD_IDLE)
                                    hover_background UI_FRAME_CARD_HOVER
                                    hover_sound UI_SFX_CARD_HOVER
                                    activate_sound (UI_SFX_TOGGLE_OFF if is_selected else UI_SFX_TOGGLE_ON)

                                    hbox:
                                        spacing 18
                                        yalign 0.5
                                        xfill True

                                        # Чекбокс
                                        frame:
                                            xsize 34
                                            ysize 34
                                            padding (0, 0)
                                            background (Solid(UI_STATUS_INFO_BG) if is_selected else Solid("#0b162ecc"))
                                            yalign 0.5
                                            if is_selected:
                                                add "gui/icons/ic_check.png" at ui_icon_tf(22, UI_ACCENT_ICE)

                                        vbox:
                                            spacing 3
                                            yalign 0.5
                                            xfill True
                                            text "[item['title']!t]" font UI_FONT_BOLD size 22 color UI_TEXT_PRIMARY
                                            text "[item['desc']!t]" font UI_FONT_BODY size 18 color UI_TEXT_SECONDARY

                                        frame:
                                            xalign 1.0
                                            yalign 0.5
                                            background (
                                                Solid(UI_STATUS_OK_BG) if dlc_status == "installed"
                                                else (Solid(UI_STATUS_WARN_BG) if dlc_status == "outdated" else Solid(UI_STATUS_DANGER_BG))
                                            )
                                            padding (14, 6)
                                            if dlc_status == "installed":
                                                text _("Установлено") font UI_FONT_BOLD size 17 color UI_STATUS_OK
                                            elif dlc_status == "outdated":
                                                text _("Требуется обновление") font UI_FONT_BOLD size 17 color UI_STATUS_WARN
                                            else:
                                                text _("Отсутствует") font UI_FONT_BOLD size 17 color UI_STATUS_DANGER

            use ui_panel_hydrangeas(tl_size=145, br_size=110)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 768
            xsize 1140
            ysize 52

            hbox:
                xalign 0.5
                yalign 0.5
                spacing 24

                textbutton _("Начать загрузку"):
                    action Return(selection_map)
                    style "twilight_button"
                    xsize 280
                    ysize 52

                textbutton _("Закрыть"):
                    action Return({})
                    style "twilight_button_secondary"
                    xsize 220
                    ysize 52


screen dlc_progress_screen():
    modal True
    zorder 200

    timer 0.1 repeat True action Function(renpy.restart_interaction)
    add Solid("#050b18d9")

    fixed:
        align (0.5, 0.5)
        xsize 860
        ysize 440

        frame:
            background UI_FRAME_PANEL
            xfill True
            yfill True
            padding (46, 36)

            vbox:
                spacing 18
                xfill True
                yalign 0.5

                if dlc_state["current_item"]:
                    text "[dlc_state['current_item']['title']!t]" style "twilight_title_text" size 32 xalign 0.5
                    if dlc_state.get("resolved_tag"):
                        text "[dlc_state['resolved_tag']]" font UI_FONT_MEDIUM size 16 color UI_TEXT_MUTED xalign 0.5

                if dlc_state["phase"] == "init":
                    text _("Подготовка...") font UI_FONT_BODY size 21 color UI_TEXT_SECONDARY xalign 0.5
                elif dlc_state["phase"] == "connecting":
                    text _("Подключение к серверу...") font UI_FONT_BODY size 21 color UI_TEXT_SECONDARY xalign 0.5
                elif dlc_state["phase"] == "waiting":
                    text _("Повторное подключение...") font UI_FONT_BODY size 21 color UI_STATUS_WARN xalign 0.5
                elif dlc_state["phase"] == "downloading":
                    $ cur_fmt = "{:.1f}".format(dlc_state['mb_cur'])
                    $ tot_fmt = "{:.1f}".format(dlc_state['mb_total'])
                    text _("Загрузка: [cur_fmt] из [tot_fmt] МБ") font UI_FONT_SEMIBOLD size 22 color UI_ACCENT_ICE xalign 0.5
                elif dlc_state["phase"] == "verifying":
                    text _("Проверка целостности архива...") font UI_FONT_SEMIBOLD size 22 color UI_ACCENT_ICE xalign 0.5
                elif dlc_state["phase"] == "unzipping":
                    text _("Распаковка и установка...") font UI_FONT_SEMIBOLD size 22 color UI_STATUS_WARN xalign 0.5
                elif dlc_state["phase"] == "done":
                    text _("Готово!") font UI_FONT_BOLD size 24 color UI_STATUS_OK xalign 0.5
                elif dlc_state["phase"] == "cancelled":
                    text _("Отменено") font UI_FONT_BODY size 21 color UI_TEXT_SECONDARY xalign 0.5
                elif dlc_state["phase"] == "error":
                    text _("Ошибка загрузки") font UI_FONT_BOLD size 26 color UI_STATUS_DANGER xalign 0.5
                    text "[dlc_state['error_msg']!t]" font UI_FONT_BODY size 19 color UI_TEXT_SECONDARY xalign 0.5

                bar:
                    value dlc_state['progress']
                    range 1.0
                    xfill True
                    ysize 16
                    style "twilight_progress_bar"

                null height 10

                if dlc_state["phase"] == "error":
                    hbox:
                        xalign 0.5
                        spacing 24
                        textbutton _("Повторить") action Function(start_download_dlc, dlc_state['current_item']) style "twilight_button" xsize 220 ysize 48
                        textbutton _("Пропустить") action Return("skip") style "twilight_button_secondary" xsize 220 ysize 48

                elif dlc_state["phase"] == "done":
                    timer 1.0 action Return("next")

                elif dlc_state["phase"] == "cancelled":
                    timer 0.2 action Return("cancel")

                else:
                    textbutton _("Отмена") action Function(cancel_download) style "twilight_button_danger" xsize 220 ysize 48 xalign 0.5

        use ui_panel_hydrangeas(tl_size=130, br_size=100)


label dlc_check_sequence:

    if persistent.dlc_setup_completed is None:
        $ is_first_time = True
    else:
        $ is_first_time = False

    python:
        missing_any = False
        for d in dlc_catalog:
            if not is_dlc_installed(d):
                missing_any = True
                break

    if not is_first_time and not missing_any:
        return

    call dlc_manager_main(is_first_time) from _call_dlc_manager_main

    $ persistent.dlc_setup_completed = True
    return


label dlc_manager_main(first_run=False, is_in_game=False):

    call screen dlc_selection_screen(dlc_catalog, first_run)
    $ selected_map = _return

    if not isinstance(selected_map, dict):
        return

    python:
        queue = []
        for item in dlc_catalog:
            if selected_map.get(item['id'], False):
                queue.append(item)

    if not queue:
        return

    $ q_len = len(queue)
    $ q_idx = 0
    $ installed_any = False

    while q_idx < q_len:
        $ item = queue[q_idx]
        $ start_download_dlc(item)
        call screen dlc_progress_screen
        $ res = _return

        if res == "next":
            $ installed_any = True
        elif res == "skip":
            pass
        else:
            return

        $ q_idx += 1

    if installed_any:
        python:
            if is_in_game:
                renpy.save("auto-dlc", "Обновление файлов DLC")
                persistent.dlc_reload_save = "auto-dlc"

            renpy.notify(_("Установка завершена. Выполняется перезапуск..."))

        $ renpy.pause(2.0, hard=True)
        $ renpy.utter_restart()

    return
