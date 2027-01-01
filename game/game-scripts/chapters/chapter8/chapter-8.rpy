label chapter_8_rpy:

    call screen chapter_screen(_("Глава 8"), _("Школьные… дни?"))
    if not book_consume_chapter_pause_skip():
        pause 2.0
    
    call chapter8_drown from _call_chapter8_drown

    call chapter8_school_days from _call_chapter8_school_days
    call chapter8_locker_room from _call_chapter8_locker_room
    call chapter8_basketball from _call_chapter8_basketball
    call chapter8_infirmary from _call_chapter8_infirmary

    call chapter8_search from _call_chapter8_search

    call chapter8_dream_cave from _call_chapter8_dream_cave

    call chapter8_letter from _call_chapter8_letter
    call chapter8_mismatch from _call_chapter8_mismatch

    call chapter8_morning_incident from _call_chapter8_morning_incident
    call chapter8_invitation from _call_chapter8_invitation
    call chapter8_new_classmate from _call_chapter8_new_classmate
    call chapter8_club from _call_chapter8_club

    call chapter8_lost_key from _call_chapter8_lost_key
    call chapter8_date from _call_chapter8_date
    call chapter8_tide from _call_chapter8_tide

    call chapter8_loneless from _call_chapter8_loneless
    call chapter8_memory_sea from _call_chapter8_memory_sea

    call chapter8_boundless from _call_chapter8_boundless
    call chapter8_helium from _call_chapter8_helium
    call chapter8_dream from _call_chapter8_dream
return