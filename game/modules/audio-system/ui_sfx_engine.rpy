################################################################################
## Semitone Resonance — Полифонический движок UI/UX SFX («Сумеречная гортензия»)
##
## Обеспечивает:
## - 4-голосную полифонию на каналах menu_sfx_0..3 (без обрезания хвостов)
## - Музыкальную прогрессию ховеров (Semitone Sweep) с плавным сбросом по паузе
## - Анти-повтор микро-питча на кликах/карточках (shuffle_no_repeat)
## - Направленные интонации (Вкл↑ / Выкл↓, Подтвердить↑ / Назад↓, Откр↑ / Закр↓)
## - Тональные тики ползунков с throttle-защитой
## - Темы «Гортензия» (enhanced) и «Классический» (classic) + Mod API
################################################################################

default persistent.ui_sfx_theme = "enhanced"

init -5 python:
    import json
    import random
    import time

    UI_SFX_BANK_PATH = "gui/sfx/sfx_bank.json"
    UI_SFX_SWEEP_RESET_SEC = 0.75

    # Состояние рантайма вне rollback-хранилища (презентационный слой аудио)
    _ui_sfx_bank = {"themes": {}}
    _ui_sfx_canonical_to_event = {}
    _ui_sfx_mod_packs = {}        # pack_id -> {title, events, mod_id}
    _ui_sfx_mod_overrides = {}    # event_id -> {variants, strategy, volume, cooldown_ms, mod_id}

    _ui_sfx_rt = {
        "voice_idx": 0,
        "last_played_idx": {},
        "last_event_ts": {},
        "sweep_state": {},
        "test_step": 0,
    }

    # Маппинг legacy-путей для 100% обратной совместимости со старыми экранами и модами
    _UI_SFX_LEGACY_PATH_MAP = {
        "audio/sfx/cursor-hover.opus": "hover",
        "audio/sfx/button-click.opus": "click",
    }

    # Fallback-карта для темы classic (где часть событий делит оригинальные сэмплы с разными интонациями)
    _UI_SFX_CLASSIC_FALLBACK_MAP = {
        "nav_hover": ("hover", 0.90),
        "card_hover": ("hover", 0.82),
        "choice_hover": ("hover", 0.62),
        "quick_hover": ("hover", 0.48),
        "nav_click": ("click", 0.95),
        "card_click": ("click", 0.90),
        "tab": ("click", 0.86),
        "quick_click": ("click", 0.60),
        "choice_select": ("confirm", 0.78),
        "save": ("confirm", 0.95),
        "load": ("confirm", 0.92),
        "achievement": ("confirm", 1.00),
        "notify": ("toggle_on", 0.85),
        "danger": ("back", 0.92),
        "locked": ("back", 0.72),
        "panel_open": ("toggle_on", 0.62),
        "panel_close": ("toggle_off", 0.58),
    }

    def _ui_sfx_load_bank():
        global _ui_sfx_bank, _ui_sfx_canonical_to_event
        _ui_sfx_canonical_to_event = dict(_UI_SFX_LEGACY_PATH_MAP)
        try:
            if renpy.loadable(UI_SFX_BANK_PATH):
                with renpy.open_file(UI_SFX_BANK_PATH) as fh:
                    raw = fh.read().decode("utf-8")
                    _ui_sfx_bank = json.loads(raw)
            else:
                _ui_sfx_bank = {"themes": {}}
        except Exception as e:
            print("[UI_SFX] Failed to load sfx_bank.json: {}".format(e))
            _ui_sfx_bank = {"themes": {}}

        for theme_cfg in _ui_sfx_bank.get("themes", {}).values():
            for ev_id, ev_cfg in theme_cfg.get("events", {}).items():
                canonical = ev_cfg.get("canonical")
                if canonical:
                    _ui_sfx_canonical_to_event[canonical] = ev_id
                for var_path in ev_cfg.get("variants", []):
                    _ui_sfx_canonical_to_event[var_path] = ev_id

    _ui_sfx_load_bank()

    def ui_sfx_canonical(event_id, fallback="audio/sfx/button-click.opus"):
        """
        Возвращает реальный путь к нейтральному .opus-файлу события
        (для hover_sound / activate_sound в стилях — 100% безопасно для lint).
        """
        enhanced = _ui_sfx_bank.get("themes", {}).get("enhanced", {}).get("events", {})
        ev = enhanced.get(event_id)
        if ev and ev.get("canonical"):
            return ev["canonical"]
        return fallback

    # ==========================================================================
    # Mod API (активно только при persistent.community_content_enabled == True)
    # ==========================================================================

    def _ui_sfx_mods_allowed(mod_id=None):
        if not getattr(persistent, "community_content_enabled", False):
            return False
        if mod_id is None:
            return True
        enabled = getattr(persistent, "enabled_mods", []) or []
        return mod_id in enabled

    def register_ui_sfx_pack(pack_id, title, events_map, mod_id=None):
        """
        Публичный Mod API: регистрирует кастомный звуковой пакет интерфейса.
        events_map: dict[event_id -> {"variants": [...], "strategy": "...", "volume": 0.9, "cooldown_ms": 30}]
        """
        if not pack_id or not isinstance(events_map, dict):
            return
        _ui_sfx_mod_packs[str(pack_id)] = {
            "id": str(pack_id),
            "title": str(title or pack_id),
            "events": dict(events_map),
            "mod_id": mod_id,
        }

    def override_ui_sfx_event(event_id, variants, strategy=None, volume=None, cooldown_ms=None, mod_id=None):
        """
        Публичный Mod API: точечно переопределяет пул вариантов для одного события UI.
        """
        if not event_id or not variants:
            return
        if isinstance(variants, str):
            variants = [variants]
        _ui_sfx_mod_overrides[str(event_id)] = {
            "variants": list(variants),
            "strategy": strategy,
            "volume": volume,
            "cooldown_ms": cooldown_ms,
            "mod_id": mod_id,
        }

    def get_available_ui_sfx_packs():
        """
        Возвращает список доступных звуковых тем UI: [(pack_id, display_title), ...]
        """
        packs = [
            ("enhanced", _("Гортензия")),
            ("classic", _("Классический")),
        ]
        if getattr(persistent, "community_content_enabled", False):
            for pid, info in sorted(_ui_sfx_mod_packs.items()):
                if _ui_sfx_mods_allowed(info.get("mod_id")):
                    packs.append((pid, info.get("title", pid)))
        return packs

    def get_ui_sfx_theme():
        cur = getattr(persistent, "ui_sfx_theme", None) or "enhanced"
        valid_ids = [p[0] for p in get_available_ui_sfx_packs()]
        if cur not in valid_ids:
            return "enhanced"
        return cur

    def set_ui_sfx_theme(theme_id):
        valid_ids = [p[0] for p in get_available_ui_sfx_packs()]
        if theme_id not in valid_ids:
            theme_id = "enhanced"
        persistent.ui_sfx_theme = theme_id
        renpy.save_persistent()
        _ui_sfx_rt["sweep_state"].clear()
        _ui_sfx_rt["last_played_idx"].clear()
        ui_sfx_play("confirm")
        renpy.restart_interaction()

    # ==========================================================================
    # Выбор вариации и полифоническое воспроизведение
    # ==========================================================================

    def _ui_sfx_resolve_event(event_id):
        """Возвращает (ev_cfg_dict, extra_volume_scale) для активной темы / мода."""
        # 1. Точечный override от активного мода
        mod_ov = _ui_sfx_mod_overrides.get(event_id)
        if mod_ov and _ui_sfx_mods_allowed(mod_ov.get("mod_id")):
            base_cfg = _ui_sfx_bank.get("themes", {}).get("enhanced", {}).get("events", {}).get(event_id, {})
            merged = dict(base_cfg)
            merged["variants"] = mod_ov["variants"]
            if mod_ov.get("strategy") is not None:
                merged["strategy"] = mod_ov["strategy"]
            if mod_ov.get("volume") is not None:
                merged["volume"] = mod_ov["volume"]
            if mod_ov.get("cooldown_ms") is not None:
                merged["cooldown_ms"] = mod_ov["cooldown_ms"]
            return merged, 1.0

        theme_id = get_ui_sfx_theme()

        # 2. Кастомный звуковой пакет от активного мода
        if theme_id in _ui_sfx_mod_packs:
            pack = _ui_sfx_mod_packs[theme_id]
            if _ui_sfx_mods_allowed(pack.get("mod_id")):
                mod_ev = pack.get("events", {}).get(event_id)
                if mod_ev and mod_ev.get("variants"):
                    return mod_ev, 1.0

        # 3. Встроенная тема из sfx_bank.json
        themes = _ui_sfx_bank.get("themes", {})
        theme_events = themes.get(theme_id, {}).get("events", {})
        if event_id in theme_events:
            return theme_events[event_id], 1.0

        # 4. Умный fallback для classic (сохраняет направленность и тихий профиль)
        if theme_id == "classic":
            fb_target, fb_scale = _UI_SFX_CLASSIC_FALLBACK_MAP.get(event_id, ("click", 0.90))
            if fb_target in theme_events:
                return theme_events[fb_target], fb_scale

        # 5. Общий fallback на enhanced
        enh_events = themes.get("enhanced", {}).get("events", {})
        if event_id in enh_events:
            return enh_events[event_id], 1.0

        return None, 1.0

    def _ui_sfx_next_channel():
        voices = getattr(store, "UI_SFX_POLY_VOICES", 4)
        idx = _ui_sfx_rt["voice_idx"] % voices
        _ui_sfx_rt["voice_idx"] = (idx + 1) % voices
        return "menu_sfx_{}".format(idx)

    def _ui_sfx_pick_variant(event_id, variants, strategy, value=None):
        n = len(variants)
        if n <= 1:
            return variants[0]

        now = time.monotonic()

        if strategy == "slider_pitch":
            norm = 0.5 if value is None else max(0.0, min(1.0, float(value)))
            idx = int(round(norm * (n - 1)))
            return variants[max(0, min(n - 1, idx))]

        if strategy == "melodic_sweep":
            st = _ui_sfx_rt["sweep_state"].get(event_id)
            if st is None or (now - st[1]) > UI_SFX_SWEEP_RESET_SEC:
                idx = 0
            else:
                prev_idx = st[0]
                if prev_idx < n - 1:
                    idx = prev_idx + 1
                else:
                    # На вершине шкалы мягко чередуем две верхние ступени
                    idx = n - 2
            _ui_sfx_rt["sweep_state"][event_id] = (idx, now)
            return variants[idx]

        if strategy == "fixed":
            idx = random.randrange(n)
            return variants[idx]

        # shuffle_no_repeat / directional — никогда не повторяем один вариант дважды подряд
        prev = _ui_sfx_rt["last_played_idx"].get(event_id, -1)
        idx = random.randrange(n)
        if idx == prev:
            idx = (idx + 1 + random.randrange(n - 1)) % n
        _ui_sfx_rt["last_played_idx"][event_id] = idx
        return variants[idx]

    def ui_sfx_play(event_id, value=None, relative_volume=1.0):
        """
        Воспроизводит семантический UI-звук через полифонический пул с питч-вариацией.
        """
        if renpy.game.context().init_phase:
            return

        cfg, extra_scale = _ui_sfx_resolve_event(event_id)
        if not cfg:
            return

        variants = cfg.get("variants") or []
        if not variants:
            return

        now = time.monotonic()
        cooldown_sec = float(cfg.get("cooldown_ms", 30)) / 1000.0
        last_ts = _ui_sfx_rt["last_event_ts"].get(event_id, 0.0)
        if (now - last_ts) < cooldown_sec:
            return
        _ui_sfx_rt["last_event_ts"][event_id] = now

        strategy = cfg.get("strategy", "shuffle_no_repeat")
        chosen = _ui_sfx_pick_variant(event_id, variants, strategy, value=value)

        if not renpy.loadable(chosen):
            canonical = cfg.get("canonical")
            if canonical and renpy.loadable(canonical):
                chosen = canonical
            else:
                return

        base_vol = float(cfg.get("volume", 0.90)) * float(extra_scale) * float(relative_volume)
        jitter = random.uniform(0.94, 1.00) if strategy not in ("slider_pitch", "fixed") else 1.0
        final_vol = max(0.05, min(1.0, base_vol * jitter))

        audio_spec = "<volume {:.3f}>{}".format(final_vol, chosen)
        channel = _ui_sfx_next_channel()

        try:
            renpy.audio.music.play(audio_spec, channel=channel, loop=False)
        except Exception as e:
            print("[UI_SFX] Playback error ({}): {}".format(event_id, e))

    def ui_sfx_slider_tick(value, max_value=1.0):
        """Коллбэк changed для bar/slider с тональным тиком, привязанным к позиции."""
        try:
            norm = float(value) / float(max_value) if max_value else 0.5
        except Exception:
            norm = 0.5
        ui_sfx_play("slider_tick", value=norm)

    def ui_sfx_make_slider_cb(max_value=1.0):
        """Создаёт plain-callable коллбэк для Ren'Py bar changed=... с нужным диапазоном."""
        max_v = float(max_value)
        def _slider_cb(val):
            ui_sfx_slider_tick(val, max_v)
        return _slider_cb

    def ui_sfx_play_test_cycle():
        """Демонстрационная кнопка «Тест» в Настройках — перебирает характерные звуки темы."""
        demo_events = ["nav_hover", "card_click", "toggle_on", "confirm", "back"]
        step = _ui_sfx_rt["test_step"] % len(demo_events)
        _ui_sfx_rt["test_step"] = step + 1
        ui_sfx_play(demo_events[step])

    # ==========================================================================
    # Перехватчик renpy.exports.play (reload-safe при Shift+R)
    # ==========================================================================

    if not hasattr(renpy.exports, "_ui_sfx_orig_play"):
        renpy.exports._ui_sfx_orig_play = renpy.exports.play

    def _ui_sfx_play_hook(filename, channel=None, **kwargs):
        if filename is None:
            return

        if isinstance(filename, str) and (channel is None or channel == "menu_sfx") and not kwargs:
            event_id = _ui_sfx_canonical_to_event.get(filename)
            if event_id is not None:
                ui_sfx_play(event_id)
                return

        return renpy.exports._ui_sfx_orig_play(filename, channel=channel, **kwargs)

    renpy.exports.play = _ui_sfx_play_hook
    renpy.play = _ui_sfx_play_hook
