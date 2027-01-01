init python:
    import hashlib
    import zipfile
    import os
    import threading

    def _dlc_builder_sha256(path):
        digest = hashlib.sha256()
        with open(path, "rb") as fh:
            while True:
                chunk = fh.read(262144)
                if not chunk:
                    break
                digest.update(chunk)
        return digest.hexdigest()

    def _build_dlc_worker():
        base_dir = config.basedir
        game_dir = config.gamedir

        print("\n--- НАЧАЛО СБОРКИ DLC (v{}) ---".format(config.version))

        catalog = getattr(store, "dlc_catalog", [])
        if not catalog:
            print("!! ОШИБКА: dlc_catalog не найден или пуст.")
            renpy.notify(_("Ошибка: dlc_catalog пуст!"))
            return

        has_errors = False
        built_count = 0
        last_summary = None

        for item in catalog:
            if "build_sources" not in item:
                continue

            dlc_id = item["id"]
            zip_name = item["file"]
            sources = item["build_sources"]
            manifest_name = item.get("manifest", "dlc_manifest.json")

            print(f"\n[Обработка DLC: {dlc_id}]")

            try:
                # 1. Генерируем манифест с актуальной config.version
                print(f" -> Генерация манифеста: {manifest_name} (version={config.version})")
                file_list = generate_dlc_manifest(target_filename=manifest_name, source_folders=sources)

                # 2. Создаем архив
                zip_filename = os.path.join(base_dir, zip_name)
                print(f" -> Архивация в: {zip_filename}")

                with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    manifest_path = os.path.join(game_dir, manifest_name)
                    if os.path.exists(manifest_path):
                        zipf.write(manifest_path, manifest_name)
                    else:
                        print("!! ВНИМАНИЕ: Манифест не найден после генерации!")

                    for rel_path in file_list:
                        full_path = os.path.join(game_dir, rel_path)
                        if not os.path.exists(full_path):
                            print(f"!! Пропуск (не найден): {rel_path}")
                            continue
                        zipf.write(full_path, rel_path)

                size_bytes = os.path.getsize(zip_filename)
                size_mib = size_bytes / 1048576.0
                size_mb_int = (size_bytes + 524288) // 1048576
                sha256_hex = _dlc_builder_sha256(zip_filename)

                print(f" -> Готово: {zip_name}")
                print(f"    Версия манифеста: {config.version}")
                print(f"    Файлов в пакете:  {len(file_list)}")
                print(f"    Размер архива:    {size_bytes} байт ({size_mib:.2f} МиБ -> size_mb={size_mb_int})")
                print(f"    SHA-256:          {sha256_hex}")

                last_summary = f"{zip_name} (v{config.version}, {size_mb_int} МБ, {len(file_list)} файлов)"
                built_count += 1

            except Exception as e:
                has_errors = True
                print(f"!! ОШИБКА при сборке {zip_name}: {e}")

        print("\n--- СБОРКА ЗАВЕРШЕНА ---")
        if has_errors:
            renpy.notify(_("Сборка DLC завершена с ошибками! См. консоль."))
        elif built_count > 0:
            if built_count == 1 and last_summary:
                renpy.notify(f"DLC собран: {last_summary}")
            else:
                renpy.notify(_("DLC Архивы успешно обновлены!"))
        else:
            renpy.notify(_("Нет пакетов DLC для сборки."))

    def build_all_dlc_packages():
        """
        Создает ZIP архивы для DLC из папок игры в фоновом потоке.
        Архивы будут лежать в корне проекта (рядом с папкой game).
        """
        renpy.notify(_("Сборка DLC запущена в фоновом режиме..."))
        thread = threading.Thread(target=_build_dlc_worker, daemon=True)
        thread.start()

# Кнопка для вызова (добавь в screens.rpy в developer menu или просто временный экран)
screen dlc_builder_tool():
    frame:
        xalign 0.95 yalign 0.05
        textbutton "СОЗДАТЬ DLC АРХИВЫ" action Function(build_all_dlc_packages) text_size 20 style "button"