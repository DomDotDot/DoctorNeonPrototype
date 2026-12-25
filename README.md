<div align="center">

<h1>The Brightest Neon - Semitone Resonance</h1>

<p align="center">
  <img src="source_assets/promo/logos/window_icon600-600.png" alt="Project Logo" width="150">
</p>

<img src="source_assets/promo/promoassets/certified-ai-slop.png" alt="Certified AI Slop" width="480">

<p><strong>A Sci-Fi Mystery Kinetic Novel powered by Ren'Py</strong></p>

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-blue.svg)](https://github.com/DomDotDot/DoctorNeonPrototype/releases)
[![RenPy](https://img.shields.io/badge/Ren'Py-8.5.x-faa61a?style=flat-square&logo=renpy)](https://www.renpy.org/)
[![GitHub Release](https://img.shields.io/github/v/release/DomDotDot/DoctorNeonPrototype?style=flat-square&color=41b883)](https://github.com/DomDotDot/DoctorNeonPrototype/releases/latest)

<!-- BADGES -->
<!-- STATS_BADGES:START -->
![Words](https://img.shields.io/badge/Words-138.5k-blue?style=flat-square&logo=gitbook&logoColor=white)
![Lines](https://img.shields.io/badge/Lines-6%20225-4c1?style=flat-square)
![Chapters](https://img.shields.io/badge/Chapters-11%20-8a2be2?style=flat-square)
![Dialogue](https://img.shields.io/badge/Dialogue-33%25-informational?style=flat-square)
<!-- STATS_BADGES:END -->
<br>

![BannerVolume1](source_assets/promo/promoassets/BNSR-Poster-vol1.jpg)

![BannerVolume2](source_assets/promo/promoassets/BNSR-Poster-vol2.png)

[![en](https://img.shields.io/badge/lang-en-red.svg)](https://github.com/DomDotDot/DoctorNeonPrototype/blob/main/README.md)
[![ru](https://img.shields.io/badge/lang-ru-blue.svg)](https://github.com/DomDotDot/DoctorNeonPrototype/blob/main/README.ru.md)

</div>

---

## About the Project

**The Brightest Neon - Semitone Resonance** is a story-rich, atmosphere-heavy sci-fi kinetic visual novel. The game features deep narrative branching, a distinct futuristic neon noir aesthetic, rich audio design, and custom GLSL shader visual effects.

---

## Repository Structure

```text
.
├── game/                   # CORE GAME ASSETS & CODE
│   ├── audio/                # In-game music and sound effects (SFX)
│   ├── devtools/             # Developer debug utilities and cheats
│   ├── fonts/                # Custom typography and font subsets
│   ├── game-scripts/         # Story dialogue scripts (.rpy) organized by chapters & flashbacks
│   ├── gui/                  # Ren'Py GUI themes, frames, and widgets
│   ├── images/               # In-game sprites, backgrounds (BG), and event CGs
│   ├── libs/                 # Third-party Python libraries & helper modules
│   ├── modules/              # Modular subsystems (audio, gallery, glossary, save/load, shaders)
│   ├── tl/                   # Official translations (Russian, English)
│   ├── launch.rpy            # Initialization workflow & boot sequence
│   ├── script.rpy            # Script entry point
│   ├── options.rpy           # Build configuration, window title, and archive rules
│   └── screens.rpy           # UI screen definitions
│
├── mods/                   # NATIVE COMMUNITY MODS DIRECTORY
│   ├── mod_example_cyberpunk/# Reference modular mod demonstrating Mod API
│   ├── mod_toki_pona/        # Community translation pack example
│   └── <your_mod>/           # Place community mods and language packs here
│
├── source_assets/          # RAW SOURCE ASSETS (TRACKED VIA GIT LFS)
│   ├── audio/                # Uncompressed/raw soundtracks and stems
│   ├── images/               # Master character art, layered cutouts, PSD/PDN sketches
│   └── promo/                # High-res posters, banners, and store media
│                             # (Excluded from production game builds automatically)
│
├── tools/                  # DEVELOPER TOOLS & AUTOMATION
│   ├── script_stats_linter.py # Dialogue & word counter / README updater
│   └── install_git_hook.py    # Pre-commit hook installer
│
├── .gitattributes          # Git LFS filter rules for binary source assets
├── .gitignore              # Ignored build caches, saves, and binaries
└── README.md               # English project documentation
```

---

## Getting Started (For Developers)

### Prerequisites

1. **[Ren'Py SDK](https://www.renpy.org/latest/)**: Version **8.2+** (8.5.x recommended).
2. **[Git](https://git-scm.com/)** and **[Git LFS](https://git-lfs.com/)**: Required for pulling large source artwork and audio.
3. **[Python 3.10+](https://www.python.org/)**: For running developer tools and linters.

### Setup Steps

1. **Clone the repository and pull LFS objects:**
   ```bash
   git clone https://github.com/DomDotDot/DoctorNeonPrototype.git
   cd DoctorNeonPrototype
   git lfs install
   git lfs pull
   ```
2. **Install pre-commit hook (recommended):**
   ```bash
   python tools/install_git_hook.py
   ```
   *This hook automatically recalculates script word counts, badge metrics, and dialogue tables in `README.md` and `README.ru.md` before each commit.*
3. **Configure Git Rebase (prevents merge clutter across multiple machines):**
   ```bash
   git config pull.rebase true
   git config rebase.autoStash true
   ```
4. **Launch with Ren'Py:**
   * Open the **Ren'Py Launcher**.
   * In **Preferences** -> **Projects Directory**, select the directory containing this repo.
   * Refresh the list, select **DoctorNeonPrototype**, and click **Launch Project**.

---

## Native Modding System & Community Content

The game features a **full built-in native mod loader and manager**. You do **not** need to decompile files, extract `.rpa` archives, or touch core source files to create or install mods.

### For Players: Installing & Managing Mods

1. In the game's **Main Menu** or **Settings**, open **"Community Content & Mods"** (`Коммьюнити Контент и Моды`).
2. Toggle the master switch to **🟢 ENABLED** (accepting the community content notice).
3. Click **"Open Mods Folder"** to open your local `mods/` directory, and paste any downloaded mod folder there.
4. From the in-game Mod Manager, you can:
   * **Toggle mods on/off** individually without restarting the game.
   * **Adjust load priorities** for mods that override similar assets.
   * **Filter and search** mods by category (*Translation*, *Asset Replacement*, *Script*, *Modular*).
   * **Configure custom mod settings** via in-game sliders, toggles, and selectors.

---

### For Mod Creators: Creating a Mod

Every mod is an isolated folder located in the root `mods/` directory:
```text
mods/
└── my_cool_mod/
    ├── mod.json            # Required: Mod manifest metadata
    ├── icon.png            # Optional: 128x128 preview icon
    ├── settings.json       # Optional: Custom in-game settings schema
    └── my_script.rpy       # Custom Ren'Py code, screens, or hooks
```

#### 1. The Mod Manifest (`mod.json`)
Create a `mod.json` inside your mod directory:

```json
{
  "id": "my_cool_mod",
  "name": "My Neon Overhaul",
  "version": "1.0.0",
  "author": "YourName",
  "type": "modular",
  "description": "Adds custom shaders, dialogue scenes, and a HUD overlay.",
  "target_version": "0.8.x",
  "priority": 10,
  "icon": "icon.png",
  "has_settings": true,
  "settings_file": "settings.json"
}
```

#### Supported Mod Types (`type`)
* **`modular`**: Full-fledged code mods injecting custom Python logic, shaders, screens, and audio.
* **`translation`**: Community language translations. Automatically mounted into Ren'Py's translation search paths.
* **`asset_replacement`**: Overrides existing sprites, backgrounds, GUI textures, or music seamlessly without modifying core files.
* **`script`**: Adds new story branches, side-stories, or bonus chapters.

#### 2. Mod API: Hooks & Screen Overlays
The engine provides clean APIs for hooking into core gameplay without causing code conflicts:

```python
init python:
    # 1. Register an event hook
    def on_game_pulse(*args, **kwargs):
        print("Mod hook received game pulse event!")
    register_mod_hook("game_pulse", on_game_pulse)

    # 2. Register an overlay screen (category: "main_menu", "ingame", or "all")
    register_mod_overlay("my_custom_hud_screen", mod_id="my_cool_mod", category="ingame", order=10)

    # 3. Read interactive mod settings configured by the player
    custom_volume = get_mod_setting("my_cool_mod", "neon_intensity", default=100)
```

#### 3. Interactive Settings (`settings.json`)
If `"has_settings": true`, the Mod Manager dynamically builds an in-game options menu for your mod:
```json
{
  "neon_intensity": {
    "type": "slider",
    "title": "Neon Glow Intensity",
    "default": 80,
    "min": 0,
    "max": 100,
    "step": 5
  },
  "enable_cyber_sfx": {
    "type": "toggle",
    "title": "Enable Cybernetic Audio Filter",
    "default": true
  }
}
```

> **Reference Example:** Check out [`mods/mod_example_cyberpunk/`](mods/mod_example_cyberpunk/) for a complete working implementation of scripts, hooks, overlays, and custom settings.

---

## Contributing & Pull Requests

Contributions and fan improvements are always welcome!

1. **Fork** the repository and clone your fork.
2. Create a feature branch: `git checkout -b feature/awesome-feature`.
3. Keep changes focused and test thoroughly in Ren'Py.
4. Run the stats linter if story scripts were edited:
   ```bash
   python tools/script_stats_linter.py
   ```
5. Commit and open a **Pull Request** against the **`dev`** branch.

---

## Building Distributions

To package a standalone release for players (Windows, Linux, macOS):
1. Open the project in the **Ren'Py Launcher**.
2. Click **"Build Distributions"**.
3. Select your desired formats (e.g. PC: Windows + Linux, Mac).
4. Build rules in `game/options.rpy` ensure `source_assets/`, Git metadata, and developer scratch files are automatically stripped from release archives.

---


<!-- SCRIPT_STATS:START -->
## Story & Script Statistics

### General Metrics

| Metric | Value | Ratio |
| :--- | :---: | :--- |
| **Total Words** | **138 471** | `100%` |
| **Total Script Lines** | **6 225** | `100%` |
| Narration / Description | 92 533 words / 3 288 lines | `66.8%` ███████░░░ |
| Spoken Dialogue (Characters) | 45 938 words / 2 937 lines | `33.2%` ███░░░░░░░ |
| Unique Speakers | 105 | — |
| Script Files (.rpy) | 160 | — |

### Chapter Breakdown

| Chapter | Files | Lines | Words | Dialogue Share |
| :--- | :---: | :---: | :---: | :--- |
| **Chapter 1: The Blue Sheep** | 12 | 419 | 9 733 | `32.7%` ███░░░░░ |
| **Chapter 2: In Search of A Friend** | 8 | 98 | 3 035 | `14.7%` █░░░░░░░ |
| **Chapter 3: Escapism** | 18 | 368 | 7 796 | `33.9%` ███░░░░░ |
| **Chapter 4.0: Ark Aground** | 6 | 323 | 7 655 | `49.2%` ████░░░░ |
| **Chapter 4.5: From Exile to Constellation** | 23 | 1 213 | 32 557 | `36.5%` ███░░░░░ |
| **Chapter 5: An Offer You Can’t Refuse** | 38 | 1 063 | 18 854 | `36.9%` ███░░░░░ |
| **Chapter 6: First row. Fifth seat.** | 7 | 349 | 7 750 | `30.6%` ██░░░░░░ |
| **Chapter 7: Fog of War** | 6 | 310 | 6 675 | `32.5%` ███░░░░░ |
| **Chapter 8: School Days...?** | 22 | 1 508 | 28 023 | `30.7%` ██░░░░░░ |
| **Chapter 9: Resonating Dissonance** | 7 | 188 | 4 421 | `24.4%` ██░░░░░░ |
| **Flashbacks & Memory Fragments** | 13 | 386 | 11 972 | `23.6%` ██░░░░░░ |
| **TOTAL** | **160** | **6 225** | **138 471** | `33.2%` |

### Character Dialogue Distribution

| Character | Lines | Words | Word Share (of dialogue) |
| :--- | :---: | :---: | :--- |
| **Neon** | 1 244 | 16 392 | `35.7%` ███░░░░░ |
| **Argon** | 192 | 3 926 | `8.5%` █░░░░░░░ |
| **Seraphina** | 175 | 3 576 | `7.8%` █░░░░░░░ |
| **Oganesson (Guardian)** | 138 | 2 343 | `5.1%` ░░░░░░░░ |
| **Lily** | 141 | 2 122 | `4.6%` ░░░░░░░░ |
| **Meryl Kendrick** | 74 | 1 705 | `3.7%` ░░░░░░░░ |
| **Celeste** | 112 | 1 680 | `3.7%` ░░░░░░░░ |
| **Alex** | 91 | 1 560 | `3.4%` ░░░░░░░░ |
| **Sibyl** | 39 | 1 167 | `2.5%` ░░░░░░░░ |
| **Marcus** | 47 | 822 | `1.8%` ░░░░░░░░ |
| **Nari** | 56 | 749 | `1.6%` ░░░░░░░░ |
| **Ayame** | 11 | 627 | `1.4%` ░░░░░░░░ |
| **Xenon** | 21 | 580 | `1.3%` ░░░░░░░░ |
| **Akane (Mother)** | 36 | 579 | `1.3%` ░░░░░░░░ |
| **Sophie** | 41 | 538 | `1.2%` ░░░░░░░░ |
| **Teacher Akari** | 18 | 315 | `0.7%` ░░░░░░░░ |
| **Anna** | 16 | 211 | `0.5%` ░░░░░░░░ |
| **Helium** | 1 | 1 | `0.0%` ░░░░░░░░ |

<details>
<summary><b>Additional and episodic characters (87)</b></summary>

| Character | Lines | Words | Word Share |
| :--- | :---: | :---: | :--- |
| **???** | 47 | 663 | `1.4%` ░░░░░░░░ |
| **Young Oganesson** | 24 | 571 | `1.2%` ░░░░░░░░ |
| **Priest** | 22 | 447 | `1.0%` ░░░░░░░░ |
| **Hans** | 14 | 323 | `0.7%` ░░░░░░░░ |
| **Guts** | 14 | 296 | `0.6%` ░░░░░░░░ |
| **Young Alex** | 18 | 245 | `0.5%` ░░░░░░░░ |
| **Entity / Illusion** | 10 | 225 | `0.5%` ░░░░░░░░ |
| **Mr. Baumann (CEO)** | 11 | 219 | `0.5%` ░░░░░░░░ |
| **Student 1 (Amy)** | 8 | 219 | `0.5%` ░░░░░░░░ |
| **Garden Staff** | 18 | 215 | `0.5%` ░░░░░░░░ |
| **Student 2 (Carol)** | 18 | 212 | `0.5%` ░░░░░░░░ |
| **Boss** | 8 | 191 | `0.4%` ░░░░░░░░ |
| **Carol** | 11 | 188 | `0.4%` ░░░░░░░░ |
| **News Anchor** | 3 | 158 | `0.3%` ░░░░░░░░ |
| **Oda** | 9 | 157 | `0.3%` ░░░░░░░░ |
| **Amy** | 11 | 155 | `0.3%` ░░░░░░░░ |
| **Alex's Mom** | 9 | 129 | `0.3%` ░░░░░░░░ |
| **P.E. Teacher** | 14 | 123 | `0.3%` ░░░░░░░░ |
| **Father** | 8 | 114 | `0.2%` ░░░░░░░░ |
| **ABSU / FCS** | 7 | 104 | `0.2%` ░░░░░░░░ |
| **Old Man** | 11 | 102 | `0.2%` ░░░░░░░░ |
| **Bandit 1** | 5 | 97 | `0.2%` ░░░░░░░░ |
| **Bartender** | 4 | 91 | `0.2%` ░░░░░░░░ |
| **Часовой** | 14 | 90 | `0.2%` ░░░░░░░░ |
| **Consultant** | 6 | 83 | `0.2%` ░░░░░░░░ |
| **Dr. Grubenmann (CRO)** | 3 | 82 | `0.2%` ░░░░░░░░ |
| **Headteacher** | 3 | 73 | `0.2%` ░░░░░░░░ |
| **Young Hoshiko** | 7 | 69 | `0.2%` ░░░░░░░░ |
| **Kai Ito** | 4 | 66 | `0.1%` ░░░░░░░░ |
| **Bartender Staff** | 4 | 63 | `0.1%` ░░░░░░░░ |
| **Automaton** | 9 | 61 | `0.1%` ░░░░░░░░ |
| **Waitress** | 5 | 61 | `0.1%` ░░░░░░░░ |
| **Bandit 2** | 3 | 60 | `0.1%` ░░░░░░░░ |
| **Concierge** | 5 | 58 | `0.1%` ░░░░░░░░ |
| **Mika Kitamura** | 4 | 58 | `0.1%` ░░░░░░░░ |
| **Unknown** | 4 | 51 | `0.1%` ░░░░░░░░ |
| **Rico** | 6 | 47 | `0.1%` ░░░░░░░░ |
| **Worker 1** | 2 | 45 | `0.1%` ░░░░░░░░ |
| **Academy Director** | 2 | 43 | `0.1%` ░░░░░░░░ |
| **Woman** | 5 | 41 | `0.1%` ░░░░░░░░ |
| **Security Captain** | 3 | 33 | `0.1%` ░░░░░░░░ |
| **Ishikawa-sensei** | 2 | 32 | `0.1%` ░░░░░░░░ |
| **Мать** | 1 | 32 | `0.1%` ░░░░░░░░ |
| **Fan 1** | 4 | 30 | `0.1%` ░░░░░░░░ |
| **Student A** | 2 | 30 | `0.1%` ░░░░░░░░ |
| **Fan 2** | 3 | 29 | `0.1%` ░░░░░░░░ |
| **Fan 3** | 3 | 29 | `0.1%` ░░░░░░░░ |
| **Girl (Neon)** | 5 | 26 | `0.1%` ░░░░░░░░ |
| **Отец** | 1 | 25 | `0.1%` ░░░░░░░░ |
| **Concierge (Female)** | 3 | 24 | `0.1%` ░░░░░░░░ |
| **Student C** | 1 | 24 | `0.1%` ░░░░░░░░ |
| **Рико** | 1 | 24 | `0.1%` ░░░░░░░░ |
| **Guard** | 4 | 23 | `0.1%` ░░░░░░░░ |
| **Worker 2** | 2 | 22 | `0.0%` ░░░░░░░░ |
| **Control Officer** | 4 | 21 | `0.0%` ░░░░░░░░ |
| **CEO's Voice** | 1 | 21 | `0.0%` ░░░░░░░░ |
| **Medrobot** | 3 | 20 | `0.0%` ░░░░░░░░ |
| **Подвыпивший техник** | 2 | 20 | `0.0%` ░░░░░░░░ |
| **Voice** | 4 | 19 | `0.0%` ░░░░░░░░ |
| **Unknown Female** | 6 | 18 | `0.0%` ░░░░░░░░ |
| **Security Officer** | 2 | 17 | `0.0%` ░░░░░░░░ |
| **Student B** | 1 | 17 | `0.0%` ░░░░░░░░ |
| **Mercenary Commander** | 3 | 16 | `0.0%` ░░░░░░░░ |
| **Fan 4** | 2 | 16 | `0.0%` ░░░░░░░░ |
| **Shareholder 2's Voice** | 1 | 16 | `0.0%` ░░░░░░░░ |
| **Commander** | 2 | 15 | `0.0%` ░░░░░░░░ |
| **Vendor** | 1 | 14 | `0.0%` ░░░░░░░░ |
| **Student 1** | 1 | 13 | `0.0%` ░░░░░░░░ |
| **Student 1 (Girl)** | 1 | 13 | `0.0%` ░░░░░░░░ |
| **Гонец** | 1 | 13 | `0.0%` ░░░░░░░░ |
| **Passenger** | 1 | 11 | `0.0%` ░░░░░░░░ |
| **Security Commander** | 1 | 9 | `0.0%` ░░░░░░░░ |
| **Shareholder 1's Voice** | 1 | 9 | `0.0%` ░░░░░░░░ |
| **Clara** | 5 | 8 | `0.0%` ░░░░░░░░ |
| **Fan 5** | 1 | 8 | `0.0%` ░░░░░░░░ |
| **Shareholder 1** | 1 | 8 | `0.0%` ░░░░░░░░ |
| **Парень** | 1 | 8 | `0.0%` ░░░░░░░░ |
| **Boy** | 2 | 7 | `0.0%` ░░░░░░░░ |
| **Guard's Voice** | 1 | 6 | `0.0%` ░░░░░░░░ |
| **Bodyguard** | 2 | 5 | `0.0%` ░░░░░░░░ |
| **Passerby** | 1 | 5 | `0.0%` ░░░░░░░░ |
| **Students** | 1 | 4 | `0.0%` ░░░░░░░░ |
| **Courier** | 1 | 3 | `0.0%` ░░░░░░░░ |
| **Desk Neighbor** | 1 | 3 | `0.0%` ░░░░░░░░ |
| **or** | 2 | 2 | `0.0%` ░░░░░░░░ |
| **Absolute Silence** | 1 | 1 | `0.0%` ░░░░░░░░ |
| **dt** | 1 | 1 | `0.0%` ░░░░░░░░ |

</details>

<!-- SCRIPT_STATS:END -->

## License & Rights

This project uses a hybrid license to encourage learning and modding while protecting proprietary content.

*   **Source Code** (Logic, Mechanics, GUI) is licensed under **MIT**.
    *   *You are free to use the code in your own projects, even commercial ones.*
*   **Story & Assets** (Script, Graphics, Music, Characters) are licensed under **CC BY-NC-SA 4.0**.
    *   *You are free to create mods, translations, and fan art.*
    *   ***Commercial use is prohibited.** You cannot sell the game or its assets.*

See [LICENSE](LICENSE) for the full text.
