init -10 python:

    renpy.music.register_channel("ambient", mixer="ambient", loop=True, tight=False, file_prefix='', file_suffix='', buffer_queue=True)
    renpy.music.register_channel("menu_sfx", mixer="menu_sfx", loop=False, tight=True)
    renpy.music.register_channel("ui_sfx", mixer="menu_sfx", loop=False, tight=True)
    renpy.music.register_channel("ui_sfx1", mixer="menu_sfx", loop=False, tight=True)
    renpy.music.register_channel("ambient1", mixer="ambient", loop=True, tight=False, file_prefix='', file_suffix='', buffer_queue=True)

    # Полифонический пул каналов интерфейса (4 голоса на общем микшере menu_sfx).
    # tight=False позволяет хвостам «цветения» и кликов звучать естественно, без резкого обрезания.
    UI_SFX_POLY_VOICES = 4
    for _ui_ch_idx in range(UI_SFX_POLY_VOICES):
        renpy.music.register_channel(
            "menu_sfx_{}".format(_ui_ch_idx),
            mixer="menu_sfx",
            loop=False,
            tight=False,
        )

    config.play_channel = "menu_sfx"
    config.auto_voice = "voice/{id}.ogg"

init python:
    if "menu_sfx" not in preferences.volumes:
        preferences.volumes["menu_sfx"] = 0.8