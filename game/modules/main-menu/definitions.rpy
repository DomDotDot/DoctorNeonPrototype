init offset = -1

# Определения для главного меню.
       
# Переменная, которая будет храниться между прохождениями.
# 0 - стандартное меню
# 1 - первый этап
# 2 - второй этап
# и т.д

default persistent.main_menu_level = 0

default persistent.sensitive_mode = False
default persistent.ai_sensitive_mode = False
default persistent.font_size_large = False
default persistent.main_menu_music_enabled = True
default persistent.disable_gpu_animations = False

  

# --- МУЗЫКА ---
define main_menu_music_default = "audio/music/BGM/NightMare.opus"
define main_menu_music_unlocked_1 = "audio/music/BGM/FearForUnreal.opus"
define main_menu_music_unlocked_2 = "audio/music/BGM/WitheredFlower.opus"
define main_menu_music_unlocked_3 = "audio/music/BGM/Sorrowless.opus"
define main_menu_music_unlocked_4 = "audio/music/BGM/BuzzingGoodbye.opus"

# --- ФОНЫ ---
# background-6.avif (снежный двор) используется только в зимний сезон (level 1..5).
# Вне зимы слот level == 5 безопасно откатывается на background-5.avif.
image main_menu_bg_dynamic = ConditionSwitch(
    "should_use_winter_menu_bg()", "gui/main_menu/background-6.avif",
    "persistent.disable_gpu_animations and persistent.main_menu_level >= 7", "gui/main_menu/background-8.avif",
    "persistent.disable_gpu_animations and persistent.main_menu_level == 6", "gui/main_menu/background-7.avif",
    "persistent.disable_gpu_animations and persistent.main_menu_level == 5", "gui/main_menu/background-5.avif",
    "persistent.disable_gpu_animations and persistent.main_menu_level == 4", "gui/main_menu/background-5.avif",
    "persistent.disable_gpu_animations and persistent.main_menu_level == 3", "gui/main_menu/background-4.avif",
    "persistent.disable_gpu_animations and persistent.main_menu_level == 2", "gui/main_menu/background-3.avif",
    "persistent.disable_gpu_animations and persistent.main_menu_level == 1", "gui/main_menu/background-2.avif",
    "persistent.disable_gpu_animations", "gui/main_menu/background-1.avif",
    "persistent.main_menu_level >= 7", "gui/main_menu/background-8.avif",
    "persistent.main_menu_level == 6", "bg_main_menu_7_animated",
    "persistent.main_menu_level == 5", "gui/main_menu/background-5.avif",
    "persistent.main_menu_level == 4", "gui/main_menu/background-5.avif",
    "persistent.main_menu_level == 3", "gui/main_menu/background-4.avif",
    "persistent.main_menu_level == 2", "gui/main_menu/background-3.avif",
    "persistent.main_menu_level == 1", "gui/main_menu/background-2.avif",
    "True", "bg_main_menu_1_animated"
)

image main_menu_logo = ConditionSwitch(
    "is_newyear_event_active()", "gui/main_menu/logo3_newyear.avif",
    "True", "gui/main_menu/logo3.avif"
)