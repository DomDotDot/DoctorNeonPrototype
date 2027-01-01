################################################################################
## Универсальная система пропуска сегментов мини-игр (Skip + Модалка предупреждения)
## Semitone Resonance — Единый стиль «Сумеречная гортензия» (как у скипа пролога),
## безопасная пауза 60 FPS физики и 150с таймера Нексуса, блокировка скилл-ачивок.
################################################################################

# Rollback-safe состояние контекста скипа и флагов пропуска мини-игр
default _minigame_skip_ctx = None
default ch5_nexus_bc_skipped = False
default ch5_sibyl_riddles_skipped = False

init -4 python:
    # Остаток 150с таймера «Нексуса» после скипа Коридора B (забег в Коридор C)
    NEXUS_BETA_SKIP_REMAINING = 70.0

    # Несохраняемый буфер остатка 150с таймера на время открытой модалки скипа
    _minigame_skip_paused_timer_rem = None

    def minigame_skip_set_ctx(mg_id, title, desc, target_label, extra_note=None):
        """Регистрирует активный сегмент диалоговой / input мини-игры для кнопки Skip."""
        store._minigame_skip_ctx = {
            "id": str(mg_id),
            "title": title,
            "desc": desc,
            "target_label": str(target_label),
            "extra_note": extra_note,
        }

    def minigame_skip_clear_ctx():
        """Снимает контекст скипа мини-игры при выходе, победе или завершении пропуска."""
        store._minigame_skip_ctx = None

    def minigame_skip_on_modal_show():
        """Ставит на паузу 150с таймер «Нексуса» при открытии модального окна подтверждения."""
        global _minigame_skip_paused_timer_rem
        try:
            ui_sfx_play("panel_open")
        except Exception:
            pass
        if getattr(store, "ch5_satellite_timer_active", False):
            try:
                dur = max(1.0, float(getattr(store, "ch5_satellite_timer_duration", getattr(store, "NEXUS_TIMER_DURATION", 150.0))))
                elapsed = renpy.time.time() - float(getattr(store, "ch5_satellite_timer_start", renpy.time.time()))
                _minigame_skip_paused_timer_rem = max(0.5, dur - elapsed)
                store.ch5_satellite_timer_active = False
            except Exception:
                _minigame_skip_paused_timer_rem = None
        else:
            _minigame_skip_paused_timer_rem = None

    def minigame_skip_on_modal_hide():
        """Возобновляет 150с таймер «Нексуса» с точного остатка при отмене скипа."""
        global _minigame_skip_paused_timer_rem
        if _minigame_skip_paused_timer_rem is not None:
            try:
                dur = max(1.0, float(getattr(store, "ch5_satellite_timer_duration", getattr(store, "NEXUS_TIMER_DURATION", 150.0))))
                store.ch5_satellite_timer_start = renpy.time.time() - (dur - _minigame_skip_paused_timer_rem)
                store.ch5_satellite_timer_active = True
            except Exception:
                pass
        _minigame_skip_paused_timer_rem = None

    def minigame_skip_consume_confirm():
        """Сбрасывает буфер паузы таймера перед подтверждением скипа (чтобы on hide не воскрешал таймер)."""
        global _minigame_skip_paused_timer_rem
        _minigame_skip_paused_timer_rem = None

    def minigame_skip_arm_beta_timer():
        """После скипа Коридора B выставляет на 150с таймере ровно NEXUS_BETA_SKIP_REMAINING (70с) для забега в C."""
        dur = float(getattr(store, "NEXUS_TIMER_DURATION", 150.0))
        rem = max(10.0, min(dur, float(NEXUS_BETA_SKIP_REMAINING)))
        store.ch5_satellite_timer_duration = dur
        store.ch5_satellite_timer_start = renpy.time.time() - (dur - rem)
        store.ch5_satellite_timer_active = True
        if not renpy.get_screen("global_satellite_timer_screen"):
            renpy.show_screen("global_satellite_timer_screen")

    def minigame_skip_execute_jump(target_label):
        """Безопасно пропускает текущий сегмент диалоговой или renpy.input мини-игры к целевой метке."""
        minigame_skip_consume_confirm()
        minigame_skip_clear_ctx()
        renpy.hide_screen("minigame_skip_confirm")
        renpy.hide_screen("confirm")
        renpy.hide_screen("input")
        if renpy.context()._menu:
            renpy.jump_out_of_context(target_label)
        else:
            renpy.jump(target_label)


