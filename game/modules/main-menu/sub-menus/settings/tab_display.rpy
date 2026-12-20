################################################################################
## Раздел 1: Экран и текст (Display & Text) — «Сумеречная гортензия»
################################################################################

screen settings_tab_display():
    on "show" action Function(restart_text_preview)
    on "replace" action Function(restart_text_preview)

    $ cur_disp_mode = get_game_display_mode()
    $ cps_val = int(preferences.text_cps)
    $ cps_text = f"{cps_val} зн/с" if cps_val > 0 else _("Мгновенно")
    $ afm_val = int(preferences.afm_time) if getattr(preferences, "afm_time", 0) > 0 else 0
    $ afm_text = f"{afm_val} сек" if afm_val > 0 else _("Выкл")

    viewport:
        mousewheel True
        draggable True
        scrollbars "vertical"
        xfill True
        yfill True
        side_spacing 14

        vbox:
            spacing 16
            xfill True

            # Верхняя информационная строка
            frame:
                style "twilight_card"
                padding (22, 14)

                hbox:
                    spacing 16
                    yalign 0.5
                    xfill True

                    add "gui/icons/ic_display.png" at ui_icon_tf(28, UI_ACCENT_ICE)
                    vbox:
                        yalign 0.5
                        spacing 2
                        text _("Настройки экрана и вывода текста") style "twilight_card_title" size 22
                        text _("Режим окна, скорость печати реплик и поведение быстрого пропуска.") style "twilight_card_desc"

                    frame:
                        xalign 1.0
                        yalign 0.5
                        background Solid(UI_STATUS_INFO_BG)
                        padding (14, 6)
                        if cur_disp_mode == "fullscreen":
                            text _("Полный экран") font UI_FONT_BOLD size 17 color UI_ACCENT_ICE
                        elif cur_disp_mode == "borderless":
                            text _("Без рамок") font UI_FONT_BOLD size 17 color UI_STATUS_OK
                        else:
                            text _("Оконный режим") font UI_FONT_BOLD size 17 color UI_TEXT_PRIMARY

            # Две сбалансированные колонки
            hbox:
                spacing 20
                xfill True

                # --------------------------------------------------------------
                # ЛЕВАЯ КОЛОНКА: Режим экрана + Скорость текста
                # --------------------------------------------------------------
                vbox:
                    xsize 636
                    spacing 16

                    # Карточка 1: Режим окна
                    frame:
                        style "twilight_card"
                        vbox:
                            spacing 12
                            xfill True

                            hbox:
                                xfill True
                                yalign 0.5
                                text _("Режим экрана") style "twilight_section_title"
                                text _("Формат окна игры") style "twilight_hint_text" xalign 1.0 yalign 0.5

                            hbox:
                                spacing 10
                                xfill True

                                button:
                                    xsize 190
                                    ysize 50
                                    style "twilight_chip_btn"
                                    selected (cur_disp_mode == "window")
                                    action Function(set_game_display_mode, "window")
                                    text _("Оконный") style "twilight_chip_text"

                                button:
                                    xsize 190
                                    ysize 50
                                    style "twilight_chip_btn"
                                    selected (cur_disp_mode == "borderless")
                                    action Function(set_game_display_mode, "borderless")
                                    text _("Без рамок") style "twilight_chip_text"

                                button:
                                    xsize 190
                                    ysize 50
                                    style "twilight_chip_btn"
                                    selected (cur_disp_mode == "fullscreen")
                                    action Function(set_game_display_mode, "fullscreen")
                                    text _("Полный") style "twilight_chip_text"

                    # Карточка 2: Скорость диалогов и предпросмотр
                    frame:
                        style "twilight_card"
                        vbox:
                            spacing 14
                            xfill True

                            hbox:
                                xfill True
                                yalign 0.5
                                text _("Вывод текста") style "twilight_section_title"
                                text _("Динамика диалогов") style "twilight_hint_text" xalign 1.0 yalign 0.5

                            # Скорость печати
                            vbox:
                                spacing 6
                                xfill True
                                hbox:
                                    xfill True
                                    yalign 0.5
                                    text _("Скорость печати") font UI_FONT_MEDIUM size 19 color UI_TEXT_PRIMARY yalign 0.5
                                    hbox:
                                        xalign 1.0
                                        yalign 0.5
                                        spacing 10
                                        text cps_text font UI_FONT_BOLD size 19 color (UI_STATUS_OK if cps_val == 0 else UI_ACCENT_ICE) yalign 0.5
                                        button:
                                            style "twilight_mini_btn"
                                            xsize 38
                                            ysize 34
                                            padding (0, 0)
                                            action Preference("text speed", 25)
                                            tooltip _("Сбросить скорость текста (25 зн/с)")
                                            add "gui/icons/ic_reset.png" at ui_icon_interactive(18)

                                bar value Preference("text speed") style "twilight_slider_bar" changed ui_sfx_make_slider_cb(200.0)

                            # Время авточтения
                            vbox:
                                spacing 6
                                xfill True
                                hbox:
                                    xfill True
                                    yalign 0.5
                                    text _("Задержка авточтения") font UI_FONT_MEDIUM size 19 color UI_TEXT_PRIMARY yalign 0.5
                                    hbox:
                                        xalign 1.0
                                        yalign 0.5
                                        spacing 10
                                        text afm_text font UI_FONT_BOLD size 19 color (UI_TEXT_MUTED if afm_val == 0 else UI_ACCENT_ICE) yalign 0.5
                                        button:
                                            style "twilight_mini_btn"
                                            xsize 38
                                            ysize 34
                                            padding (0, 0)
                                            action Preference("auto-forward time", 15)
                                            tooltip _("Сбросить задержку авточтения (15 сек)")
                                            add "gui/icons/ic_reset.png" at ui_icon_interactive(18)

                                bar value Preference("auto-forward time") style "twilight_slider_bar" changed ui_sfx_make_slider_cb(30.0)

                            # Живой предпросмотр вывода текста
                            frame:
                                style "twilight_inset_frame"
                                xfill True
                                vbox:
                                    spacing 8
                                    hbox:
                                        xfill True
                                        yalign 0.5
                                        text _("Предпросмотр реплики") font UI_FONT_SEMIBOLD size 17 color UI_TEXT_MUTED yalign 0.5
                                        button:
                                            style "twilight_mini_btn"
                                            xalign 1.0
                                            padding (12, 5)
                                            action Function(restart_text_preview)
                                            tooltip _("Перезапустить анимацию печати")
                                            hbox:
                                                spacing 6
                                                yalign 0.5
                                                add "gui/icons/ic_play.png" at ui_icon_interactive(15)
                                                text _("Тест") style "twilight_mini_btn_text" size 17

                                    fixed:
                                        xfill True
                                        ysize 56
                                        add DynamicDisplayable(text_preview_dynamic)

                # --------------------------------------------------------------
                # ПРАВАЯ КОЛОНКА: Параметры пропуска
                # --------------------------------------------------------------
                vbox:
                    xsize 636
                    spacing 16

                    frame:
                        style "twilight_card"
                        vbox:
                            spacing 12
                            xfill True

                            hbox:
                                xfill True
                                yalign 0.5
                                text _("Параметры пропуска") style "twilight_section_title"
                                text _("Быстрая перемотка") style "twilight_hint_text" xalign 1.0 yalign 0.5

                            $ is_sk_unseen = bool(getattr(_preferences, "skip_unseen", False))
                            use ui_toggle_row(
                                _("Непрочитанный текст"),
                                is_sk_unseen,
                                Preference("skip", "toggle"),
                                desc_text=_("Разрешить перематывать новые, ещё не виденные реплики."),
                                tooltip_text=_("Позволяет пропускать новый, ещё не прочитанный текст.")
                            )

                            $ is_sk_choices = bool(getattr(_preferences, "skip_after_choices", False))
                            use ui_toggle_row(
                                _("После сюжетных выборов"),
                                is_sk_choices,
                                Preference("after choices", "toggle"),
                                desc_text=_("Продолжать пропуск автоматически после выбора ответа."),
                                tooltip_text=_("Продолжать перемотку после совершения сюжетного выбора.")
                            )

                            $ is_sk_trans = bool(getattr(_preferences, "transitions", 2) == 0)
                            use ui_toggle_row(
                                _("Пропуск переходов"),
                                is_sk_trans,
                                InvertSelected(Preference("transitions", "toggle")),
                                desc_text=_("Мгновенно переключать сцены без анимаций растворения."),
                                tooltip_text=_("Пропускать анимации и графические переходы между сценами.")
                            )
