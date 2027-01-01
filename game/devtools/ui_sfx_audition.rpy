################################################################################
## Dev-only UI/UX SFX Audition & Debug Soundboard
## Доступен исключительно при config.developer == True (исключён из релизных сборок)
################################################################################

screen ui_sfx_audition_dev():
    if config.developer:
        modal True
        zorder 450

        default _dev_toggle = False
        default _dev_slider = 0.5

        add Solid("#050b18dd")
        key "game_menu" action Hide("ui_sfx_audition_dev")

        fixed:
            align (0.5, 0.5)
            xsize 1260
            ysize 820

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (36, 26)

                vbox:
                    spacing 14
                    xfill True
                    yfill True

                    hbox:
                        xfill True
                        yalign 0.5
                        vbox:
                            spacing 2
                            text _("DEV: Прослушка UI/UX SFX") style "twilight_title_text" size 32 text_align 0.0
                            text _("Полифонический пул 4 каналов • Активная тема: [get_ui_sfx_theme()]") style "twilight_hint_text"
                        textbutton _("Закрыть"):
                            action Hide("ui_sfx_audition_dev")
                            style "twilight_button_secondary"
                            xsize 160
                            ysize 44
                            xalign 1.0

                    use ui_section_divider()

                    # Переключатель темы
                    hbox:
                        spacing 10
                        yalign 0.5
                        text _("Тема:") font UI_FONT_SEMIBOLD size 19 color UI_ACCENT_ICE yalign 0.5
                        for _pid, _ptitle in get_available_ui_sfx_packs():
                            textbutton _ptitle:
                                style "twilight_tab_btn"
                                selected (get_ui_sfx_theme() == _pid)
                                action Function(set_ui_sfx_theme, _pid)

                    # Интерактивный тест ховера (Semitone Sweep), тумблера и слайдера
                    hbox:
                        spacing 16
                        xfill True

                        frame:
                            style "twilight_card"
                            xsize 420
                            vbox:
                                spacing 6
                                xfill True
                                text _("Semitone Sweep (проведи мышкой)") style "twilight_section_title" size 18
                                for _idx in range(1, 7):
                                    button:
                                        style "twilight_nav_item_btn"
                                        ysize 44
                                        action Function(ui_sfx_play, "nav_click")
                                        text _("Пункт меню #[_idx]") style "twilight_nav_item_text" size 22

                        vbox:
                            spacing 12
                            xfill True

                            frame:
                                style "twilight_card"
                                vbox:
                                    spacing 10
                                    xfill True
                                    text _("Тумблер и Ползунок") style "twilight_section_title" size 18
                                    use ui_toggle_row(
                                        _("Тестовый тумблер (Вкл↑ / Выкл↓)"),
                                        _dev_toggle,
                                        ToggleScreenVariable("_dev_toggle")
                                    )
                                    bar:
                                        value ScreenVariableValue("_dev_slider", 1.0)
                                        style "twilight_slider_bar"
                                        changed ui_sfx_slider_tick

                            frame:
                                style "twilight_card"
                                vbox:
                                    spacing 8
                                    xfill True
                                    text _("Все семантические события") style "twilight_section_title" size 18
                                    vpgrid:
                                        cols 4
                                        spacing 8
                                        xfill True
                                        for _ev_id in [
                                            "nav_hover", "nav_click", "hover", "click",
                                            "confirm", "back", "danger", "tab",
                                            "card_hover", "card_click", "toggle_on", "toggle_off",
                                            "slider_tick", "panel_open", "panel_close", "save",
                                            "load", "choice_hover", "choice_select", "quick_hover",
                                            "quick_click", "achievement", "notify", "locked"
                                        ]:
                                            textbutton _ev_id:
                                                style "twilight_mini_btn"
                                                xfill True
                                                ysize 38
                                                hover_sound None
                                                activate_sound None
                                                action Function(ui_sfx_play, _ev_id)
