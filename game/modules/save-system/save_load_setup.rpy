################################################################################
## Модуль системы сохранений и загрузки (Save & Load System Setup)
## Doctor Neon Prototype — Native Ren'Py Save/Load Helpers
################################################################################

default save_name = _("Пролог")

init -1 python:

    def update_chapter_save_info(chap_text, tit_text):
        """
        Обновляет стандартную переменную store.save_name при показе экрана главы.
        Ren'Py автоматически записывает store.save_name в метаданные сейва
        при вызове нативного FileSave(slot) и читает через FileSaveName(slot).
        """
        chap_str = str(chap_text).strip() if chap_text else ""
        tit_str = str(tit_text).strip() if tit_text else ""
        if chap_str and tit_str:
            store.save_name = chap_str + " — " + tit_str
        elif chap_str:
            store.save_name = chap_str
        elif tit_str:
            store.save_name = tit_str
        else:
            store.save_name = _("Сюжетное сохранение")

    def get_save_slot_title(slot):
        """
        Возвращает читаемый заголовок карточки слота на основе нативного FileCurrentPage().
        """
        page = FileCurrentPage()
        if page == "auto":
            return __("АВТО #{}").format(slot)
        elif page == "quick":
            return __("БЫСТРОЕ #{}").format(slot)
        return __("СЛОТ {}-{}").format(page, slot)

    def format_save_slot_chapter(raw_name, max_len=38):
        """
        Форматирует название главы из FileSaveName(slot) в одну аккуратную строку.
        """
        text_val = str(raw_name).strip() if raw_name else ""
        if not text_val:
            return __("Сюжетное сохранение")
        if " — " in text_val:
            parts = [renpy.translate_string(p.strip()) for p in text_val.split(" — ")]
            text_val = " — ".join(parts)
        else:
            text_val = renpy.translate_string(text_val)
        if len(text_val) > max_len:
            return text_val[:max_len - 1].rstrip() + "…"
        return text_val

    _CH3_QUEST_FILE_PREFIXES = (
        "chapters/chapter3/1-start.rpy",
        "chapters/chapter3/2.",
        "chapters/chapter3/3-chase.rpy",
        "chapters/chapter3/4-argon.rpy",
        "chapters/chapter3/5-distillation.rpy",
    )

    _CH3_QUEST_CALL_FRAMES = (
        "_call_chapter3_part1_start",
        "_call_ch3_hall_explore",
    )

    _CH5_QUEST_FILE_SEGMENTS = (
        "chapters/chapter5/level-1/2-start.rpy",
        "chapters/chapter5/level-2/",
        "chapters/chapter5/level-3/",
        "chapters/chapter5/level-4/",
    )

    def _after_load_restore_quest_rollback():
        """
        Восстанавливает корректное состояние _rollback после загрузки сохранения.
        Отключает откат строго внутри квестовых секций Глав 3 и 5,
        не затрагивая сцены до и после квестов и все остальные главы (0–9).
        """
        getter = getattr(store, "_get_target_filename_line", None)
        if callable(getter):
            target_fn, _ = getter()
        else:
            fn, _ = renpy.get_filename_line()
            target_fn = str(fn or "").replace("\\", "/")

        try:
            ret_stack = list(renpy.get_return_stack())
        except Exception:
            ret_stack = []

        # Глава 5: отключаем rollback только внутри квестовых уровней, пока игрок не зашёл в серверную
        if "chapters/chapter5/" in target_fn:
            in_ch5_quest = any(seg in target_fn for seg in _CH5_QUEST_FILE_SEGMENTS)
            if in_ch5_quest and not getattr(store, "ch5_entered_server_room", False):
                store._rollback = False
            else:
                store._rollback = True
            return

        # Глава 3: отключаем rollback строго во время квеста (до ch3_briefing_scene)
        if "chapters/chapter3/" in target_fn:
            in_ch3_quest = any(pref in target_fn for pref in _CH3_QUEST_FILE_PREFIXES)
            store._rollback = not in_ch3_quest
            return

        # Fallback по стеку вызовов (например, при загрузке из флешбэка внутри квеста)
        for frame in reversed(ret_stack):
            if not isinstance(frame, str):
                continue
            if frame in _CH3_QUEST_CALL_FRAMES:
                store._rollback = False
                return
            if frame == "_call_chapter5_start" and not getattr(store, "ch5_entered_server_room", False):
                store._rollback = False
                return
            if frame.startswith("_call_chapter_"):
                break

        store._rollback = True

    if _after_load_restore_quest_rollback not in config.after_load_callbacks:
        config.after_load_callbacks.append(_after_load_restore_quest_rollback)
