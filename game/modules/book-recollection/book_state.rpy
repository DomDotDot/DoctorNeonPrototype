################################################################################
## Модуль «Книга Воспоминаний» — Состояние, навигация, музыка и запуски
## Semitone Resonance
################################################################################

# Шрифты и чернильная палитра книги
define BOOK_FONT_REGULAR   = "fonts/CormorantGaramond-Regular.ttf"
define BOOK_FONT_SEMIBOLD  = "fonts/CormorantGaramond-SemiBold.ttf"
define BOOK_FONT_BOLD      = "fonts/CormorantGaramond-Bold.ttf"
define BOOK_FONT_ITALIC    = "fonts/CormorantGaramond-Italic.ttf"
define BOOK_FONT_HAND      = "fonts/Caveat-SemiBold.ttf"
define BOOK_FONT_HAND_BOLD = "fonts/Caveat-Bold.ttf"

define BOOK_INK_DARK       = "#261912"
define BOOK_INK_MID        = "#533928"
define BOOK_INK_MUTED      = "#876d58"
define BOOK_INK_ACCENT     = "#4c2c72"
define BOOK_INK_HOVER      = "#6e3f9e"
define BOOK_INK_LINE       = "#6e513b66"

define BOOK_SFX_PAGE_OPEN  = "audio/sfx/book/page_open.wav"
define BOOK_SFX_PAGE_CLOSE = "audio/sfx/book/page_close.wav"
define BOOK_BGM_TRACK      = "audio/music/BGM/OldBookSmell.opus"

