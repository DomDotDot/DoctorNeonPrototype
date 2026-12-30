init -999 python:
    import os
    import re
    import hashlib
    import zipfile
    import threading
    import time

    # === КОНФИГУРАЦИЯ ===
    DLC_REPO_URL = "https://github.com/DomDotDot/DoctorNeonPrototype/releases/download"
    DLC_GITHUB_RELEASES_API = "https://api.github.com/repos/DomDotDot/DoctorNeonPrototype/releases?per_page=30"
    DLC_CDN_MANIFEST_URL = "https://raw.githubusercontent.com/DomDotDot/BrightestNeonLauncher-CDN/main/games/semitone-resonance/manifest.json"

    _DLC_DOWNLOAD_TAG_RE = re.compile(r"/releases/download/([^/]+)/")

    # Список DLC
    # id: уникальный код
    # file: имя архива
    # url_version: резервный тег GitHub Releases на случай недоступности GitHub API и CDN
    # min_dlc_version: минимальная актуальная версия манифеста DLC для текущего билда
    # required_files: контрольный список ключевых файлов актуального пакета
    # folder: куда распаковать (относительно папки game/)
    #
    # ПРИМЕЧАНИЕ (Автопоиск версии DLC):
    # При загрузке менеджер автоматически ищет через GitHub Releases API релиз с файлом
    # assets.zip, чья версия <= config.version (сначала точное совпадение, например v0.8.22,
    # а если в текущем патче архив не перезаливался — ближайший предыдущий релиз с assets.zip).
    # Если GitHub API недоступен (например, rate limit), используется CDN-манифест лаунчера,
    # а затем прямой резервный тег url_version.
    dlc_catalog = [
        {
            "id": "assets",
            "file": "assets.zip",
            "url_version": "v0.8.22", # Резервный тег, если GitHub API и CDN недоступны
            "min_dlc_version": "0.8.22", # Минимальная версия dlc_manifest.json для 0.8.22-early
            "required_files": (
                "audio/music/BGM/NightMare.opus",
                "audio/music/BGM/Caduceus.opus",
                "audio/music/BGM/ExecutionTime.opus",
                "audio/music/BGM/Stargazer.opus",
                "audio/music/BGM/Serenity.opus",
                "audio/ambient/Linger.opus",
            ),
            "folder": ".", # Распаковываем в корень game/
            "manifest": "dlc_manifest.json",
            "title": _("Полный пакет ресурсов"),
            "desc": _("Звуки, музыка и озвучка (включает все предыдущие пакеты)."),
            # --- СЕКЦИЯ СБОРКИ (DEV ONLY) ---
            # Указываем папки, которые нужно упаковать в этот DLC.
            # Билдер сам найдет файлы, создаст манифест и архив.
            "build_sources": ["audio", "tl/english_us/audio"]
        }
    ]

    # === ГЛОБАЛЬНЫЕ ПЕРЕМЕННЫЕ СОСТОЯНИЯ ===
    dlc_state = {
        "progress": 0.0,
        "mb_cur": 0.0,
        "mb_total": 0.0,
        "phase": "init", # init, connecting, downloading, verifying, unzipping, waiting, done, cancelled, error
        "error_msg": None,
        "should_cancel": False,
        "current_item": None,
        "resolved_tag": None,
        "is_done": False
    }

    _dlc_remote_cache = {
        "releases": None,
        "cdn": None,
        "resolved": {},
    }

    IS_WEB = renpy.variant("web")
    if not IS_WEB:
        import requests
    else:
        requests = None

    # === ЛОГИКА ===

    def get_dlc_status(dlc_item):
        """
        Возвращает статус DLC: 'installed', 'outdated' или 'missing'.
        Работает полностью локально (без сетевых запросов, не блокирует UI).
        """
        if "manifest" in dlc_item:
            return inspect_dlc_manifest(
                manifest_filename=dlc_item["manifest"],
                min_version=dlc_item.get("min_dlc_version"),
                required_files=dlc_item.get("required_files"),
            )

        if "check_file" in dlc_item:
            full_path = os.path.join(config.gamedir, dlc_item["check_file"])
            return "installed" if os.path.exists(full_path) else "missing"

        return "missing"

    def is_dlc_installed(dlc_item):
        """Возвращает True только если DLC установлено и соответствует актуальной версии."""
        return get_dlc_status(dlc_item) == "installed"

    def _extract_tag_from_download_url(url):
        if not url:
            return None
        match = _DLC_DOWNLOAD_TAG_RE.search(str(url))
        return match.group(1) if match else None

    def _select_release_asset_for_version(releases, asset_filename, target_version_str):
        """
        Выбирает наиболее свежий нечерновой релиз, содержащий asset_filename,
        с версией <= target_version_str (например, для 0.8.22 ищет v0.8.22,
        а если там архива нет — ближайший более ранний релиз с этим файлом).
        Если подходящих версий <= target нет, возвращает самый свежий доступный релиз с файлом.
        """
        target_ver = _dlc_version_tuple(target_version_str)
        target_clean = str(target_version_str or "").strip().lstrip("vV").lower()

        candidates = []
        for rel in (releases or []):
            if rel.get("draft", False):
                continue

            tag = str(rel.get("tag_name", "")).strip()
            rel_ver = _dlc_version_tuple(tag)
            published_at = str(rel.get("published_at") or rel.get("created_at") or "")

            for asset in rel.get("assets", []) or []:
                if asset.get("name") == asset_filename and asset.get("browser_download_url"):
                    tag_clean = tag.lstrip("vV").lower()
                    is_exact = 1 if (target_clean and tag_clean == target_clean) else 0
                    candidates.append({
                        "ver": rel_ver,
                        "is_exact": is_exact,
                        "published_at": published_at,
                        "tag": tag,
                        "url": asset["browser_download_url"],
                        "size_bytes": int(asset.get("size") or 0),
                    })
                    break

        if not candidates:
            return None

        if target_ver:
            le_candidates = [c for c in candidates if c["ver"] and c["ver"] <= target_ver]
            if le_candidates:
                le_candidates.sort(key=lambda c: (c["ver"], c["is_exact"], c["published_at"]), reverse=True)
                return le_candidates[0]

        candidates.sort(key=lambda c: (c["ver"], c["is_exact"], c["published_at"]), reverse=True)
        return candidates[0]

    def _fetch_github_releases(force_refresh=False):
        if IS_WEB or requests is None:
            return None
        if not force_refresh and _dlc_remote_cache["releases"] is not None:
            return _dlc_remote_cache["releases"]
        try:
            headers = {
                "User-Agent": "RenPy-Game-Client",
                "Accept": "application/vnd.github+json",
            }
            resp = requests.get(DLC_GITHUB_RELEASES_API, headers=headers, timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                if isinstance(data, list):
                    _dlc_remote_cache["releases"] = data
                    return data
            else:
                print("DLC Releases API HTTP {}".format(resp.status_code))
        except Exception as e:
            print("DLC Releases API Error: " + str(e))
        return None

    def _fetch_cdn_manifest(force_refresh=False):
        if IS_WEB or requests is None:
            return None
        if not force_refresh and _dlc_remote_cache["cdn"] is not None:
            return _dlc_remote_cache["cdn"]
        try:
            headers = {"User-Agent": "RenPy-Game-Client"}
            resp = requests.get(DLC_CDN_MANIFEST_URL, headers=headers, timeout=4)
            if resp.status_code == 200:
                data = resp.json()
                if isinstance(data, dict):
                    _dlc_remote_cache["cdn"] = data
                    return data
            else:
                print("DLC CDN Manifest HTTP {}".format(resp.status_code))
        except Exception as e:
            print("DLC CDN Manifest Error: " + str(e))
        return None

    def _get_cdn_dlc_entry(dlc_id, force_refresh=False):
        manifest = _fetch_cdn_manifest(force_refresh=force_refresh)
        if not manifest:
            return None
        for entry in manifest.get("dlc", []) or []:
            if entry.get("id") == dlc_id:
                return entry
        return None

    def _build_static_fallback_url(dlc_item):
        fallback_tag = dlc_item.get("url_version")
        if not fallback_tag:
            ver_tuple = _dlc_version_tuple(config.version)
            fallback_tag = "v" + ".".join(str(x) for x in ver_tuple) if ver_tuple else str(config.version)
        return "{}/{}/{}".format(DLC_REPO_URL, fallback_tag, dlc_item["file"]), fallback_tag

    def resolve_dlc_remote_info(dlc_item, force_refresh=False):
        """
        Определяет актуальный URL и (если доступно) SHA-256 для DLC с учётом config.version:
        1. GitHub Releases API: точный тег <= config.version с нужным файлом, либо ближайший ниже.
        2. CDN-манифест: дополняет SHA-256 при совпадении URL/тега, либо служит резервом при rate limit API.
        3. Статический url_version: аварийный fallback при недоступности обоих источников.
        """
        target_ver_str = str(getattr(config, "version", "") or "")
        cache_key = (dlc_item.get("id"), dlc_item.get("file"), target_ver_str)
        if not force_refresh and cache_key in _dlc_remote_cache["resolved"]:
            return _dlc_remote_cache["resolved"][cache_key]

        asset_file = dlc_item["file"]
        cdn_entry = _get_cdn_dlc_entry(dlc_item.get("id"), force_refresh=force_refresh)
        cdn_url = (cdn_entry or {}).get("download_url")
        cdn_sha256 = ((cdn_entry or {}).get("sha256") or "").strip().lower() or None
        cdn_tag = _extract_tag_from_download_url(cdn_url)

        # 1. Основной источник: GitHub Releases API с поиском версии <= config.version
        releases = _fetch_github_releases(force_refresh=force_refresh)
        selected = _select_release_asset_for_version(releases, asset_file, target_ver_str)
        if selected:
            matched_sha = None
            if cdn_sha256 and (cdn_url == selected["url"] or (cdn_tag and cdn_tag == selected["tag"])):
                matched_sha = cdn_sha256
            info = {
                "url": selected["url"],
                "tag": selected["tag"],
                "sha256": matched_sha,
                "size_bytes": selected["size_bytes"],
                "source": "github_releases",
            }
            _dlc_remote_cache["resolved"][cache_key] = info
            return info

        # 2. Резервный источник: CDN-манифест (не ограничен лимитом GitHub API)
        if cdn_url:
            target_ver = _dlc_version_tuple(target_ver_str)
            cdn_ver = _dlc_version_tuple(cdn_tag)
            if not target_ver or not cdn_ver or cdn_ver <= target_ver:
                info = {
                    "url": cdn_url,
                    "tag": cdn_tag or dlc_item.get("url_version"),
                    "sha256": cdn_sha256,
                    "size_bytes": int((cdn_entry or {}).get("size_mb") or 0) * 1048576,
                    "source": "cdn_manifest",
                }
                _dlc_remote_cache["resolved"][cache_key] = info
                return info

        # 3. Аварийный статический fallback
        fallback_url, fallback_tag = _build_static_fallback_url(dlc_item)
        info = {
            "url": fallback_url,
            "tag": fallback_tag,
            "sha256": None,
            "size_bytes": 0,
            "source": "static_fallback",
        }
        return info

    def get_dlc_url(dlc_item):
        """Возвращает URL для скачивания DLC с учётом текущей версии игры."""
        return resolve_dlc_remote_info(dlc_item)["url"]

    def _compute_file_sha256(file_path):
        digest = hashlib.sha256()
        with open(file_path, "rb") as f:
            while True:
                if dlc_state["should_cancel"]:
                    return None
                chunk = f.read(262144) # 256KB
                if not chunk:
                    break
                digest.update(chunk)
        return digest.hexdigest().lower()

    def _cleanup_partial_zip(zip_path):
        try:
            if zip_path and os.path.exists(zip_path):
                os.remove(zip_path)
        except Exception:
            pass

    def _dlc_thread_worker(dlc_item, zip_path, target_dir):
        global dlc_state

        # Папку для zip
        try:
            os.makedirs(os.path.dirname(zip_path), exist_ok=True)
        except Exception:
            pass

        # Целевая папка
        try:
            os.makedirs(target_dir, exist_ok=True)
        except Exception:
            pass

        attempt = 0
        max_retries = 5
        success = False

        dlc_state["phase"] = "connecting"
        remote_info = resolve_dlc_remote_info(dlc_item, force_refresh=True)
        url = remote_info["url"]
        expected_sha256 = remote_info.get("sha256")
        dlc_state["resolved_tag"] = remote_info.get("tag")
        print("DLC Download Resolved: tag={} source={} url={}".format(
            remote_info.get("tag"), remote_info.get("source"), url
        ))

        while attempt < max_retries and not success and not dlc_state["should_cancel"]:
            attempt += 1
            dlc_state["phase"] = "connecting"
            dlc_state["error_msg"] = None

            try:
                # Таймаут: 5 сек на коннект, 15 на чтение
                headers = {"User-Agent": "RenPy-Game-Client"}
                with requests.get(url, stream=True, headers=headers, timeout=(5, 15)) as response:
                    if response.status_code != 200:
                        raise Exception("HTTP Code: {}".format(response.status_code))

                    total_length = response.headers.get("content-length")

                    if total_length:
                        dlc_state["mb_total"] = int(total_length) / 1048576.0
                    else:
                        dlc_state["mb_total"] = 0.0

                    dlc_state["phase"] = "downloading"

                    downloaded_bytes = 0

                    with open(zip_path, "wb") as f:
                        for chunk in response.iter_content(chunk_size=65536): # 64KB chunk
                            if dlc_state["should_cancel"]:
                                break

                            if chunk:
                                f.write(chunk)
                                downloaded_bytes += len(chunk)

                                # Обновляем прогресс
                                dlc_state["mb_cur"] = downloaded_bytes / 1048576.0
                                if total_length:
                                    dlc_state["progress"] = float(downloaded_bytes) / int(total_length)

                    if dlc_state["should_cancel"]:
                        break

                    # Проверка контрольной суммы, если SHA-256 получен от CDN
                    if expected_sha256:
                        dlc_state["phase"] = "verifying"
                        actual_sha256 = _compute_file_sha256(zip_path)
                        if dlc_state["should_cancel"]:
                            break
                        if actual_sha256 != expected_sha256:
                            _cleanup_partial_zip(zip_path)
                            raise Exception("SHA-256 mismatch (archive corrupted)")

                    success = True

            except Exception as e:
                print("DLC Download Error: " + str(e))
                _cleanup_partial_zip(zip_path)
                if attempt == max_retries:
                    dlc_state["phase"] = "error"
                    dlc_state["error_msg"] = str(e)
                else:
                    dlc_state["phase"] = "waiting"
                    time.sleep(1.5)

        if dlc_state["should_cancel"]:
            _cleanup_partial_zip(zip_path)
            dlc_state["phase"] = "cancelled"
            return

        # Распаковка
        if success and not dlc_state["should_cancel"]:
            try:
                dlc_state["phase"] = "unzipping"
                with zipfile.ZipFile(zip_path, "r") as zip_ref:
                    # Защита от Zip Slip (CWE-22)
                    target_abs = os.path.abspath(target_dir)
                    for member in zip_ref.namelist():
                        dest_path = os.path.abspath(os.path.join(target_dir, member))
                        if os.path.commonpath([target_abs, dest_path]) != target_abs:
                            raise Exception("Небезопасный путь в архиве (Zip Slip): " + member)
                    zip_ref.extractall(target_dir)

                _cleanup_partial_zip(zip_path)

                dlc_state["phase"] = "done"
                dlc_state["is_done"] = True

            except Exception as e:
                _cleanup_partial_zip(zip_path)
                dlc_state["phase"] = "error"
                dlc_state["error_msg"] = "Unzip Error: " + str(e)

    def start_download_dlc(dlc_item):
        global dlc_state

        if IS_WEB:
            return

        # Сброс состояния
        dlc_state["progress"] = 0.0
        dlc_state["mb_cur"] = 0.0
        dlc_state["mb_total"] = 0.0
        dlc_state["phase"] = "init"
        dlc_state["error_msg"] = None
        dlc_state["should_cancel"] = False
        dlc_state["is_done"] = False
        dlc_state["resolved_tag"] = None
        dlc_state["current_item"] = dlc_item

        zip_path = os.path.join(config.gamedir, dlc_item["file"])
        target_dir = os.path.join(config.gamedir, dlc_item["folder"])

        t = threading.Thread(target=_dlc_thread_worker, args=(dlc_item, zip_path, target_dir))
        t.daemon = True
        t.start()

    def cancel_download():
        global dlc_state
        dlc_state["should_cancel"] = True

    def get_dlc_initial_selection(dlc_list, first_run):
        """
        Генерирует словарь {id: True/False} для галочек по умолчанию.
        """
        res = {}
        for item in dlc_list:
            if first_run:
                # При первом запуске / обновлении: отмечаем, если DLC отсутствует или устарело
                res[item["id"]] = (get_dlc_status(item) != "installed")
            else:
                # Если открыли меню вручную: галочки сняты
                res[item["id"]] = False
        return res