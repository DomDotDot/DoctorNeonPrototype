################################################################################
## Совместимая обёртка экрана Game Over для мини-игр
## Делегирует отображение в единый общеигровой модуль game/modules/game-over/
################################################################################

screen minigame_gameover_screen(
    title=None,
    subtitle=None,
    reason=None,
    hint=None,
    icon_path=None,
    can_retry=True,
    tone="failure",
    code_tag=None
):
    use game_over_screen(
        title=title,
        subtitle=subtitle,
        reason=reason,
        hint=hint,
        tone=tone,
        code_tag=code_tag,
        can_retry=can_retry,
        preview_mode=False,
    )
