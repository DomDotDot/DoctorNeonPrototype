################################################################################
## Раздел 4: Язык (Language Selection) — «Сумеречная гортензия»
################################################################################

screen settings_tab_language():
    $ active_langs = get_active_languages()

    vbox:
        spacing 16
        xfill True
        yfill True

        # Верхняя информационная плашка
        frame:
            style "twilight_card"
            padding (22, 14)

            hbox:
                spacing 16
                yalign 0.5
                xfill True

                add "gui/icons/ic_globe.png" at ui_icon_tf(28, UI_ACCENT_ICE)
                vbox:
                    yalign 0.5
                    spacing 2
                    text _("Язык интерфейса и диалогов / Language") style "twilight_card_title" size 22
                    text _("Выбор языка мгновенно обновляет диалоги, интерфейс и субтитры.") style "twilight_card_desc"

                frame:
                    xalign 1.0
                    yalign 0.5
                    background (Solid(UI_STATUS_OK_BG) if getattr(persistent, "community_content_enabled", False) else Solid(UI_STATUS_INFO_BG))
                    padding (14, 6)
                    if getattr(persistent, "community_content_enabled", False):
                        text _("Коммьюнити-переводы вкл.") font UI_FONT_BOLD size 17 color UI_STATUS_OK
                    else:
                        text _("Официальные языки") font UI_FONT_BOLD size 17 color UI_ACCENT_ICE

        # Список языков (2 колонки)
        viewport:
            mousewheel True
            draggable True
            scrollbars "vertical"
            xfill True
            yfill True
            side_spacing 14

            vpgrid:
                cols 2
                spacing 18
                xalign 0.5

                for lang in active_langs:
                    $ code = lang.get("code")
                    $ is_active = (_preferences.language == code)
                    $ percent = get_lang_progress(code)
                    $ is_official = lang.get("official", True)
                    $ flag_path = lang.get("flag", "")
                    $ native_title = lang.get("native_name") or lang.get("name", "Language")
                    $ sub_title = lang.get("sub_name") or (_("Официальный перевод") if is_official else (f"Автор: {lang.get('author')}" if lang.get("author") else _("Коммьюнити перевод")))

                    button:
                        xsize 620
                        ysize 124
                        padding (18, 14)
                        background (UI_FRAME_CARD_SEL if is_active else UI_FRAME_CARD_IDLE)
                        hover_background UI_FRAME_CARD_HOVER
                        hover_sound UI_SFX_CARD_HOVER
                        activate_sound UI_SFX_CARD_CLICK
                        action Function(select_game_language, code)

                        hbox:
                            spacing 16
                            yalign 0.5
                            xfill True

                            frame:
                                xsize 74
                                ysize 74
                                padding (4, 4)
                                background (Solid("#9cd5ff33") if is_active else Solid("#0b162ecc"))
                                yalign 0.5

                                if renpy.loadable(flag_path):
                                    add flag_path xsize 66 ysize 66 fit "contain" align (0.5, 0.5)
                                else:
                                    add "gui/icons/ic_globe.png" at ui_icon_tf(32, UI_ACCENT_ICE)

                            vbox:
                                spacing 4
                                yalign 0.5
                                xsize 335

                                hbox:
                                    spacing 10
                                    yalign 0.5
                                    text native_title font UI_FONT_BOLD size 23 color (UI_ACCENT_ICE if is_active else UI_TEXT_PRIMARY) yalign 0.5
                                    frame:
                                        background (Solid(UI_STATUS_INFO_BG) if is_official else Solid(UI_STATUS_WARN_BG))
                                        padding (8, 2)
                                        yalign 0.5
                                        text (_("Офиц.") if is_official else _("Коммьюнити")):
                                            font UI_FONT_BOLD
                                            size 14
                                            color (UI_ACCENT_ICE if is_official else UI_STATUS_WARN)

                                text sub_title font UI_FONT_BODY size 18 color UI_TEXT_SECONDARY

                                text (_("100% переведено") if percent >= 100 else _("{0}% переведено").format(percent)):
                                    font UI_FONT_MEDIUM
                                    size 17
                                    color (UI_STATUS_OK if percent >= 100 else UI_ACCENT_ICE)

                            frame:
                                xalign 1.0
                                yalign 0.5
                                background (Solid(UI_STATUS_OK_BG) if is_active else Solid("#102143cc"))
                                padding (14, 7)
                                text (_("Активен") if is_active else _("Выбрать")):
                                    font UI_FONT_BOLD
                                    size 17
                                    color (UI_STATUS_OK if is_active else UI_TEXT_SECONDARY)
