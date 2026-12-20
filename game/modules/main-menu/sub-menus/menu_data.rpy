init python:
    # Функция полного сброса сюжетного прогресса
    def hard_reset_progress():
        persistent.main_menu_level = 0
        
        # Сброс открытых глав
        # (Лучше пройтись циклом, если у тебя их много, или перечислить вручную)
        persistent.chapter_0_unlocked = True
        persistent.prologue_completed = False
        persistent.chapter_2_unlocked = False
        persistent.chapter_3_unlocked = False
        persistent.chapter_4_unlocked = False
        persistent.chapter_4_5a_unlocked = False
        persistent.chapter_4_5b_unlocked = False
        persistent.chapter_5_unlocked = False
        persistent.chapter_6_unlocked = False
        persistent.chapter_7_unlocked = False
        persistent.chapter_8_unlocked = False
        persistent.chapter_9_unlocked = False

        persistent.flashback_zurich_1_unlocked = False
        persistent.flashback_zurich_2_unlocked = False

        persistent.flashback_krypton_1_unlocked = False
        persistent.flashback_krypton_2_unlocked = False
        persistent.flashback_krypton_3_unlocked = False

        persistent.flashback_oganesson_1_unlocked = False

        persistent.flashback_dream_1_unlocked = False
        persistent.flashback_dream_2_unlocked = False
        persistent.flashback_dream_3_unlocked = False
        persistent.flashback_dream_4_unlocked = False
        persistent.flashback_dream_5_unlocked = False
        persistent.flashback_dream_6_unlocked = False

        persistent.prestory_nari_unlocked = False
        persistent.prestory_kai_unlocked = False
        persistent.prestory_lily_unlocked = False
        persistent.prestory_penthouse_unlocked = False
        persistent.prestory_seraphina_unlocked = False
        persistent.prestory_ayame_unlocked = False

        persistent.cutcene_vol_1_end_unlocked = False
        persistent.first_game_warning_seen = False
        persistent.end_unlocked = False
        persistent.game_finished = False
        persistent.cursor_shattered = False
        try:
            update_window_icon()
        except Exception:
            pass
        
        # Сброс галереи
        if hasattr(persistent, "_seen_images"):
            persistent._seen_images.clear()
            
        # Очистка списка виденного аудио
        if hasattr(persistent, "_seen_audio"):
            persistent._seen_audio.clear()
            
        # Очистка списка "когда-либо виденного" (для пропуска текста)
        if hasattr(persistent, "_seen_ever"):
            persistent._seen_ever.clear()
        
        # Сброс достижений
        try:
            reset_all_achievements()
        except:
            pass

        renpy.save_persistent()
        
        renpy.notify(_("Сюжетный прогресс сброшен."))
        renpy.restart_interaction()

    # Функция удаления всех сохранений
    def delete_all_saves():
        try:
            all_saves = renpy.list_saved_games(fast=True)
            for save_item in all_saves:
                renpy.unlink_save(save_item[0])
        except:
            pass

        # Список папок для зачистки
        folders_to_clean = []

        # А) Папка AppData (Основная для релиза)
        if config.savedir:
            folders_to_clean.append(config.savedir)

            sync_path = os.path.join(config.savedir, "sync")
            if os.path.exists(sync_path):
                folders_to_clean.append(sync_path)

        # Б) Папка game/saves (Локальная для разработки)
        if config.gamedir:
            local_saves_path = os.path.join(config.gamedir, "saves")
            if os.path.exists(local_saves_path):
                folders_to_clean.append(local_saves_path)

        # Удаление
        for folder in folders_to_clean:
            try:
                if not os.path.exists(folder):
                    continue
                    
                file_list = os.listdir(folder)
                
                for filename in file_list:
                    file_path = os.path.join(folder, filename)
                    
                    if "persistent" in filename:
                        continue
                    
                    if filename.endswith(".save") or filename.endswith(".png") or filename.endswith(".extra"):
                        try:
                            os.remove(file_path)
                        except Exception as e:
                            print("Не удалось удалить: " + str(filename))
                            
            except Exception as e:
                print("Ошибка доступа к папке " + folder + ": " + str(e))

            

        # Полный сброс кеша
        renpy.loadsave.save_cache = {} 
        
        renpy.notify(_("Все сохранения безвозвратно удалены."))
        renpy.restart_interaction()

    # Чит-код: Открыть всё.
    def unlock_everything():
        persistent.main_menu_level = 4
        persistent.prologue_completed = True
        persistent.chapter_0_unlocked = True
        persistent.chapter_1_unlocked = True
        persistent.chapter_2_unlocked = True
        persistent.chapter_3_unlocked = True
        persistent.chapter_4_unlocked = True
        persistent.chapter_4_5a_unlocked = True
        persistent.chapter_4_5b_unlocked = True
        persistent.chapter_5_unlocked = True
        persistent.chapter_6_unlocked = True
        persistent.chapter_7_unlocked = True
        persistent.chapter_8_unlocked = True
        persistent.chapter_9_unlocked = True
        
        persistent.unlock_gallery = True

        persistent.flashback_zurich_1_unlocked = True
        persistent.flashback_zurich_2_unlocked = True

        persistent.flashback_krypton_1_unlocked = True
        persistent.flashback_krypton_2_unlocked = True
        persistent.flashback_krypton_3_unlocked = True

        persistent.flashback_oganesson_1_unlocked = True

        persistent.flashback_dream_1_unlocked = True
        persistent.flashback_dream_2_unlocked = True
        persistent.flashback_dream_3_unlocked = True
        persistent.flashback_dream_4_unlocked = True
        persistent.flashback_dream_5_unlocked = True
        persistent.flashback_dream_6_unlocked = True

        persistent.prestory_nari_unlocked = True
        persistent.prestory_kai_unlocked = True
        persistent.prestory_lily_unlocked = True
        persistent.prestory_penthouse_unlocked = True
        persistent.prestory_seraphina_unlocked = True
        persistent.prestory_ayame_unlocked = True

        persistent.cutcene_vol_1_end_unlocked = True

        unlock_all_chars_full()
        
        try:
            unlock_all_achievements()
        except:
            pass

        renpy.notify(_("Весь контент разблокирован."))
        renpy.restart_interaction()
        


    # Сброс настроек (Preferences)
    def reset_preferences_to_default():
        # Сброс громкости
        renpy.music.set_volume(1, channel='main')
        renpy.music.set_volume(0.5, channel='main')
        renpy.music.set_volume(0.5, channel='music')
        renpy.music.set_volume(0.5, channel='sfx')
        renpy.music.set_volume(0.5, channel='voice')
        renpy.music.set_volume(0.5, channel='ambient')
        
        # Сбрас текстовых настройек
        preferences.text_cps = 25    # Скорость текста (0-100 или больше)
        preferences.afm_time = 15    # Время авточтения
    
        preferences.fullscreen = False 
        
        # Сбрас пропускка
        preferences.skip_unseen = False
        preferences.skip_after_choices = False
        
        renpy.notify(_("Настройки восстановлены по умолчанию."))
        renpy.restart_interaction()

screen data_settings_screen():
    tag menu
    use settings_menu(current_tab="data")
