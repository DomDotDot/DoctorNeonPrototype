init -999 python:
    import json
    import os
    import re
    import hashlib

    def _dlc_version_tuple(version_str):
        """
        Парсит строку версии ('v0.8.22-early', '0.7.0r', '0.8.22') в кортеж чисел (0, 8, 22).
        """
        if not version_str:
            return ()
        cleaned = str(version_str).strip().lstrip("vV")
        match = re.match(r"^(\d+(?:\.\d+)*)", cleaned)
        if not match:
            return ()
        return tuple(int(part) for part in match.group(1).split("."))

    def generate_dlc_manifest(target_filename="dlc_manifest.json", source_folders=None):
        """
        Сканирует source_folders (относительно game/) и создает target_filename
        в корне папки game/.
        """
        if source_folders is None:
            source_folders = ["audio"] # Дефолт

        manifest = {}
        base_dir = config.gamedir

        files_list = []

        for d in source_folders:
            full_path = os.path.join(base_dir, d)
            if not os.path.exists(full_path):
                print(f"Skipping missing folder: {full_path}")
                continue

            for root, dirs, files in os.walk(full_path):
                # Игнорируем папки с названием Unused (любой регистр)
                dirs[:] = [sub for sub in dirs if sub.lower() != "unused"]

                for file in files:
                    if file.endswith((".rpy", ".rpyc", ".rpym", ".rpymc", ".py", ".pyc")):
                        continue # Пропускаем скрипты
                    if file.endswith(".DS_Store") or file.endswith("thumbs.db"):
                        continue

                    # Получаем относительный путь
                    abs_path = os.path.join(root, file)
                    rel_path = os.path.relpath(abs_path, base_dir).replace("\\", "/")

                    files_list.append(rel_path)

        # Сортируем для детерминированности и читаемости
        files_list.sort()

        manifest["files"] = files_list
        manifest["version"] = config.version

        manifest_path = os.path.join(base_dir, target_filename)
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(manifest, f, indent=4)

        print(f"Manifest Generated: {target_filename} ({len(files_list)} files, version={config.version})")
        return files_list

    def inspect_dlc_manifest(manifest_filename="dlc_manifest.json", min_version=None, required_files=None):
        """
        Проверяет целостность и актуальность DLC по манифесту.
        Возвращает один из статусов:
          - "missing": манифеста нет, он повреждён/пуст, либо не хватает файлов из манифеста;
          - "outdated": файлы старого пакета на месте, но версия ниже min_version
                        или отсутствуют обязательные файлы актуального релиза;
          - "installed": все файлы на месте и пакет актуален.
        """
        manifest_path = os.path.join(config.gamedir, manifest_filename)

        if not os.path.exists(manifest_path):
            return "missing"

        try:
            with open(manifest_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            files = data.get("files", [])
            if not files:
                return "missing" # Пустой манифест — считаем как нет DLC

            for rel_path in files:
                full_path = os.path.join(config.gamedir, rel_path)
                if not os.path.exists(full_path):
                    return "missing" # Хоть одного файла нет — пакет неполный

            # Проверка минимальной версии манифеста
            if min_version:
                local_ver = _dlc_version_tuple(data.get("version", ""))
                min_ver = _dlc_version_tuple(min_version)
                if min_ver and (not local_ver or local_ver < min_ver):
                    return "outdated"

            # Контрольная проверка обязательных ключевых файлов текущей версии
            if required_files:
                for req_rel in required_files:
                    req_full = os.path.join(config.gamedir, req_rel)
                    if not os.path.exists(req_full):
                        return "outdated"

            return "installed"

        except Exception as e:
            print("Manifest Check Error: " + str(e))
            return "missing"

    def verify_dlc_manifest(manifest_filename="dlc_manifest.json", min_version=None, required_files=None):
        """
        Обратная совместимость: возвращает True только если DLC установлено и актуально.
        """
        return inspect_dlc_manifest(
            manifest_filename=manifest_filename,
            min_version=min_version,
            required_files=required_files,
        ) == "installed"