init -2 python:
    import time as _bs_time

    BOOK_TABS = ("chapters", "gallery", "flashbacks")
    BOOK_ITEMS_PER_PAGE = {
        "chapters": 12,
        "gallery": 10,
        "flashbacks": 10,
    }

    # Сохраняется между возвратами из gallery_view и Replay флешбеков
    _book_runtime = {
        "tab": "chapters",
        "pages": {"chapters": 0, "gallery": 0, "flashbacks": 0},
        "selected": {"chapters": 0, "gallery": 0, "flashbacks": 0},
        "phase": "closed",          # closed | opening | open | turning | closing | zooming
        "phase_epoch": 0.0,
        "turn_dir": 1,
        "pending_tab": None,
        "pending_page": None,
        "pending_launch": None,     # ("chapter", label) | ("flashback", label) | ("cg", item)
        "keep_open_on_return": False,
    }

    def book_play_sfx(kind="open"):
        path = BOOK_SFX_PAGE_OPEN if kind == "open" else BOOK_SFX_PAGE_CLOSE
        try:
            if renpy.loadable(path):
                renpy.sound.play(path, channel="sound")
        except Exception:
            pass

    def book_enter_audio():
        """Плавный кроссфейд на уютную тему библиотеки (если музыка меню включена)."""
        if not getattr(persistent, "main_menu_music_enabled", True):
            return
        try:
            cur = renpy.music.get_playing(channel="music")
            if cur != BOOK_BGM_TRACK and renpy.loadable(BOOK_BGM_TRACK):
                renpy.music.play(BOOK_BGM_TRACK, channel="music", loop=True, fadeout=0.8, fadein=1.2)
        except Exception:
            pass

    def book_leave_audio():
        """Возврат музыки Главного меню при выходе из библиотеки."""
        try:
            if hasattr(store, "play_main_menu_music"):
                store.play_main_menu_music()
        except Exception:
            pass

    def book_get_items(tab):
        if tab == "chapters":
            return list(getattr(store, "chapter_items", []))
        elif tab == "gallery":
            return list(getattr(store, "gallery_items", []))
        elif tab == "flashbacks":
            return list(getattr(store, "flashback_items", []))
        return []

    def book_item_unlocked(tab, item):
        if item is None:
            return False
        try:
            return bool(item.is_unlocked())
        except Exception:
            return False

    def book_item_title(tab, item):
        if item is None:
            return ""
        if not book_item_unlocked(tab, item):
            return _("???")
        if tab == "chapters":
            return renpy.translate_string(item.title)
        return renpy.translate_string(item.name)

    def book_item_full_title(tab, item):
        if item is None:
            return ""
        if not book_item_unlocked(tab, item):
            return _("Воспоминание скрыто")
        if tab == "chapters":
            t = renpy.translate_string(item.title)
            sub = renpy.translate_string(item.subtitle) if item.subtitle else ""
            return u"{0} — {1}".format(t, sub) if sub else t
        return renpy.translate_string(item.name)

    def book_item_subtitle(tab, item):
        if item is None:
            return ""
        if not book_item_unlocked(tab, item):
            if tab == "chapters":
                return _("Откроется по мере прохождения истории")
            elif tab == "gallery":
                return _("Иллюстрация ещё не встречалась в истории")
            return _("Сцена ещё не открыта")
        if tab == "chapters":
            return renpy.translate_string(item.subtitle) if item.subtitle else _("Сюжетная глава")
        elif tab == "gallery":
            return _("Открыто вариаций: {0}").format(item.get_count_text())
        return _("Повторный просмотр ключевой сцены")

    def _book_truncate(text, max_len):
        if not text:
            return ""
        if len(text) <= max_len:
            return text
        return text[:max_len - 1].rstrip(u" —-,.:;") + u"…"

    def book_item_list_label(tab, idx, item):
        num = idx + 1
        if not book_item_unlocked(tab, item):
            return u"{0}. ???".format(num)
        if tab == "chapters":
            t = renpy.translate_string(item.title)
            sub = renpy.translate_string(item.subtitle) if item.subtitle else ""
            raw = u"{0}. {1} — {2}".format(num, t, sub) if sub else u"{0}. {1}".format(num, t)
            return _book_truncate(raw, 38)
        elif tab == "gallery":
            raw = u"{0}. {1}".format(num, renpy.translate_string(item.name))
            return _book_truncate(raw, 32)
        raw = u"{0}. {1}".format(num, renpy.translate_string(item.name))
        return _book_truncate(raw, 38)

    def book_item_preview_displayable(tab, item, w=424, h=238):
        if item is None or not book_item_unlocked(tab, item):
            return None
        try:
            if tab == "chapters":
                return Transform(item.image, fit="cover", xysize=(w, h))
            elif tab == "gallery":
                if item.thumb and (renpy.loadable(item.thumb) or renpy.has_image(item.thumb)):
                    return Transform(item.thumb, fit="cover", xysize=(w, h))
                return Transform(item.get_thumbnail_displayable(), fit="cover", xysize=(w, h))
            elif tab == "flashbacks":
                if item.thumb and (renpy.loadable(item.thumb) or renpy.has_image(item.thumb)):
                    return Transform(item.thumb, fit="cover", xysize=(w, h))
                return Transform(item.get_thumbnail_displayable(), fit="cover", xysize=(w, h))
        except Exception:
            return None
        return None

    def book_count_unlocked(tab):
        items = book_get_items(tab)
        unlocked = sum(1 for it in items if book_item_unlocked(tab, it))
        return unlocked, len(items)

    def book_get_max_page(tab):
        items = book_get_items(tab)
        per = BOOK_ITEMS_PER_PAGE.get(tab, 10)
        if not items:
            return 0
        return (len(items) - 1) // per

    def book_ensure_valid_selection(tab):
        items = book_get_items(tab)
        if not items:
            _book_runtime["selected"][tab] = 0
            _book_runtime["pages"][tab] = 0
            return
        max_p = book_get_max_page(tab)
        cur_p = max(0, min(max_p, int(_book_runtime["pages"].get(tab, 0))))
        _book_runtime["pages"][tab] = cur_p

        sel = int(_book_runtime["selected"].get(tab, 0))
        if sel < 0 or sel >= len(items):
            sel = 0
            for i, it in enumerate(items):
                if book_item_unlocked(tab, it):
                    sel = i
                    break
            _book_runtime["selected"][tab] = sel

    def book_prepare_for_show(initial_tab=None, skip_closed=False):
        """Синхронная инициализация состояния книги до первого рендера (безопасно при predict)."""
        if renpy.predicting():
            return False
        if initial_tab in BOOK_TABS:
            _book_runtime["tab"] = initial_tab

        cur_tab = _book_runtime["tab"]
        book_ensure_valid_selection(cur_tab)

        # Сброс незавершённых переходов
        _book_runtime["pending_tab"] = None
        _book_runtime["pending_page"] = None
        _book_runtime["pending_launch"] = None

        if skip_closed or _book_runtime.get("keep_open_on_return", False):
            _book_runtime["keep_open_on_return"] = False
            _book_runtime["phase"] = "open"
            _book_runtime["phase_epoch"] = 0.0
        else:
            _book_runtime["phase"] = "closed"
            _book_runtime["phase_epoch"] = 0.0
        return True

    def book_on_enter_screen(initial_tab=None, skip_closed=False):
        """Инициализация состояния и музыки при показе/замене экрана книги."""
        book_prepare_for_show(initial_tab=initial_tab, skip_closed=skip_closed)
        book_enter_audio()

    def book_open_from_closed(target_tab=None):
        """Запускает GPU-анимацию 3D-раскрытия закрытой книги."""
        if _book_runtime["phase"] != "closed":
            return
        if target_tab in BOOK_TABS:
            _book_runtime["tab"] = target_tab
        book_ensure_valid_selection(_book_runtime["tab"])
        _book_runtime["phase"] = "opening"
        _book_runtime["phase_epoch"] = _bs_time.perf_counter()
        book_play_sfx("open")
        renpy.restart_interaction()

    def book_finish_opening():
        if _book_runtime["phase"] == "opening":
            _book_runtime["phase"] = "open"
            _book_runtime["phase_epoch"] = 0.0
            renpy.restart_interaction()

    def book_switch_tab(new_tab):
        """Переключает закладку с 3D-перелистыванием страницы в правильном направлении."""
        if new_tab not in BOOK_TABS:
            return
        if _book_runtime["phase"] == "closed":
            book_open_from_closed(new_tab)
            return
        if _book_runtime["phase"] not in ("open", "turning"):
            return
        cur_tab = _book_runtime["tab"]
        if new_tab == cur_tab and _book_runtime["phase"] == "open":
            return

        old_i = BOOK_TABS.index(cur_tab)
        new_i = BOOK_TABS.index(new_tab)
        _book_runtime["turn_dir"] = 1 if new_i >= old_i else -1
        _book_runtime["pending_tab"] = new_tab
        _book_runtime["pending_page"] = None
        _book_runtime["phase"] = "turning"
        _book_runtime["phase_epoch"] = _bs_time.perf_counter()
        book_play_sfx("open")

        if getattr(persistent, "disable_gpu_animations", False):
            book_apply_pending_turn()
            book_finish_turning()
        else:
            renpy.restart_interaction()

    def book_turn_page(delta):
        """Листает внутреннюю страницу текущего раздела книги с GPU-анимацией."""
        if _book_runtime["phase"] != "open":
            return
        cur_tab = _book_runtime["tab"]
        max_p = book_get_max_page(cur_tab)
        if max_p <= 0:
            return
        cur_p = int(_book_runtime["pages"].get(cur_tab, 0))
        new_p = max(0, min(max_p, cur_p + int(delta)))
        if new_p == cur_p:
            return

        _book_runtime["turn_dir"] = 1 if delta > 0 else -1
        _book_runtime["pending_tab"] = None
        _book_runtime["pending_page"] = new_p
        _book_runtime["phase"] = "turning"
        _book_runtime["phase_epoch"] = _bs_time.perf_counter()
        book_play_sfx("open" if delta > 0 else "close")

        if getattr(persistent, "disable_gpu_animations", False):
            book_apply_pending_turn()
            book_finish_turning()
        else:
            renpy.restart_interaction()

    def book_apply_pending_turn():
        """Вызывается в середине перелистывания листа (t=0.5), обновляя контент под страницей."""
        ptab = _book_runtime.get("pending_tab")
        ppage = _book_runtime.get("pending_page")
        if ptab in BOOK_TABS:
            _book_runtime["tab"] = ptab
            _book_runtime["pending_tab"] = None
            book_ensure_valid_selection(ptab)
        elif ppage is not None:
            cur_tab = _book_runtime["tab"]
            _book_runtime["pages"][cur_tab] = int(ppage)
            _book_runtime["pending_page"] = None
            # Автовыбор первого элемента на новой странице для удобного предпросмотра
            per = BOOK_ITEMS_PER_PAGE.get(cur_tab, 10)
            items = book_get_items(cur_tab)
            start_i = int(ppage) * per
            end_i = min(len(items), start_i + per)
            chosen = start_i
            for idx in range(start_i, end_i):
                if book_item_unlocked(cur_tab, items[idx]):
                    chosen = idx
                    break
            if items:
                _book_runtime["selected"][cur_tab] = min(chosen, len(items) - 1)
        renpy.restart_interaction()

    def book_finish_turning():
        if _book_runtime["phase"] == "turning":
            book_apply_pending_turn()
            _book_runtime["phase"] = "open"
            _book_runtime["phase_epoch"] = 0.0
            renpy.restart_interaction()

    def book_select_item(idx):
        """Выбирает запись в списке слева (повторный клик по открытой выбранной записи запускает её)."""
        if _book_runtime["phase"] != "open":
            return
        cur_tab = _book_runtime["tab"]
        items = book_get_items(cur_tab)
        if idx < 0 or idx >= len(items):
            return
        prev = int(_book_runtime["selected"].get(cur_tab, -1))
        _book_runtime["selected"][cur_tab] = idx
        if prev == idx and book_item_unlocked(cur_tab, items[idx]):
            book_trigger_launch()
        else:
            if book_item_unlocked(cur_tab, items[idx]):
                ui_sfx_play("card_click")
            else:
                ui_sfx_play("locked")
            renpy.restart_interaction()

    def book_trigger_launch():
        """Запускает фазу зум + блюр + dissolve в чёрный для выбранной открытой записи."""
        if _book_runtime["phase"] != "open":
            return
        cur_tab = _book_runtime["tab"]
        items = book_get_items(cur_tab)
        sel = int(_book_runtime["selected"].get(cur_tab, 0))
        if sel < 0 or sel >= len(items):
            return
        item = items[sel]
        if not book_item_unlocked(cur_tab, item):
            ui_sfx_play("locked")
            return

        if cur_tab == "chapters":
            _book_runtime["pending_launch"] = ("chapter", item.label_start)
        elif cur_tab == "flashbacks":
            _book_runtime["pending_launch"] = ("flashback", item.label)
        elif cur_tab == "gallery":
            _book_runtime["pending_launch"] = ("cg", item)
        else:
            return

        ui_sfx_play("confirm")
        _book_runtime["phase"] = "zooming"
        _book_runtime["phase_epoch"] = _bs_time.perf_counter()
        renpy.restart_interaction()

    def book_execute_pending_launch():
        """Выполняет фактический запуск после полного ухода зума+блюра в чёрный."""
        payload = _book_runtime.get("pending_launch")
        _book_runtime["pending_launch"] = None
        _book_runtime["phase"] = "open"
        _book_runtime["phase_epoch"] = 0.0

        if not payload:
            renpy.restart_interaction()
            return

        kind, target = payload
        if kind == "chapter":
            renpy.session["_book_skip_next_chapter_screen"] = True
            renpy.session["_book_just_skipped_chapter_screen"] = False
            renpy.music.stop(channel="music", fadeout=0.6)
            renpy.transition(Dissolve(0.25), always=True, force=True, priority=2)
            Start(target)()
        elif kind == "flashback":
            _book_runtime["keep_open_on_return"] = True
            renpy.music.stop(channel="music", fadeout=0.5)
            # Сохраняем мягкий выход из чёрного вместо ромбов
            old_t = config.enter_replay_transition
            config.enter_replay_transition = Dissolve(0.45)
            try:
                Replay(target, locked=False)()
            finally:
                config.enter_replay_transition = old_t
                _book_runtime["keep_open_on_return"] = False
                _book_runtime["phase"] = "open"
                _book_runtime["phase_epoch"] = 0.0
                book_enter_audio()
                renpy.restart_interaction()
        elif kind == "cg":
            _book_runtime["keep_open_on_return"] = True
            renpy.run(ShowMenu("gallery_view", item=target, _transition=Dissolve(0.30)))

    def book_request_close():
        """По ESC или кнопке: короткое 3D-закрытие книги -> возврат в Главное меню."""
        phase = _book_runtime["phase"]
        if phase == "zooming":
            return
        if phase == "closed":
            book_finish_closing()
            return
        if phase == "closing":
            return
        _book_runtime["phase"] = "closing"
        _book_runtime["phase_epoch"] = _bs_time.perf_counter()
        book_play_sfx("close")
        if getattr(persistent, "disable_gpu_animations", False):
            book_finish_closing()
        else:
            renpy.restart_interaction()

    def book_finish_closing():
        _book_runtime["phase"] = "closed"
        _book_runtime["phase_epoch"] = 0.0
        _book_runtime["keep_open_on_return"] = False
        book_leave_audio()
        if getattr(store, "main_menu", True):
            renpy.run(ShowMenu("main_menu", _transition=diamond_wipe))
        else:
            renpy.run(Return())
