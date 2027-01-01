################################################################################
## Модуль динамических имён персонажей (Dynamic Character Names System)
## Semitone Resonance — Декларативный реестр, неразрушающий after_load,
## поддержка подглав, флешбэков, Rollback и VS Code Warp.
################################################################################

# -----------------------------------------------------------------------------
# 1. ROLLBACK-SAFE СОСТОЯНИЕ (хранится в сохранениях и откатывается нативно)
# -----------------------------------------------------------------------------

# Основное хранилище текущих имён: { char_id: canonical_ru_name }
default character_name_states = {}

# Последнее значение, синхронизированное нашим API в legacy-переменную
# (позволяет замечать прямые присваивания вида `$ oganesson_display_name = "..."`)
default character_name_last_synced = {}

# Стеки временных переопределений для снов/флешбэков: { char_id: [name, ...] }
default character_name_overrides = {}

# Максимальный достигнутый сюжетный прогресс (шкала 0..900)
default character_name_progress = 0

# Зеркальные legacy-переменные для полной обратной совместимости
# со старыми сейвами, модами и консольными командами
default argon_display_name = "???"
default oganesson_display_name = "Опекунша"
default mika_display_name = "Мика"


# -----------------------------------------------------------------------------
# 2. ДЕКЛАРАТИВНЫЙ РЕЕСТР И ШКАЛА ПРОГРЕССА (init -2 — раньше define Character)
# -----------------------------------------------------------------------------

