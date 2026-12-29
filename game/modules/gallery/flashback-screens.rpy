# --- ГАЛЕРЕЯ ФЛЕШБЕКОВ («Сумеречная гортензия») ---

init python:
    def flashback_delayed_thumb(st, at, item, delay):
        if st < delay:
            return renpy.displayable("gallery_locked"), delay - st
        return item.get_thumbnail_displayable(), None

screen flashback_thumbnail_button(item, delay_time=0.05):
    button:
        xysize (368, 214)
        background UI_FRAME_CARD_IDLE
        hover_background UI_FRAME_CARD_HOVER
        padding (8, 8)
        hover_sound UI_SFX_CARD_HOVER
        activate_sound (UI_SFX_CONFIRM if item.is_unlocked() else UI_SFX_LOCKED)

        fixed:
            xysize (352, 198)
            align (0.5, 0.5)

            if item.is_unlocked():
                add DynamicDisplayable(flashback_delayed_thumb, item=item, delay=delay_time)

                frame:
                    background Solid("#071022d9")
                    xfill True
                    yalign 1.0
                    padding (12, 6)
                    text "[item.name!t]" font UI_FONT_SEMIBOLD size 18 color UI_TEXT_PRIMARY align (0.0, 0.5)
            else:
                add item.get_thumbnail_displayable()
                add Solid("#07102288")
                add "gui/icons/ic_lock.png" at ui_icon_tf(42, "#8aa8ce") alpha 0.65
                frame:
                    background Solid("#071022cc")
                    xfill True
                    yalign 1.0
                    padding (12, 6)
                    text _("Воспоминание закрыто") font UI_FONT_MEDIUM size 17 color UI_TEXT_MUTED align (0.5, 0.5)

        if item.is_unlocked():
            action Replay(item.label, locked=False)
        else:
            action NullAction()


screen flashback_gallery():
    tag menu
    modal True
    zorder 25

    use book_recollection_view(initial_tab="flashbacks", skip_closed=True)
