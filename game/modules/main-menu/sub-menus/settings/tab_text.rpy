################################################################################
## Раздел 2: Текст, Читабельность и Пропуск (Text & Reading) — «Сумеречная гортензия»
################################################################################

screen settings_tab_text():
    on "show" action Function(restart_text_preview)
    on "replace" action Function(restart_text_preview)

    $ cps_val = int(preferences.text_cps)
    $ cps_text = __("{0} зн/с").format(cps_val) if cps_val > 0 else __("Мгновенно")
    $ afm_val = int(preferences.afm_time) if getattr(preferences, "afm_time", 0) > 0 else 0
    $ afm_text = __("{0} сек").format(afm_val) if afm_val > 0 else __("Выкл")

    $ cur_font_lvl = get_dialogue_font_size_level()
    $ cur_font_char_px = get_dialogue_font_preset(cur_font_lvl)[0]
    $ cur_font_lvl_label = get_dialogue_font_preset_label(cur_font_lvl)
    $ cur_font_family = get_dialogue_font_family()
    $ cur_tb_opacity = get_textbox_opacity()
    $ cur_tb_opacity_pct = int(round(cur_tb_opacity * 100))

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

                    add "gui/icons/ic_text.png" at ui_icon_tf(28, UI_ACCENT_ICE)
                    vbox:
                        yalign 0.5
                        spacing 2
                        text _("Настройки текста, диалогового окна и перемотки") style "twilight_card_title" size 22
                        text _("Скорость печати, шрифт, размер, прозрачность окна, авточтение и быстрый пропуск.") style "twilight_card_desc"

                    frame:
                        xalign 1.0
                        yalign 0.5
                        background Solid(UI_STATUS_INFO_BG)
                        padding (14, 6)
                        text "{0}  •  {1}".format(cps_text, cur_font_lvl_label):
                            font UI_FONT_BOLD
                            size 17
                            color UI_ACCENT_ICE

            # Две сбалансированные колонки
            hbox:
                spacing 20
                xfill True

                # --------------------------------------------------------------
                # ЛЕВАЯ КОЛОНКА: Скорость, пунктуация, авточтение + Пропуск
                # --------------------------------------------------------------
                vbox:
                    xsize 636
                    spacing 16

                    # Карточка 1: Вывод текста и авточтение
                    frame:
                        style "twilight_card"
                        vbox:
                            spacing 14
                            xfill True

                            hbox:
                                xfill True
                                yalign 0.5
                                text _("Вывод текста и авточтение") style "twilight_section_title"
                                text _("Динамика реплик") style "twilight_hint_text" xalign 1.0 yalign 0.5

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

                            # Задержка авточтения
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

                            # Паузы на знаках препинания (slow_punctuation)
                            $ is_slow_punct = bool(getattr(persistent, "slow_punctuation", True))
                            use ui_toggle_row(
                                _("Паузы на знаках препинания"),
                                is_slow_punct,
                                [ToggleField(persistent, "slow_punctuation"), Function(renpy.save_persistent), Function(restart_text_preview)],
                                desc_text=_("Короткие паузы после точек, запятых и тире для естественного ритма речи."),
                                tooltip_text=_("Отключите для равномерной непрерывной печати текста без микропауз."),
                                active_tone="ice"
                            )

                            # Авточтение после клика
                            $ is_afm_after_click = bool(getattr(_preferences, "afm_after_click", False))
                            use ui_toggle_row(
                                _("Продолжать авточтение после клика"),
                                is_afm_after_click,
                                Preference("auto-forward after click", "toggle"),
                                desc_text=_("Не выключать режим авточтения при ручном перелистывании реплики."),
                                active_tone="ice"
                            )

                    # Карточка 2: Параметры пропуска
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

                # --------------------------------------------------------------
                # ПРАВАЯ КОЛОНКА: Размер, Шрифт, Прозрачность окна + Предпросмотр
                # --------------------------------------------------------------
                vbox:
                    xsize 636
                    spacing 16

                    frame:
                        style "twilight_card"
                        vbox:
                            spacing 14
                            xfill True

                            hbox:
                                xfill True
                                yalign 0.5
                                text _("Читабельность и диалоговое окно") style "twilight_section_title"
                                text _("Шрифт и фон") style "twilight_hint_text" xalign 1.0 yalign 0.5

                            # Дискретный 4-ступенчатый ползунок размера текста диалогов
                            vbox:
                                spacing 6
                                xfill True

                                hbox:
                                    xfill True
                                    yalign 0.5
                                    text _("Размер текста диалогов") font UI_FONT_MEDIUM size 19 color UI_TEXT_PRIMARY yalign 0.5
                                    hbox:
                                        xalign 1.0
                                        yalign 0.5
                                        spacing 10
                                        text "{0} ({1}px)".format(cur_font_lvl_label, cur_font_char_px) font UI_FONT_BOLD size 18 color UI_ACCENT_ICE yalign 0.5
                                        button:
                                            style "twilight_mini_btn"
                                            xsize 38
                                            ysize 34
                                            padding (0, 0)
                                            action Function(set_dialogue_font_size_level, 1)
                                            tooltip _("Вернуть стандартный размер (Обычный, 33px)")
                                            add "gui/icons/ic_reset.png" at ui_icon_interactive(18)

                                bar value DialogueFontSizeValue() style "twilight_slider_bar"

                                # 4 кликабельные метки фиксированных делений под ползунком
                                hbox:
                                    xfill True
                                    for _step_idx in range(4):
                                        $ _step_lbl = get_dialogue_font_preset_label(_step_idx)
                                        $ _step_align = 0.0 if _step_idx == 0 else (1.0 if _step_idx == 3 else 0.5)
                                        button:
                                            background None
                                            padding (2, 2)
                                            xsize 146
                                            hover_sound UI_SFX_QUICK_HOVER
                                            activate_sound UI_SFX_QUICK_CLICK
                                            action Function(set_dialogue_font_size_level, _step_idx)
                                            text _step_lbl:
                                                font (UI_FONT_BOLD if cur_font_lvl == _step_idx else UI_FONT_BODY)
                                                size 15
                                                idle_color (UI_ACCENT_ICE if cur_font_lvl == _step_idx else UI_TEXT_MUTED)
                                                hover_color "#ffffff"
                                                xalign _step_align

                            # Выбор шрифта диалогов
                            vbox:
                                spacing 8
                                xfill True

                                hbox:
                                    xfill True
                                    yalign 0.5
                                    text _("Шрифт диалогов") font UI_FONT_MEDIUM size 19 color UI_TEXT_PRIMARY yalign 0.5
                                    text _("Кириллица и латиница") style "twilight_hint_text" xalign 1.0 yalign 0.5

                                hbox:
                                    spacing 10
                                    xfill True

                                    button:
                                        xsize 190
                                        ysize 48
                                        style "twilight_chip_btn"
                                        selected (cur_font_family == "default")
                                        action Function(set_dialogue_font_family, "default")
                                        tooltip _("Фирменный стилизованный шрифт игры (WDXL)")
                                        text _("Стилизованный") style "twilight_chip_text" size 17

                                    button:
                                        xsize 190
                                        ysize 48
                                        style "twilight_chip_btn"
                                        selected (cur_font_family == "readable")
                                        action Function(set_dialogue_font_family, "readable")
                                        tooltip _("Чистый современный шрифт без засечек для длительного чтения (Manrope)")
                                        text _("Читаемый") style "twilight_chip_text" size 17

                                    button:
                                        xsize 190
                                        ysize 48
                                        style "twilight_chip_btn"
                                        selected (cur_font_family == "book")
                                        action Function(set_dialogue_font_family, "book")
                                        tooltip _("Мягкий книжный шрифт с выразительными штрихами (Philosopher)")
                                        text _("Книжный") style "twilight_chip_text" size 17

                            # Непрозрачность диалогового окна (50–100%)
                            vbox:
                                spacing 6
                                xfill True

                                hbox:
                                    xfill True
                                    yalign 0.5
                                    text _("Непрозрачность окна диалога") font UI_FONT_MEDIUM size 19 color UI_TEXT_PRIMARY yalign 0.5
                                    hbox:
                                        xalign 1.0
                                        yalign 0.5
                                        spacing 10
                                        text "{0}%".format(cur_tb_opacity_pct) font UI_FONT_BOLD size 19 color UI_ACCENT_ICE yalign 0.5
                                        button:
                                            style "twilight_mini_btn"
                                            xsize 38
                                            ysize 34
                                            padding (0, 0)
                                            action Function(set_textbox_opacity, 1.0)
                                            tooltip _("Сбросить непрозрачность окна на 100%")
                                            add "gui/icons/ic_reset.png" at ui_icon_interactive(18)

                                bar value TextboxOpacityValue() style "twilight_slider_bar"

                            # Живой предпросмотр реплики (показывает шрифт, размер, скорость, паузы и прозрачность)
                            frame:
                                style "twilight_inset_frame"
                                xfill True
                                padding (14, 12)
                                vbox:
                                    spacing 10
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

                                    # Имитация сцены за полупрозрачным окном диалога
                                    frame:
                                        background Solid("#23497a")
                                        padding (10, 10)
                                        xfill True
                                        ysize 118

                                        fixed:
                                            xfill True
                                            yfill True

                                            # Декоративные сумеречные полосы фона для наглядности прозрачности
                                            add Solid("#5aa6e844") xsize 160 ysize 98 xpos 0
                                            add Solid("#829cf938") xsize 180 ysize 98 xalign 0.5
                                            add Solid("#74b1fd44") xsize 140 ysize 98 xalign 1.0

                                            # Подложка диалогового окна с выбранной непрозрачностью
                                            frame:
                                                background Transform(UI_FRAME_CARD_SEL, alpha=cur_tb_opacity)
                                                padding (16, 10)
                                                xfill True
                                                yfill True

                                                add DynamicDisplayable(text_preview_dynamic) yalign 0.5