init -2 python:
    import builtins as _dyn_builtins
    import re as _dyn_re

    _DYN_UNSET = object()
    _reveal_anchor_line_cache = {}

    # Шкала сюжетного прогресса на старте каждой главы (script.rpy).
    # Внутриглавные раскрытия лежат строго между началами глав:
    #   350 — раскрытие Аргона (chapter3/7-path-sorting-station.rpy)
    #   480 — раскрытие фамилии Мики (chapter4.5/7-academic.rpy)
    #   550 — раскрытие Оганессон (chapter5/12-oganesson.rpy)
    CHAPTER_START_PROGRESS = {
        0:   0,     # Пролог
        1:   100,   # Глава 1
        2:   200,   # Глава 2
        3:   300,   # Глава 3 (начало: Аргон ещё "???")
        4:   400,   # Глава 4.0 (Аргон уже "Аргон")
        4.5: 450,   # Глава 4.5 — Акт I
        4.6: 460,   # Глава 4.5 — Акт II (начало: Мика ещё "Мика" до 7-academic.rpy)
        5:   500,   # Глава 5 (Мика уже "Мика Китамура", Оганессон ещё "Опекунша")
        6:   600,   # Глава 6 (Оганессон уже "Оганессон")
        7:   700,   # Глава 7
        8:   800,   # Глава 8
        9:   900,   # Глава 9
    }

    # Реестр персонажей с динамическими именами.
    # Новых персонажей можно добавлять сюда или через register_dynamic_character(...).
    DYNAMIC_CHARACTER_REGISTRY = {
        "argon": {
            "default": "???",
            "legacy_var": "argon_display_name",
            "stages": (
                (0,   "???"),
                (350, "Аргон"),
            ),
            "reveal_anchors": (
                {
                    "file_suffix": "chapters/chapter3/7-path-sorting-station.rpy",
                    "markers": ('reveal_character_name("argon"', "reveal_character_name('argon'", 'argon_display_name = "Аргон"'),
                    "fallback_line": 76,
                    "progress": 350,
                },
                {
                    "file_suffix": "chapters/chapter3/9-argon-apartment-old.rpy",
                    "markers": ('reveal_character_name("argon"', "reveal_character_name('argon'", 'argon_display_name = "Аргон"'),
                    "fallback_line": 84,
                    "progress": 350,
                },
            ),
        },
        "mika": {
            "default": "Мика",
            "legacy_var": "mika_display_name",
            "stages": (
                (0,   "Мика"),
                (480, "Мика Китамура"),
            ),
            "reveal_anchors": (
                {
                    "file_suffix": "chapters/chapter4.5/7-academic.rpy",
                    "markers": ('reveal_character_name("mika"', "reveal_character_name('mika'", 'mika_display_name = "Мика Китамура"'),
                    "fallback_line": 381,
                    "progress": 480,
                },
            ),
        },
        "oganesson": {
            "default": "Опекунша",
            "legacy_var": "oganesson_display_name",
            "stages": (
                (0,   "Опекунша"),
                (550, "Оганессон"),
            ),
            "reveal_anchors": (
                {
                    "file_suffix": "chapters/chapter5/12-oganesson.rpy",
                    "markers": ('reveal_character_name("oganesson"', "reveal_character_name('oganesson'", 'oganesson_display_name = "Оганессон"'),
                    "fallback_line": 52,
                    "progress": 550,
                },
            ),
        },
    }

    # Точные соответствия файлов (внутри глав с промежуточными раскрытиями) → прогресс
    SCENE_FILE_PROGRESS = (
        # Глава 3 — после раскрытия Аргона (7-path-sorting-station.rpy обрабатывается якорем)
        ("chapters/chapter3/8-sorting-station.rpy", 350),
        ("chapters/chapter3/9-argon-apartment-old.rpy", 350),
        ("chapters/chapter3/10-end.rpy", 350),

        # Глава 4.5 — Акт II до раскрытия фамилии Мики (7-academic.rpy обрабатывается якорем)
        ("chapters/chapter4.5/chapter-4.5b.rpy", 460),
        ("chapters/chapter4.5/6-boulevard-fair.rpy", 460),
        ("chapters/chapter4.5/7-academic.rpy", 460),

        # Глава 4.5 — Акт II после раскрытия фамилии Мики
        ("chapters/chapter4.5/8-busted-enemy.rpy", 480),
        ("chapters/chapter4.5/9-lily-rescue.rpy", 480),
        ("chapters/chapter4.5/10-hostage.rpy", 480),
        ("chapters/chapter4.5/11-deadwall.rpy", 480),
        ("chapters/chapter4.5/12-epilogue.rpy", 480),
        ("chapters/chapter4.5/13-cutscene.rpy", 480),
        ("chapters/chapter4.5/slice-of-life/3-lily.rpy", 480),
        ("chapters/chapter4.5/slice-of-life/4-penthouse.rpy", 480),
        ("chapters/chapter4.5/slice-of-life/5-seraphina.rpy", 480),
        ("chapters/chapter4.5/slice-of-life/6-ayame.rpy", 480),
    )

    # Точные соответствия меток глав/подглав → прогресс (для menu_play, call_to_label и return_stack)
    LABEL_PROGRESS_MAP = {
        # Точки входа из script.rpy и оркестраторы глав
        "chapter_0": 0,
        "chapter_1": 100,
        "chapter_1_rpy": 100,
        "chapter_2": 200,
        "chapter_2_rpy": 200,
        "chapter_3": 300,
        "chapter_3_rpy": 300,
        "chapter_4": 400,
        "chapter_4_rpy": 400,
        "chapter_4_5a": 450,
        "chapter_4_5_rpy_act1": 450,
        "chapter_4_5b": 460,
        "chapter_4_5_rpy_act2": 460,
        "chapter_5": 500,
        "chapter_5_rpy": 500,
        "chapter_6": 600,
        "chapter_6_rpy": 600,
        "chapter_7": 700,
        "chapter_7_rpy": 700,
        "chapter_8": 800,
        "chapter_8_rpy": 800,
        "chapter_9": 900,
        "chapter_9_rpy": 900,

        # Подглавы Главы 3 после раскрытия Аргона
        "chapter3_the_heist_start": 350,
        "chapter3_escape": 350,
        "chapter3_breather": 350,
        "chapter3_on_train": 350,

        # Подглавы Главы 4.5 Акт II (до и после раскрытия Мики)
        "chapter4_5_boulevard_night": 460,
        "chapter4_5_morning_after": 460,
        "chapter4_5_classroom_intro": 460,
        "chapter4_5_akari_arrest": 480,
        "chapter4_5_seraphina_penthouse": 480,
        "chapter4_5_lily_cafe": 480,
        "chapter4_5_awakening_and_finale": 480,
        "chapter4_5_finale": 480,
        "chapter4_5_epilogue": 480,
        "chapter4_5_ayame_rehab": 480,

        # Особые метки Главы 5, не начинающиеся с chapter5_/ch5_
        "station_server_room_entry": 500,

        # Особая метка Главы 7, чьё имя начинается с chapter6_
        "chapter6_oganesson_hunt": 700,
    }

    # Префиксы меток сцен для автоматического определения главы без ручного перечисления всех меток
    LABEL_PREFIX_PROGRESS = (
        ("chapter9_", 900),
        ("ch9_", 900),
        ("chapter8_", 800),
        ("ch8_", 800),
        ("chapter7_", 700),
        ("ch7_", 700),
        ("chapter6_", 600),
        ("ch6_", 600),
        ("chapter5_", 500),
        ("ch5_", 500),
        ("chapter4_5_", 450),
        ("chapter4_0_", 400),
        ("chapter4_", 400),
        ("chapter3_", 300),
        ("ch3_", 300),
        ("chapter2_", 200),
        ("ch2_", 200),
        ("chapter1_", 100),
        ("ch1_", 100),
    )

    # Автоматические временные переопределения имён внутри флешбэков и повторов из галереи
    # (не мутируют глобальное состояние character_name_states / *_display_name)
    FLASHBACK_NAME_OVERRIDES = (
        {
            "file_suffix": "flashbacks/oganesson/1-oganesson_flashback.rpy",
            "labels": ("oganesson_school_flashback_1", "_call_oganesson_school_flashback_1"),
            "overrides": {
                "oganesson": "Опекунша",
            },
        },
    )

    # Метки/префиксы флешбэков, вход в которые не должен менять основной прогресс глав
    FLASHBACK_LABEL_PREFIXES = (
        "dream_sequence_",
        "oganesson_school_flashback",
        "krypton_firstmeet_flashback",
        "chapter1_krypton_baddream",
        "chapter4_5_nari_flashback",
        "chapter4_5_lily_flashback",
        "chapter4_5_seraphina_flashback",
    )


    # -------------------------------------------------------------------------
    # 3. ВНУТРЕННИЕ ХЕЛПЕРЫ (состояние, AST-якоря, определение локации)
    # -------------------------------------------------------------------------

    def register_dynamic_character(char_id, default_name, stages=None, legacy_var=None, reveal_anchors=()):
        """
        Регистрирует нового персонажа с динамическим именем (для новых глав или модов).
        """
        if not stages:
            stages = ((0, default_name),)
        else:
            stages = tuple(sorted(stages, key=lambda pair: pair[0]))

        DYNAMIC_CHARACTER_REGISTRY[char_id] = {
            "default": default_name,
            "legacy_var": legacy_var,
            "stages": stages,
            "reveal_anchors": tuple(reveal_anchors or ()),
        }
        _reveal_anchor_line_cache.clear()

    def _ensure_dynamic_name_stores():
        """Гарантирует наличие rollback-safe контейнеров в store (в т.ч. для старых сейвов)."""
        states = getattr(store, "character_name_states", None)
        if not isinstance(states, _dyn_builtins.dict):
            store.character_name_states = {}
            states = store.character_name_states

        last_synced = getattr(store, "character_name_last_synced", None)
        if not isinstance(last_synced, _dyn_builtins.dict):
            store.character_name_last_synced = {}
            last_synced = store.character_name_last_synced

        overrides = getattr(store, "character_name_overrides", None)
        if not isinstance(overrides, _dyn_builtins.dict):
            store.character_name_overrides = {}
            overrides = store.character_name_overrides

        if not isinstance(getattr(store, "character_name_progress", None), (_dyn_builtins.int, _dyn_builtins.float)):
            store.character_name_progress = 0

        return states, last_synced, overrides

    def _normalize_script_path(path_val):
        return str(path_val or "").replace("\\", "/")

    def _get_target_filename_line():
        """
        Возвращает (filename, linenumber) активной сюжетной строки.
        Внутри _after_load / config.after_load_callbacks / after_warp текущий узел
        временно указывает на 00start.rpy или dynamic_names.rpy, а целевая строка
        лежит на вершине context().return_stack (come_from) — извлекаем её через script.lookup.
        """
        try:
            fn, ln = renpy.get_filename_line()
        except Exception:
            fn, ln = "", 0
        norm_fn = _normalize_script_path(fn)
        if "game-scripts/" in norm_fn:
            return norm_fn, int(ln or 0)

        try:
            ctx = renpy.game.context()
            script = getattr(renpy.game, "script", None)
            if ctx is not None and script is not None:
                for node_name in reversed(list(ctx.return_stack)):
                    try:
                        node = script.lookup(node_name)
                    except Exception:
                        node = None
                    if node is not None:
                        nfn = _normalize_script_path(getattr(node, "filename", ""))
                        if "game-scripts/" in nfn:
                            return nfn, int(getattr(node, "linenumber", 0) or 0)
        except Exception:
            pass

        return norm_fn, int(ln or 0)

    def _get_safe_return_stack():
        try:
            return list(renpy.get_return_stack())
        except Exception:
            try:
                ctx = renpy.game.context()
                return list(ctx.return_stack) if ctx is not None else []
            except Exception:
                return []

    def _resolve_anchor_line(file_suffix, markers, fallback_line):
        """
        Динамически находит актуальный номер строки раскрытия в AST нужного файла,
        чтобы сдвиг строк при редактировании сценария не ломал warp и after_load.
        """
        cache_key = (file_suffix, tuple(markers))
        if cache_key in _reveal_anchor_line_cache:
            return _reveal_anchor_line_cache[cache_key]

        found_line = None
        try:
            script = getattr(renpy.game, "script", None)
            namemap = getattr(script, "namemap", None) if script is not None else None
            if namemap:
                py_cls = getattr(renpy.ast, "Python", None)
                for node in namemap.values():
                    if py_cls is not None and not isinstance(node, py_cls):
                        continue
                    nfn = _normalize_script_path(getattr(node, "filename", ""))
                    if not nfn.endswith(file_suffix):
                        continue
                    code_obj = getattr(node, "code", None)
                    src = getattr(code_obj, "source", "") if code_obj is not None else ""
                    if not src:
                        continue
                    if any(m in src for m in markers):
                        nln = int(getattr(node, "linenumber", 0) or 0)
                        if nln > 0 and (found_line is None or nln < found_line):
                            found_line = nln
        except Exception:
            found_line = None

        result = found_line if found_line is not None else int(fallback_line)
        _reveal_anchor_line_cache[cache_key] = result
        return result

    def _get_flashback_override(char_id, filename=None, ret_stack=None):
        """Проверяет, активен ли флешбэк с временным переопределением имени."""
        in_replay = getattr(store, "_in_replay", None)
        if filename is None:
            filename, _ = _get_target_filename_line()
        else:
            filename = _normalize_script_path(filename)
        if ret_stack is None:
            ret_stack = _get_safe_return_stack()

        for rule in FLASHBACK_NAME_OVERRIDES:
            overrides = rule.get("overrides") or {}
            if char_id not in overrides:
                continue
            file_suffix = rule.get("file_suffix", "")
            labels = rule.get("labels") or ()
            if file_suffix and filename.endswith(file_suffix):
                return overrides[char_id]
            if in_replay and in_replay in labels:
                return overrides[char_id]
            for frame in ret_stack:
                if isinstance(frame, str) and frame in labels:
                    return overrides[char_id]
        return None

    def _infer_progress_from_file(filename, line=0):
        """Определяет сюжетный прогресс по пути к файлу главы и номеру строки."""
        norm_fn = _normalize_script_path(filename)
        if not norm_fn or "chapters/" not in norm_fn:
            return None

        # 1. Проверяем точные якоря раскрытия (учитывают конкретную строку внутри файла)
        anchor_progress = None
        for entry in DYNAMIC_CHARACTER_REGISTRY.values():
            for anchor in entry.get("reveal_anchors", ()):
                if norm_fn.endswith(anchor["file_suffix"]):
                    reveal_line = _resolve_anchor_line(
                        anchor["file_suffix"],
                        anchor["markers"],
                        anchor["fallback_line"],
                    )
                    if int(line or 0) >= reveal_line:
                        if anchor_progress is None or anchor["progress"] > anchor_progress:
                            anchor_progress = anchor["progress"]
        if anchor_progress is not None:
            return anchor_progress

        # 2. Точные соответствия отдельных файлов (в главах с внутриглавными раскрытиями)
        for suffix, prog in SCENE_FILE_PROGRESS:
            if norm_fn.endswith(suffix):
                return prog

        # 3. Общее определение по папке chapters/chapter<N>/
        m = _dyn_re.search(r"chapters/chapter(\d+(?:\.\d+)?)/", norm_fn)
        if m:
            chap_str = m.group(1)
            if chap_str == "4.5":
                return 450
            try:
                chap_val = float(chap_str)
                if chap_val.is_integer():
                    chap_key = int(chap_val)
                else:
                    chap_key = chap_val
                if chap_key in CHAPTER_START_PROGRESS:
                    return CHAPTER_START_PROGRESS[chap_key]
            except Exception:
                pass

        return None

    def _infer_progress_from_label(label_name):
        """Определяет сюжетный прогресс по имени метки (главы, подглавы или call-кадра)."""
        if not isinstance(label_name, str) or not label_name:
            return None

        name = label_name
        if name.startswith("_call_"):
            name = name[6:]

        # Пропускаем флешбэки — они не задают прогресс основной сюжетной линии
        for fb_prefix in FLASHBACK_LABEL_PREFIXES:
            if name.startswith(fb_prefix):
                return None

        if name in LABEL_PROGRESS_MAP:
            return LABEL_PROGRESS_MAP[name]

        # Поддержка повторяющихся call-суффиксов Ren'Py (например, _call_chapter_5_rpy_1)
        m_chap = _dyn_re.match(r"^chapter_(\d+)_rpy(?:_\d+)?$", name)
        if m_chap:
            chap_num = int(m_chap.group(1))
            return CHAPTER_START_PROGRESS.get(chap_num)

        if name.startswith("chapter_4_5_rpy_act2"):
            return CHAPTER_START_PROGRESS[4.6]
        if name.startswith("chapter_4_5_rpy_act1"):
            return CHAPTER_START_PROGRESS[4.5]

        for prefix, prog in LABEL_PREFIX_PROGRESS:
            if name.startswith(prefix):
                return prog

        return None

    def _infer_progress_from_save_name():
        """Последний резервный источник (для старых сейвов вне обычных файлов/стеков)."""
        raw = str(getattr(store, "save_name", "") or "")
        if not raw:
            return None
        m = _dyn_re.search(r"(?:Глава|Chapter)\s+(\d+(?:\.\d+)?)", raw, _dyn_re.IGNORECASE)
        if not m:
            return None
        chap_str = m.group(1)
        if chap_str == "4.5":
            if "Акт II" in raw or "Act II" in raw:
                return CHAPTER_START_PROGRESS[4.6]
            return CHAPTER_START_PROGRESS[4.5]
        try:
            chap_num = int(float(chap_str))
            return CHAPTER_START_PROGRESS.get(chap_num)
        except Exception:
            return None

    def infer_story_progress(filename=None, line=None, label_name=None, ret_stack=None):
        """
        Комплексно определяет текущий сюжетный прогресс (0..900).
        Приоритет:
          1) активный файл/строка сюжета (включая точные AST-якоря раскрытия);
          2) явно переданная метка (из label_callbacks);
          3) самый внутренний подходящий кадр return_stack (исправляет call_to_label поверх Главы 1);
          4) fallback по store.save_name.
        """
        if filename is None:
            filename, detected_line = _get_target_filename_line()
            if line is None:
                line = detected_line
        else:
            line = int(line or 0)

        prog = _infer_progress_from_file(filename, line)
        if prog is not None:
            return prog

        if label_name:
            prog = _infer_progress_from_label(label_name)
            if prog is not None:
                return prog

        if ret_stack is None:
            ret_stack = _get_safe_return_stack()
        for frame in reversed(ret_stack):
            if isinstance(frame, str):
                prog = _infer_progress_from_label(frame)
                if prog is not None:
                    return prog

        return _infer_progress_from_save_name()

    def _get_stage_for_progress(entry, progress):
        """Возвращает (stage_index, stage_name) для указанного значения прогресса."""
        stages = entry["stages"]
        best_idx = 0
        best_name = stages[0][1]
        for idx, (min_prog, name) in enumerate(stages):
            if progress >= min_prog:
                best_idx = idx
                best_name = name
        return best_idx, best_name

    def _get_stage_index_for_name(entry, name_val):
        """Возвращает индекс стадии имени в реестре или None, если имя кастомное."""
        for idx, (_, stage_name) in enumerate(entry["stages"]):
            if name_val == stage_name:
                return idx
        return None

    def _get_raw_stored_name(char_id):
        """Возвращает текущее сохранённое имя персонажа (с учётом legacy-переменных)."""
        entry = DYNAMIC_CHARACTER_REGISTRY.get(char_id)
        if entry is None:
            return str(char_id)

        states, last_synced, _ = _ensure_dynamic_name_stores()
        legacy_var = entry.get("legacy_var")
        legacy_val = getattr(store, legacy_var, None) if legacy_var else None
        synced_val = last_synced.get(char_id, _DYN_UNSET)

        if legacy_val:
            # Если внешний скрипт, мод или консоль напрямую присвоили *_display_name
            if synced_val is not _DYN_UNSET and legacy_val != synced_val:
                return legacy_val
            if char_id not in states:
                return legacy_val

        if char_id in states and states[char_id]:
            return states[char_id]

        return entry["default"]

    def _write_character_name(char_id, new_name):
        """Атомарно обновляет основное состояние и зеркальную legacy-переменную."""
        entry = DYNAMIC_CHARACTER_REGISTRY.get(char_id)
        states, last_synced, _ = _ensure_dynamic_name_stores()
        states[char_id] = new_name
        last_synced[char_id] = new_name
        if entry and entry.get("legacy_var"):
            setattr(store, entry["legacy_var"], new_name)


    # -------------------------------------------------------------------------
    # 4. ПУБЛИЧНЫЙ API (скрипты, UI, Character dynamic=True)
    # -------------------------------------------------------------------------

    def resolve_character_name(char_id):
        """
        Живой резолвер имени для Character("resolve_character_name('<id>')", dynamic=True).
        Возвращает каноническую строку (Ren'Py переводит её через translate_string).
        Приоритет:
          1) явное временное переопределение (push_character_name_override);
          2) автоматическое переопределение флешбэка (FLASHBACK_NAME_OVERRIDES);
          3) прямое legacy-присваивание / основное состояние / дефолт реестра.
        """
        entry = DYNAMIC_CHARACTER_REGISTRY.get(char_id)
        if entry is None:
            return str(char_id)

        _, _, overrides = _ensure_dynamic_name_stores()
        ov = overrides.get(char_id)
        if isinstance(ov, (_dyn_builtins.list, _dyn_builtins.tuple)) and ov:
            return ov[-1]
        elif isinstance(ov, _dyn_builtins.str) and ov:
            return ov

        fb_name = _get_flashback_override(char_id)
        if fb_name is not None:
            return fb_name

        return _get_raw_stored_name(char_id)

    def get_character_display_name(char_id, translated=True):
        """Удобный хелпер для экранов и Python-логики (с опциональным переводом)."""
        raw = resolve_character_name(char_id)
        if translated:
            try:
                return renpy.translation.translate_string(raw)
            except Exception:
                return raw
        return raw

    def set_character_name(char_id, new_name, progress=None):
        """Задаёт новое отображаемое имя персонажа (rollback-safe) и синхронизирует legacy-зеркало."""
        _write_character_name(char_id, new_name)
        if progress is not None:
            cur_prog = getattr(store, "character_name_progress", 0) or 0
            if progress > cur_prog:
                store.character_name_progress = progress

    def reveal_character_name(char_id, stage_index=1):
        """
        Раскрывает имя персонажа до указанной стадии из DYNAMIC_CHARACTER_REGISTRY.
        Пример: `$ reveal_character_name("oganesson")` → "Оганессон".
        """
        entry = DYNAMIC_CHARACTER_REGISTRY.get(char_id)
        if entry is None:
            return None
        stages = entry["stages"]
        idx = max(0, min(len(stages) - 1, int(stage_index)))
        min_prog, target_name = stages[idx]
        set_character_name(char_id, target_name, progress=min_prog)
        return target_name

    def push_character_name_override(char_id, temp_name):
        """Временно подменяет имя персонажа (например, для сна/флешбэка) без сброса прогресса."""
        _, _, overrides = _ensure_dynamic_name_stores()
        stack = list(overrides.get(char_id) or [])
        stack.append(temp_name)
        overrides[char_id] = stack

    def pop_character_name_override(char_id):
        """Снимает последнее временное переопределение имени персонажа."""
        _, _, overrides = _ensure_dynamic_name_stores()
        stack = list(overrides.get(char_id) or [])
        if stack:
            stack.pop()
        if stack:
            overrides[char_id] = stack
        else:
            overrides.pop(char_id, None)

    def apply_character_names_for_progress(progress, mode="upgrade_only"):
        """
        Синхронизирует имена всех зарегистрированных персонажей под сюжетный прогресс.
          - mode="exact": жёстко устанавливает базовые имена (для старта главы и after_warp).
          - mode="upgrade_only": только повышает недостающие имена, НИКОГДА не откатывает
            уже раскрытые имена назад (для after_load / Shift+R / подглав).
        """
        if progress is None:
            return
        states, _, _ = _ensure_dynamic_name_stores()

        if mode == "exact":
            for char_id, entry in DYNAMIC_CHARACTER_REGISTRY.items():
                _, expected_name = _get_stage_for_progress(entry, progress)
                _write_character_name(char_id, expected_name)
            store.character_name_progress = progress
            return

        # Неразрушающий режим upgrade_only
        for char_id, entry in DYNAMIC_CHARACTER_REGISTRY.items():
            expected_idx, expected_name = _get_stage_for_progress(entry, progress)
            current_name = _get_raw_stored_name(char_id)
            current_idx = _get_stage_index_for_name(entry, current_name)

            if current_idx is not None and current_idx < expected_idx:
                _write_character_name(char_id, expected_name)
            elif char_id not in states:
                # Миграция старого сейва: фиксируем сохранённое значение без изменения
                _write_character_name(char_id, current_name)

        cur_prog = getattr(store, "character_name_progress", 0) or 0
        if progress > cur_prog:
            store.character_name_progress = progress

    def sync_character_names_for_chapter(chap_num, mode="exact"):
        """Устанавливает базовые имена для начала главы (вызывается из game/script.rpy)."""
        progress = CHAPTER_START_PROGRESS.get(chap_num)
        if progress is None:
            try:
                num = float(chap_num)
                if num >= 6:
                    progress = 600
                elif num >= 5:
                    progress = 500
                elif num >= 4.6:
                    progress = 460
                elif num >= 4.5:
                    progress = 450
                elif num >= 4:
                    progress = 400
                elif num >= 3:
                    progress = 300
                elif num >= 2:
                    progress = 200
                elif num >= 1:
                    progress = 100
                else:
                    progress = 0
            except Exception:
                progress = 0
        apply_character_names_for_progress(progress, mode=mode)

    def fix_chapter_names(chap_num):
        """Алиас обратной совместимости со старыми скриптами и модами."""
        sync_character_names_for_chapter(chap_num, mode="exact")

    def sync_character_names_from_runtime(mode="upgrade_only", label_name=None):
        """Определяет текущую позицию в сюжете и синхронизирует динамические имена."""
        prog = infer_story_progress(label_name=label_name)
        if prog is not None:
            apply_character_names_for_progress(prog, mode=mode)
        return prog


    # -------------------------------------------------------------------------
    # 5. АВТОМАТИЧЕСКИЕ ХУКИ ЖИЗНЕННОГО ЦИКЛА (after_load, label_callbacks)
    # -------------------------------------------------------------------------

    def _after_load_sync_character_names():
        """
        Вызывается при загрузке любого сохранения и при Shift+R / автоперезагрузке.
        Работает строго в неразрушающем режиме upgrade_only:
          - НИКОГДА не откатывает уже раскрытые имена (в т.ч. в Главе 5 и Главе 3);
          - автоматически дообновляет старые сейвы (в т.ч. Главы 6–9 и подглавы).
        """
        sync_character_names_from_runtime(mode="upgrade_only")

    def _on_label_entered_sync_names(label_name, abnormal):
        """
        Подхватывает прямой переход в подглаву (menu_play / DiamondStart)
        или вызов метки из VS Code (call_to_label), минующий script.rpy.
        """
        if not isinstance(label_name, str) or not label_name or label_name.startswith("_"):
            return
        if getattr(store, "_in_replay", None):
            return
        for fb_prefix in FLASHBACK_LABEL_PREFIXES:
            if label_name.startswith(fb_prefix):
                return

        target_prog = _infer_progress_from_label(label_name)
        if target_prog is None:
            return

        cur_prog = getattr(store, "character_name_progress", 0) or 0
        if target_prog > cur_prog:
            apply_character_names_for_progress(target_prog, mode="upgrade_only")

    if _after_load_sync_character_names not in config.after_load_callbacks:
        config.after_load_callbacks.append(_after_load_sync_character_names)

    if _on_label_entered_sync_names not in config.label_callbacks:
        config.label_callbacks.append(_on_label_entered_sync_names)


# -----------------------------------------------------------------------------
# 6. ПОДДЕРЖКА VS CODE WARP (восстановление имён с учётом целевой строки)
# -----------------------------------------------------------------------------

label after_warp:
    python:
        sync_character_names_from_runtime(mode="exact")
    return