# ==============================================================================
# Стиль кнопки «ПРОПУСТИТЬ» для полноэкранных терминалов мини-игр
# ==============================================================================

style nexus_skip_btn is button:
    background Solid("#2b2112ee")
    hover_background Solid("#4a3619f5")
    insensitive_background Solid("#1a150c88")
    padding (16, 10)
    hover_sound UI_SFX_HOVER
    activate_sound UI_SFX_CLICK

style nexus_skip_btn_text is button_text:
    font UI_FONT_SEMIBOLD
    size 16
    color NEXUS_ACCENT_GOLD
    hover_color "#ffffff"
    align (0.5, 0.5)


# ==============================================================================
# Модальное окно подтверждения пропуска сегмента мини-игры
# (визуальный эталон: prologue_skip_confirm в стиле «Сумеречная гортензия»)
# ==============================================================================

screen minigame_skip_confirm(title, desc, confirm_action, extra_note=None):
    modal True
    zorder 260

    on "show" action Function(minigame_skip_on_modal_show)
    on "hide" action Function(minigame_skip_on_modal_hide)

    key "game_menu" action [Function(ui_sfx_play, "panel_close"), Hide("minigame_skip_confirm")]
    key "K_ESCAPE" action [Function(ui_sfx_play, "panel_close"), Hide("minigame_skip_confirm")]
    key "K_SPACE" action NullAction()
    key "K_RETURN" action NullAction()
    key "K_KP_ENTER" action NullAction()

    add Solid("#050b18cc")

    fixed:
        align (0.5, 0.5)
        xsize 780
        ysize 476
        at (twilight_panel_in if not getattr(persistent, "disable_gpu_animations", False) else None)

        # Верхняя стеклянная рамка
        fixed:
            xpos 0
            ypos 0
            xsize 780
            ysize 408

            frame:
                background UI_FRAME_PANEL
                xfill True
                yfill True
                padding (48, 32)

                vbox:
                    spacing 14
                    xfill True
                    yalign 0.5

                    hbox:
                        spacing 14
                        xalign 0.5
                        yalign 0.5
                        add "gui/icons/ic_warning.png" at ui_icon_tf(28, UI_STATUS_WARN)
                        text _("Пропустить мини-игру?"):
                            font UI_FONT_DISPLAY_BOLD
                            size 34
                            color UI_TEXT_PRIMARY
                            yalign 0.5

                    text renpy.translate_string(title):
                        font UI_FONT_BOLD
                        size 19
                        color UI_ACCENT_ICE
                        xalign 0.5
                        text_align 0.5
                        substitute False

                    use ui_section_divider(width=540)

                    vbox:
                        spacing 10
                        xalign 0.5

                        text renpy.translate_string(desc):
                            font UI_FONT_SEMIBOLD
                            size 20
                            color UI_TEXT_PRIMARY
                            text_align 0.5
                            xalign 0.5
                            layout "subtitle"
                            substitute False

                        if extra_note:
                            text renpy.translate_string(extra_note):
                                font UI_FONT_MEDIUM
                                size 17
                                color UI_STATUS_WARN
                                text_align 0.5
                                xalign 0.5
                                substitute False

                        text _("Внимание: достижения за прохождение этого сегмента мини-игры не будут получены."):
                            font UI_FONT_BODY
                            size 17
                            color UI_TEXT_SECONDARY
                            text_align 0.5
                            xalign 0.5

            use ui_panel_hydrangeas(tl_size=135, br_size=105)

        # Внешний футер строго под рамкой
        hbox:
            xpos 0
            ypos 426
            xsize 780
            ysize 50

            hbox:
                xalign 0.5
                yalign 0.5
                spacing 24

                textbutton _("Пропустить"):
                    style "twilight_button_danger"
                    xsize 280
                    ysize 50
                    action confirm_action

                textbutton _("Остаться"):
                    style "twilight_button_secondary"
                    xsize 280
                    ysize 50
                    action [Function(ui_sfx_play, "panel_close"), Hide("minigame_skip_confirm")]
