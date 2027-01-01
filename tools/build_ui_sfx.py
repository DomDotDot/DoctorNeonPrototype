#!/usr/bin/env python3
"""
UI/UX SFX Pipeline & Audition Generator for The Brightest Neon - Semitone Resonance.

Usage:
  python tools/build_ui_sfx.py --audition [--audition-out path/to/ui_sfx_audition.html]
      Generates a self-contained offline HTML audition soundboard with Web Audio API
      live Semitone Sweep, polyphony, slider pitch ticks, and A/B/C/D comparison.

  python tools/build_ui_sfx.py --apply-selection "mahjong=C,bloom_nav=A,bloom_confirm=B,ui_click=B,controls=C,atmosphere=B"
      Updates source_assets/audio/ui_sfx/manifest.json with the chosen candidates and
      rebuilds game/gui/sfx/ Opus bank.

  python tools/build_ui_sfx.py
      Builds game/gui/sfx/ Opus variants and sfx_bank.json from manifest.json.

  python tools/build_ui_sfx.py --check
      Validates manifest, generated .opus bank, and absence of orphaned runtime files.
"""

from __future__ import annotations

import argparse
import base64
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parent.parent
SOURCE_DIR = PROJECT_ROOT / "source_assets" / "audio" / "ui_sfx"
CANDIDATES_JSON = SOURCE_DIR / "candidates.json"
MANIFEST_JSON = SOURCE_DIR / "manifest.json"
OUTPUT_DIR = PROJECT_ROOT / "game" / "gui" / "sfx"
BANK_JSON = OUTPUT_DIR / "sfx_bank.json"


def check_ffmpeg() -> None:
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        raise RuntimeError(
            "ffmpeg and ffprobe must be installed and available in PATH."
        )


def probe_duration(path: Path) -> float:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "default=noprint_wrappers=1:nokey=1",
        str(path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    try:
        return float(res.stdout.strip())
    except ValueError:
        return 0.0


def detect_max_volume_db(path: Path, pre_filter: str | None = None) -> float:
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path)]
    af = "volumedetect" if not pre_filter else f"{pre_filter},volumedetect"
    cmd += ["-af", af, "-f", "null", "-"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    m = re.search(r"max_volume:\s*([-\d.]+)\s*dB", res.stderr)
    if m:
        return float(m.group(1))
    return -1.5


def build_pre_filter(trim_silence: bool, eq: str | None) -> str:
    parts: list[str] = []
    if trim_silence:
        parts.append(
            "silenceremove=start_periods=1:start_duration=0:start_threshold=-46dB"
        )
    if eq:
        parts.append(eq)
    return ",".join(parts)


def render_audio(
    src: Path,
    dst: Path | None,
    *,
    semitones: float = 0.0,
    sample_rate: int = 48000,
    target_peak_db: float = -1.5,
    trim_silence: bool = True,
    max_duration: float | None = None,
    eq: str | None = None,
    codec: str = "libopus",
    bitrate: str = "80k",
    out_format: str | None = None,
) -> bytes:
    """Process one audio file via ffmpeg; returns bytes if dst is None."""
    pre_filter = build_pre_filter(trim_silence, eq)
    max_db = detect_max_volume_db(src, pre_filter=pre_filter or None)
    gain_db = max(-18.0, min(18.0, target_peak_db - max_db))

    filters: list[str] = []
    if pre_filter:
        filters.append(pre_filter)

    # Normalize peak level cleanly before resampling
    filters.append(f"volume={gain_db:.2f}dB")

    # Resample to base rate, then shift pitch via asetrate + aresample
    filters.append(f"aresample={sample_rate}")
    if abs(semitones) > 1e-4:
        factor = math.pow(2.0, semitones / 12.0)
        shifted_rate = max(8000, int(round(sample_rate * factor)))
        filters.append(f"asetrate={shifted_rate}")
        filters.append(f"aresample={sample_rate}")

    # Tiny 1.5ms fade-in prevents DC click without softening crisp transients
    filters.append("afade=t=in:st=0:d=0.0015")

    if max_duration is not None and max_duration > 0.03:
        fade_len = min(0.035, max_duration * 0.22)
        fade_start = max(0.005, max_duration - fade_len)
        filters.append(f"atrim=0:{max_duration:.4f}")
        filters.append(f"afade=t=out:st={fade_start:.4f}:d={fade_len:.4f}")

    # Final safety limiter so resampled transients never clip above 0 dBFS
    filters.append("alimiter=limit=0.95:attack=1:release=25")

    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-i",
        str(src),
        "-af",
        ",".join(filters),
        "-ar",
        str(sample_rate),
        "-c:a",
        codec,
        "-b:a",
        bitrate,
    ]
    if codec == "libopus":
        cmd += ["-vbr", "on", "-application", "audio"]

    if dst is not None:
        dst.parent.mkdir(parents=True, exist_ok=True)
        cmd.append(str(dst))
        subprocess.run(cmd, check=True)
        return b""
    else:
        fmt = out_format or ("mp3" if codec == "libmp3lame" else "ogg")
        cmd += ["-f", fmt, "pipe:1"]
        res = subprocess.run(cmd, capture_output=True, check=True)
        return res.stdout


# Mapping from candidate selection keys to manifest enhanced event sources
SELECTION_RECIPES: dict[str, dict[str, dict[str, Any]]] = {
    "mahjong": {
        "A": {
            "card_click": {
                "sources": [
                    "candidates/mahjong/A1_ceramic_plate_0.ogg",
                    "candidates/mahjong/A2_ceramic_plate_1.ogg",
                    "candidates/mahjong/A3_ceramic_plate_2.ogg",
                ],
                "max_duration": 0.30,
            },
            "card_hover": {
                "sources": [
                    "candidates/mahjong/A3_ceramic_plate_2.ogg",
                    "candidates/mahjong/A1_ceramic_plate_0.ogg",
                ],
                "max_duration": 0.20,
                "eq": "highpass=f=400",
            },
            "tab": {
                "sources": [
                    "candidates/mahjong/A2_ceramic_plate_1.ogg",
                    "candidates/mahjong/A1_ceramic_plate_0.ogg",
                ],
                "max_duration": 0.28,
            },
        },
        "B": {
            "card_click": {
                "sources": ["candidates/mahjong/B1_wood_click_crisp.wav"],
                "max_duration": 0.20,
            },
            "card_hover": {
                "sources": ["candidates/mahjong/B2_wood_tap_soft.wav"],
                "max_duration": 0.16,
            },
            "tab": {
                "sources": ["candidates/mahjong/B1_wood_click_crisp.wav"],
                "max_duration": 0.20,
            },
        },
        "C": {
            "card_click": {
                "sources": ["candidates/mahjong/C1_mahjong_snap.wav"],
                "max_duration": 0.32,
            },
            "card_hover": {
                "sources": ["candidates/mahjong/C2_mahjong_select.wav"],
                "max_duration": 0.24,
            },
            "tab": {
                "sources": ["candidates/mahjong/C3_mahjong_deal.wav"],
                "max_duration": 0.35,
            },
        },
        "D": {
            "card_click": {
                "sources": ["candidates/mahjong/D3_organic_snap.ogg"],
                "max_duration": 0.30,
            },
            "card_hover": {
                "sources": [
                    "candidates/mahjong/D1_wood_impact_light_0.ogg",
                    "candidates/mahjong/D2_wood_impact_light_1.ogg",
                ],
                "max_duration": 0.22,
            },
            "tab": {
                "sources": [
                    "candidates/mahjong/D2_wood_impact_light_1.ogg",
                    "candidates/mahjong/D3_organic_snap.ogg",
                ],
                "max_duration": 0.28,
            },
        },
    },
    "bloom_nav": {
        "A": {
            "nav_hover": {
                "sources": ["candidates/bloom_nav/A_zen_hover.ogg"],
                "max_duration": 0.40,
            },
            "choice_hover": {
                "sources": ["candidates/bloom_nav/A_zen_hover.ogg"],
                "max_duration": 0.35,
                "eq": "lowpass=f=5200",
            },
        },
        "B": {
            "nav_hover": {
                "sources": ["candidates/bloom_nav/B_dreamy_hover.ogg"],
                "max_duration": 0.45,
            },
            "choice_hover": {
                "sources": ["candidates/bloom_nav/B_dreamy_hover.ogg"],
                "max_duration": 0.40,
                "eq": "lowpass=f=5000",
            },
        },
        "C": {
            "nav_hover": {
                "sources": ["candidates/bloom_nav/C1_kenney_glass_001.wav"],
                "max_duration": 0.35,
            },
            "choice_hover": {
                "sources": ["candidates/bloom_nav/C2_kenney_pluck_001.wav"],
                "max_duration": 0.25,
                "eq": "lowpass=f=5200",
            },
        },
        "C2": {
            "nav_hover": {
                "sources": ["candidates/bloom_nav/C2_kenney_pluck_001.wav"],
                "max_duration": 0.25,
            },
            "choice_hover": {
                "sources": ["candidates/bloom_nav/C2_kenney_pluck_001.wav"],
                "max_duration": 0.22,
                "eq": "lowpass=f=4800",
            },
        },
        "D": {
            "nav_hover": {
                "sources": ["candidates/bloom_nav/D_kalimba_note.wav"],
                "max_duration": 0.55,
            },
            "choice_hover": {
                "sources": ["candidates/bloom_nav/D_kalimba_note.wav"],
                "max_duration": 0.45,
                "eq": "lowpass=f=4800",
            },
        },
    },
    "bloom_confirm": {
        "A": {
            "confirm": {
                "sources": ["candidates/bloom_confirm/A1_celesta_confirm.wav"],
                "max_duration": 1.05,
            },
            "save": {
                "sources": ["candidates/bloom_confirm/A2_reward_chime_06.wav"],
                "max_duration": 1.25,
            },
            "load": {
                "sources": ["candidates/bloom_confirm/A1_celesta_confirm.wav"],
                "max_duration": 0.95,
            },
            "choice_select": {
                "sources": ["candidates/bloom_confirm/A1_celesta_confirm.wav"],
                "max_duration": 0.85,
                "eq": "lowpass=f=5800",
            },
            "achievement": {
                "sources": ["candidates/bloom_confirm/A3_reward_chime_14.wav"],
                "max_duration": 1.50,
            },
        },
        "B": {
            "confirm": {
                "sources": ["candidates/bloom_confirm/B1_zen_complete.ogg"],
                "max_duration": 0.85,
            },
            "save": {
                "sources": ["candidates/bloom_confirm/B3_zen_reward.ogg"],
                "max_duration": 0.75,
            },
            "load": {
                "sources": ["candidates/bloom_confirm/B1_zen_complete.ogg"],
                "max_duration": 0.80,
            },
            "choice_select": {
                "sources": ["candidates/bloom_confirm/B1_zen_complete.ogg"],
                "max_duration": 0.70,
                "eq": "lowpass=f=5800",
            },
            "achievement": {
                "sources": ["candidates/bloom_confirm/B2_zen_achievement.ogg"],
                "max_duration": 1.20,
            },
        },
        "C": {
            "confirm": {
                "sources": ["candidates/bloom_confirm/C1_dreamy_complete.ogg"],
                "max_duration": 1.15,
            },
            "save": {
                "sources": ["candidates/bloom_confirm/C3_dreamy_checkpoint.ogg"],
                "max_duration": 0.95,
            },
            "load": {
                "sources": ["candidates/bloom_confirm/C1_dreamy_complete.ogg"],
                "max_duration": 1.05,
            },
            "choice_select": {
                "sources": ["candidates/bloom_confirm/C3_dreamy_checkpoint.ogg"],
                "max_duration": 0.85,
                "eq": "lowpass=f=5500",
            },
            "achievement": {
                "sources": ["candidates/bloom_confirm/C2_dreamy_achievement.ogg"],
                "max_duration": 1.45,
            },
        },
        "D": {
            "confirm": {
                "sources": ["candidates/bloom_confirm/D1_kenney_confirm_001.wav"],
                "max_duration": 0.45,
            },
            "save": {
                "sources": ["candidates/bloom_confirm/D2_kenney_confirm_002.wav"],
                "max_duration": 0.65,
            },
            "load": {
                "sources": ["candidates/bloom_confirm/D1_kenney_confirm_001.wav"],
                "max_duration": 0.45,
            },
            "choice_select": {
                "sources": ["candidates/bloom_confirm/D2_kenney_confirm_002.wav"],
                "max_duration": 0.55,
                "eq": "lowpass=f=5600",
            },
            "achievement": {
                "sources": ["candidates/bloom_confirm/D3_bell_quest.wav"],
                "max_duration": 1.15,
            },
        },
    },
    "ui_click": {
        "A": {
            "click": {"sources": ["candidates/ui_click/A1_glass_select.ogg"], "max_duration": 0.42},
            "nav_click": {"sources": ["candidates/ui_click/A1_glass_select.ogg"], "max_duration": 0.45},
            "hover": {"sources": ["candidates/ui_click/A2_glass_hover.ogg"], "max_duration": 0.28},
            "quick_click": {"sources": ["candidates/ui_click/A1_glass_select.ogg"], "max_duration": 0.28, "eq": "lowpass=f=5000"},
            "quick_hover": {"sources": ["candidates/ui_click/A2_glass_hover.ogg"], "max_duration": 0.22, "eq": "lowpass=f=4600"},
        },
        "B": {
            "click": {"sources": ["candidates/ui_click/B1_zen_select.ogg"], "max_duration": 0.35},
            "nav_click": {"sources": ["candidates/ui_click/B1_zen_select.ogg"], "max_duration": 0.40},
            "hover": {"sources": ["candidates/ui_click/B2_zen_focus.ogg"], "max_duration": 0.26},
            "quick_click": {"sources": ["candidates/ui_click/B1_zen_select.ogg"], "max_duration": 0.26, "eq": "lowpass=f=5200"},
            "quick_hover": {"sources": ["candidates/ui_click/B2_zen_focus.ogg"], "max_duration": 0.22, "eq": "lowpass=f=4600"},
        },
        "C": {
            "click": {"sources": ["candidates/ui_click/C1_kenney_click_003.wav"], "max_duration": 0.15},
            "nav_click": {"sources": ["candidates/ui_click/C1_kenney_click_003.wav"], "max_duration": 0.15},
            "hover": {"sources": ["candidates/ui_click/C2_kenney_tick_001.wav"], "max_duration": 0.12},
            "quick_click": {"sources": ["candidates/ui_click/C1_kenney_click_003.wav"], "max_duration": 0.12, "eq": "lowpass=f=5000"},
            "quick_hover": {"sources": ["candidates/ui_click/C2_kenney_tick_001.wav"], "max_duration": 0.10, "eq": "lowpass=f=4500"},
        },
        "D": {
            "click": {"sources": ["candidates/ui_click/D1_dreamy_select.ogg"], "max_duration": 0.48},
            "nav_click": {"sources": ["candidates/ui_click/D1_dreamy_select.ogg"], "max_duration": 0.52},
            "hover": {"sources": ["candidates/ui_click/D2_soft_hover.ogg"], "max_duration": 0.26},
            "quick_click": {"sources": ["candidates/ui_click/D1_dreamy_select.ogg"], "max_duration": 0.32, "eq": "lowpass=f=5000"},
            "quick_hover": {"sources": ["candidates/ui_click/D2_soft_hover.ogg"], "max_duration": 0.20, "eq": "lowpass=f=4400"},
        },
    },
    "controls": {
        "A": {
            "toggle_on": {"sources": ["candidates/controls/A1_cc_switch_on.wav"], "max_duration": 0.25},
            "toggle_off": {"sources": ["candidates/controls/A2_cc_switch_off.wav"], "max_duration": 0.25},
            "back": {"sources": ["candidates/controls/A3_cc_cancel_descend.wav"], "max_duration": 0.45},
            "danger": {"sources": ["candidates/controls/A4_cc_cancel_thud.wav"], "max_duration": 0.42},
            "locked": {"sources": ["candidates/controls/A4_cc_cancel_thud.wav"], "max_duration": 0.30, "eq": "lowpass=f=3200"},
        },
        "B": {
            "toggle_on": {"sources": ["candidates/controls/B1_glass_toggle_on.ogg"], "max_duration": 0.45},
            "toggle_off": {"sources": ["candidates/controls/B2_glass_toggle_off.ogg"], "max_duration": 0.45},
            "back": {"sources": ["candidates/controls/B3_glass_back.ogg"], "max_duration": 0.48},
            "danger": {"sources": ["candidates/controls/B4_glass_delete.ogg"], "max_duration": 0.60},
            "locked": {"sources": ["candidates/controls/B5_glass_blocked.ogg"], "max_duration": 0.48},
        },
        "C": {
            "toggle_on": {"sources": ["candidates/controls/C1_zen_toggle_on.ogg"], "max_duration": 0.35},
            "toggle_off": {"sources": ["candidates/controls/C2_zen_toggle_off.ogg"], "max_duration": 0.35},
            "back": {"sources": ["candidates/controls/C3_zen_back.ogg"], "max_duration": 0.35},
            "danger": {"sources": ["candidates/controls/C4_zen_delete.ogg"], "max_duration": 0.45},
            "locked": {"sources": ["candidates/controls/C5_zen_blocked.ogg"], "max_duration": 0.38},
        },
        "D": {
            "toggle_on": {"sources": ["candidates/controls/D1_kenney_toggle_on.wav"], "max_duration": 0.25},
            "toggle_off": {"sources": ["candidates/controls/D2_kenney_toggle_off.wav"], "max_duration": 0.25},
            "back": {"sources": ["candidates/controls/D3_kenney_back.wav"], "max_duration": 0.22},
            "danger": {"sources": ["candidates/controls/D4_kenney_drop.wav"], "max_duration": 0.30},
            "locked": {"sources": ["candidates/controls/D5_kenney_error.wav"], "max_duration": 0.42},
        },
    },
    "atmosphere": {
        "A": {
            "panel_open": {"sources": ["candidates/atmosphere/A1_glass_open.ogg"], "max_duration": 0.55},
            "panel_close": {"sources": ["candidates/atmosphere/A2_glass_close.ogg"], "max_duration": 0.55},
            "slider_tick": {"sources": ["candidates/atmosphere/A3_glass_volume_tick.ogg"], "max_duration": 0.20},
            "notify": {"sources": ["candidates/atmosphere/A4_glass_notify.ogg"], "max_duration": 0.85},
        },
        "B": {
            "panel_open": {"sources": ["candidates/atmosphere/B1_zen_open.ogg"], "max_duration": 0.42},
            "panel_close": {"sources": ["candidates/atmosphere/B2_zen_close.ogg"], "max_duration": 0.40},
            "slider_tick": {"sources": ["candidates/atmosphere/B3_zen_slider_tick.ogg"], "max_duration": 0.16},
            "notify": {"sources": ["candidates/atmosphere/B4_zen_notify.ogg"], "max_duration": 0.65},
        },
        "C": {
            "panel_open": {"sources": ["candidates/atmosphere/C1_cc_page_open.wav"], "max_duration": 0.38},
            "panel_close": {"sources": ["candidates/atmosphere/C2_cc_page_close.wav"], "max_duration": 0.35},
            "slider_tick": {"sources": ["candidates/atmosphere/C3_kenney_tick_002.wav"], "max_duration": 0.08},
            "notify": {"sources": ["candidates/atmosphere/C4_dreamy_notify.ogg"], "max_duration": 0.90},
        },
    },
}


def apply_selection(selection_str: str) -> dict[str, Any]:
    with open(MANIFEST_JSON, "r", encoding="utf-8") as fh:
        manifest = json.load(fh)

    parsed: dict[str, str] = {}
    for pair in selection_str.split(","):
        pair = pair.strip()
        if not pair or "=" not in pair:
            continue
        k, v = pair.split("=", 1)
        parsed[k.strip()] = v.strip().upper()

    enhanced_events = manifest["themes"]["enhanced"]["events"]
    selection_state = manifest.setdefault("selection", {})

    for role_id, opt_key in parsed.items():
        if role_id not in SELECTION_RECIPES:
            raise ValueError(f"Unknown role '{role_id}'. Expected one of {list(SELECTION_RECIPES)}")
        role_map = SELECTION_RECIPES[role_id]
        if opt_key not in role_map:
            raise ValueError(f"Unknown option '{opt_key}' for role '{role_id}'. Expected one of {list(role_map)}")
        selection_state[role_id] = opt_key
        for event_id, patch in role_map[opt_key].items():
            if event_id not in enhanced_events:
                continue
            ev = enhanced_events[event_id]
            ev["sources"] = list(patch["sources"])
            if "max_duration" in patch:
                ev["max_duration"] = patch["max_duration"]
            if "eq" in patch:
                ev["eq"] = patch["eq"]
            elif "eq" in ev and event_id not in ("choice_hover", "choice_select", "quick_hover", "quick_click"):
                del ev["eq"]

    with open(MANIFEST_JSON, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    print(f"[apply-selection] Updated manifest.json with: {parsed}")
    return manifest


def build_bank() -> int:
    check_ffmpeg()
    with open(MANIFEST_JSON, "r", encoding="utf-8") as fh:
        manifest = json.load(fh)

    defaults = manifest.get("defaults", {})
    sample_rate = int(defaults.get("sample_rate", 48000))
    bitrate = str(defaults.get("bitrate", "80k"))
    default_peak = float(defaults.get("target_peak_db", -1.5))
    default_trim = bool(defaults.get("trim_silence", True))

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    generated_files: set[Path] = set()
    bank_data: dict[str, Any] = {
        "version": manifest.get("version", 1),
        "selection": manifest.get("selection", {}),
        "themes": {},
    }

    total_files = 0
    total_bytes = 0

    for theme_id, theme_cfg in manifest["themes"].items():
        theme_out: dict[str, Any] = {
            "title": theme_cfg.get("title", theme_id),
            "events": {},
        }
        for event_id, ev_cfg in theme_cfg["events"].items():
            sources = ev_cfg["sources"]
            semitones_list = ev_cfg.get("semitones", [0.0])
            strategy = ev_cfg.get("strategy", "shuffle_no_repeat")
            volume = float(ev_cfg.get("volume", 0.9))
            cooldown_ms = int(ev_cfg.get("cooldown_ms", 30))
            max_dur = ev_cfg.get("max_duration")
            eq = ev_cfg.get("eq")
            peak_db = float(ev_cfg.get("target_peak_db", default_peak))
            trim_sil = bool(ev_cfg.get("trim_silence", default_trim))

            rel_variants: list[str] = []
            # Pick neutral index (closest to 0 semitones) for canonical reference
            canonical_idx = min(
                range(len(semitones_list)),
                key=lambda i: abs(float(semitones_list[i])),
            )

            for idx, st in enumerate(semitones_list):
                src_rel = sources[idx % len(sources)]
                src_path = SOURCE_DIR / src_rel
                if not src_path.is_file():
                    raise FileNotFoundError(f"Missing master audio: {src_path}")

                out_name = f"{event_id}_{idx:02d}.opus"
                dst_path = OUTPUT_DIR / theme_id / out_name
                render_audio(
                    src_path,
                    dst_path,
                    semitones=float(st),
                    sample_rate=sample_rate,
                    target_peak_db=peak_db,
                    trim_silence=trim_sil,
                    max_duration=float(max_dur) if max_dur is not None else None,
                    eq=eq,
                    codec="libopus",
                    bitrate=bitrate,
                )
                generated_files.add(dst_path.resolve())
                size = dst_path.stat().st_size
                total_files += 1
                total_bytes += size
                rel_variants.append(f"gui/sfx/{theme_id}/{out_name}")

            theme_out["events"][event_id] = {
                "variants": rel_variants,
                "canonical": rel_variants[canonical_idx],
                "strategy": strategy,
                "volume": volume,
                "cooldown_ms": cooldown_ms,
            }

        bank_data["themes"][theme_id] = theme_out

    # Clean stale .opus files from previous builds inside game/gui/sfx/
    removed = 0
    for existing in OUTPUT_DIR.rglob("*.opus"):
        if existing.resolve() not in generated_files:
            existing.unlink()
            removed += 1

    with open(BANK_JSON, "w", encoding="utf-8") as fh:
        json.dump(bank_data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    print(
        f"[build] Generated {total_files} Opus files "
        f"({total_bytes / 1024.0:.1f} KB total) in game/gui/sfx/ "
        f"(removed {removed} stale files)."
    )
    return 0


def check_bank() -> int:
    if not MANIFEST_JSON.is_file():
        print(f"ERROR: Missing manifest: {MANIFEST_JSON}")
        return 1
    if not BANK_JSON.is_file():
        print(f"ERROR: Missing compiled bank: {BANK_JSON}")
        return 1

    with open(MANIFEST_JSON, "r", encoding="utf-8") as fh:
        manifest = json.load(fh)
    with open(BANK_JSON, "r", encoding="utf-8") as fh:
        bank = json.load(fh)

    errors: list[str] = []
    expected_files: set[Path] = set()
    total_bytes = 0

    # Verify masters exist
    for theme_id, theme_cfg in manifest["themes"].items():
        for event_id, ev_cfg in theme_cfg["events"].items():
            for src_rel in ev_cfg["sources"]:
                p = SOURCE_DIR / src_rel
                if not p.is_file():
                    errors.append(f"Missing master ({theme_id}/{event_id}): {p}")

    # Verify compiled runtime files exist and match bank_json
    for theme_id, theme_cfg in bank["themes"].items():
        for event_id, ev_cfg in theme_cfg["events"].items():
            for rel_path in ev_cfg["variants"]:
                full = PROJECT_ROOT / "game" / rel_path
                expected_files.add(full.resolve())
                if not full.is_file():
                    errors.append(f"Missing runtime Opus: {full}")
                else:
                    sz = full.stat().st_size
                    if sz < 200:
                        errors.append(f"Suspiciously tiny Opus ({sz}B): {full}")
                    total_bytes += sz

    # Verify no orphaned .opus files in game/gui/sfx/
    for existing in OUTPUT_DIR.rglob("*.opus"):
        if existing.resolve() not in expected_files:
            errors.append(f"Orphaned runtime Opus: {existing}")

    if errors:
        print(f"[check] FAILED with {len(errors)} error(s):")
        for e in errors:
            print("  -", e)
        return 1

    print(
        f"[check] OK: {len(expected_files)} runtime Opus variants verified "
        f"({total_bytes / 1024.0:.1f} KB total), 0 missing, 0 orphans."
    )
    return 0


def build_audition(out_html: Path) -> int:
    check_ffmpeg()
    with open(CANDIDATES_JSON, "r", encoding="utf-8") as fh:
        catalog = json.load(fh)

    # Collect unique audio files to embed as normalized compact MP3 base64 data URIs
    unique_files: set[str] = set()
    for role in catalog["roles"]:
        for opt in role["options"]:
            for clip in opt["clips"]:
                unique_files.add(clip["file"])
    for rel in catalog["classic"].values():
        unique_files.add(rel)

    encoded_map: dict[str, str] = {}
    meta_map: dict[str, dict[str, Any]] = {}

    print(f"[audition] Encoding {len(unique_files)} normalized preview clips...")
    for rel in sorted(unique_files):
        src = SOURCE_DIR / rel
        if not src.is_file():
            raise FileNotFoundError(f"Candidate audio missing: {src}")
        dur = probe_duration(src)
        mp3_bytes = render_audio(
            src,
            None,
            semitones=0.0,
            sample_rate=44100,
            target_peak_db=-1.5,
            trim_silence=True,
            max_duration=min(1.6, max(0.15, dur)) if dur > 1.6 else None,
            codec="libmp3lame",
            bitrate="96k",
            out_format="mp3",
        )
        b64 = base64.b64encode(mp3_bytes).decode("ascii")
        encoded_map[rel] = f"data:audio/mpeg;base64,{b64}"
        meta_map[rel] = {"duration_ms": int(round(dur * 1000))}

    html = _render_audition_html(catalog, encoded_map, meta_map)
    out_html.parent.mkdir(parents=True, exist_ok=True)
    with open(out_html, "w", encoding="utf-8") as fh:
        fh.write(html)

    kb = out_html.stat().st_size / 1024.0
    print(f"[audition] Wrote interactive offline soundboard: {out_html} ({kb:.1f} KB)")
    return 0


def _render_audition_html(
    catalog: dict[str, Any],
    encoded_map: dict[str, str],
    meta_map: dict[str, dict[str, Any]],
) -> str:
    catalog_json = json.dumps(catalog, ensure_ascii=False)
    audio_json = json.dumps(encoded_map, ensure_ascii=False)
    meta_json = json.dumps(meta_map, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Semitone Resonance — Прослушка UI/UX SFX («Сумеречная гортензия»)</title>
<style>
  :root {{
    --bg: #071022;
    --panel: rgba(22, 43, 82, 0.90);
    --card: rgba(18, 35, 68, 0.85);
    --card-hover: rgba(28, 53, 99, 0.95);
    --border: rgba(154, 209, 250, 0.35);
    --border-bright: #9ad1fa;
    --ice: #9cd5ff;
    --hydrangea: #74b1fd;
    --text: #f2f7ff;
    --muted: #8aa8ce;
    --ok: #6ee7b7;
    --warn: #fcd34d;
    --danger: #fda4af;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    background: radial-gradient(circle at 20% 10%, #152b54 0%, #071022 65%, #040914 100%);
    color: var(--text);
    min-height: 100vh;
    padding: 24px;
  }}
  .wrap {{ max-width: 1220px; margin: 0 auto; }}
  header {{
    display: flex; flex-wrap: wrap; gap: 16px; align-items: center; justify-content: space-between;
    background: var(--panel); border: 1px solid var(--border); border-radius: 16px; padding: 20px 26px;
    box-shadow: 0 12px 36px rgba(0,0,0,0.45);
  }}
  h1 {{ margin: 0; font-size: 24px; letter-spacing: 0.4px; color: var(--text); }}
  .subtitle {{ margin: 4px 0 0; color: var(--muted); font-size: 14px; }}
  .mode-bar {{ display: flex; gap: 10px; align-items: center; flex-wrap: wrap; }}
  .pill {{
    background: var(--card); border: 1px solid var(--border); color: var(--text);
    padding: 9px 16px; border-radius: 10px; cursor: pointer; font-weight: 600; font-size: 14px;
    transition: all 0.16s ease;
  }}
  .pill:hover {{ background: var(--card-hover); border-color: var(--border-bright); transform: translateY(-1px); }}
  .pill.active {{ background: rgba(116, 177, 253, 0.25); border-color: var(--ice); color: #fff; box-shadow: 0 0 14px rgba(116,177,253,0.35); }}

  .playground {{
    margin-top: 20px; background: var(--panel); border: 1px solid var(--border); border-radius: 16px;
    padding: 22px 26px; box-shadow: 0 10px 30px rgba(0,0,0,0.4);
  }}
  .pg-grid {{ display: grid; grid-template-columns: 290px 1fr; gap: 24px; margin-top: 14px; }}
  @media (max-width: 860px) {{ .pg-grid {{ grid-template-columns: 1fr; }} }}
  .section-label {{
    font-size: 12px; text-transform: uppercase; letter-spacing: 1.2px; color: var(--ice);
    font-weight: 700; margin-bottom: 10px;
  }}

  /* Nav Sweep Sidebar */
  .nav-sim {{
    background: rgba(9, 19, 38, 0.85); border: 1px solid var(--border); border-radius: 12px;
    padding: 12px; display: flex; flex-direction: column; gap: 4px;
  }}
  .nav-item {{
    display: flex; align-items: center; gap: 12px; padding: 10px 14px; border-radius: 8px;
    cursor: pointer; color: #c4d8f2; font-size: 16px; font-weight: 600; transition: all 0.16s;
    border: 1px solid transparent; user-select: none;
  }}
  .nav-item:hover {{
    background: rgba(116, 177, 253, 0.14); color: #fff; padding-left: 20px;
    border-color: rgba(154, 209, 250, 0.3);
  }}
  .nav-item .petal {{
    width: 18px; height: 18px; border-radius: 50%; border: 2px solid var(--ice);
    opacity: 0.18; transition: all 0.2s; display: inline-flex; align-items: center; justify-content: center;
    font-size: 11px; color: var(--ice);
  }}
  .nav-item:hover .petal {{ opacity: 1; transform: rotate(90deg) scale(1.1); box-shadow: 0 0 8px var(--hydrangea); }}

  /* Right Playground Controls */
  .pg-right {{ display: flex; flex-direction: column; gap: 16px; }}
  .row {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }}
  .btn {{
    padding: 10px 16px; border-radius: 10px; border: 1px solid var(--border);
    background: var(--card); color: var(--text); font-weight: 600; font-size: 14px;
    cursor: pointer; transition: all 0.15s; user-select: none;
  }}
  .btn:hover {{ background: var(--card-hover); border-color: var(--border-bright); }}
  .btn.ok {{ background: rgba(19, 58, 60, 0.9); border-color: rgba(110, 231, 183, 0.55); color: var(--ok); }}
  .btn.danger {{ background: rgba(77, 21, 39, 0.9); border-color: rgba(253, 164, 175, 0.55); color: var(--danger); }}
  .btn.back {{ color: var(--muted); }}
  .btn.locked {{ opacity: 0.6; border-style: dashed; }}
  .btn.tab.selected {{ background: rgba(116,177,253,0.28); border-color: var(--ice); }}

  .mahjong-row {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(120px, 1fr)); gap: 10px; }}
  .tile-card {{
    background: linear-gradient(160deg, rgba(28,54,97,0.9), rgba(14,28,56,0.95));
    border: 1px solid var(--border); border-radius: 12px; padding: 14px 10px; text-align: center;
    cursor: pointer; transition: all 0.15s; user-select: none;
  }}
  .tile-card:hover {{ transform: translateY(-2px); border-color: var(--ice); box-shadow: 0 4px 16px rgba(116,177,253,0.25); }}
  .tile-card.locked {{ opacity: 0.55; border-style: dashed; }}
  .tile-card strong {{ display: block; font-size: 14px; }}
  .tile-card span {{ font-size: 11px; color: var(--muted); }}

  .toggle-row {{
    display: flex; align-items: center; justify-content: space-between;
    background: var(--card); border: 1px solid var(--border); border-radius: 10px;
    padding: 10px 14px; cursor: pointer; min-width: 240px; flex: 1; user-select: none;
  }}
  .toggle-row:hover {{ border-color: var(--ice); background: var(--card-hover); }}
  .badge {{ padding: 4px 10px; border-radius: 6px; font-size: 12px; font-weight: 700; }}
  .badge.on {{ background: rgba(19, 58, 60, 0.95); color: var(--ok); }}
  .badge.off {{ background: rgba(13, 26, 51, 0.95); color: var(--muted); }}

  .slider-box {{
    display: flex; align-items: center; gap: 12px; flex: 1; min-width: 240px;
    background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 10px 14px;
  }}
  input[type=range] {{ flex: 1; accent-color: var(--hydrangea); cursor: pointer; }}

  /* Candidate Roles */
  .role-section {{
    margin-top: 22px; background: var(--panel); border: 1px solid var(--border); border-radius: 16px;
    padding: 20px 24px;
  }}
  .role-head h2 {{ margin: 0; font-size: 19px; color: var(--ice); }}
  .role-head p {{ margin: 4px 0 14px; color: var(--muted); font-size: 13px; }}
  .opts-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 14px; }}
  .opt-card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 14px;
    display: flex; flex-direction: column; gap: 10px; transition: all 0.16s; cursor: pointer;
  }}
  .opt-card:hover {{ border-color: var(--border-bright); background: var(--card-hover); }}
  .opt-card.selected {{
    border-color: var(--ok); background: rgba(19, 58, 60, 0.35);
    box-shadow: 0 0 16px rgba(110, 231, 183, 0.18);
  }}
  .opt-top {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
  .opt-key {{
    display: inline-flex; align-items: center; justify-content: center; width: 26px; height: 26px;
    border-radius: 7px; background: rgba(116,177,253,0.2); color: var(--ice); font-weight: 800; font-size: 13px;
  }}
  .opt-card.selected .opt-key {{ background: var(--ok); color: #071022; }}
  .lic {{ font-size: 11px; padding: 2px 7px; border-radius: 5px; background: rgba(255,255,255,0.08); color: var(--muted); }}
  .opt-name {{ font-weight: 700; font-size: 15px; flex: 1; }}
  .opt-desc {{ font-size: 13px; color: var(--muted); line-height: 1.4; margin: 0; flex: 1; }}
  .clip-list {{ display: flex; flex-wrap: wrap; gap: 6px; }}
  .clip-btn {{
    font-size: 12px; padding: 6px 10px; border-radius: 7px; border: 1px solid rgba(154,209,250,0.3);
    background: rgba(9,19,38,0.75); color: var(--text); cursor: pointer; transition: all 0.12s;
  }}
  .clip-btn:hover {{ background: rgba(116,177,253,0.28); border-color: var(--ice); }}

  /* Sticky Summary Footer */
  .summary-bar {{
    position: sticky; bottom: 14px; margin-top: 26px;
    background: rgba(9, 19, 38, 0.96); border: 1px solid var(--ice); border-radius: 14px;
    padding: 14px 20px; display: flex; flex-wrap: wrap; gap: 14px; align-items: center;
    justify-content: space-between; box-shadow: 0 12px 40px rgba(0,0,0,0.7);
    backdrop-filter: blur(10px);
  }}
  code.sel-code {{
    background: rgba(116,177,253,0.12); padding: 8px 12px; border-radius: 8px;
    color: var(--ok); font-size: 13px; word-break: break-all;
  }}
  .status-log {{ font-size: 12px; color: var(--warn); min-height: 18px; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>🌸 Semitone Resonance — Прослушка кандидатов UI/UX SFX</h1>
      <p class="subtitle">Выбирай карточки A / B / C / D ниже — они мгновенно подставляются в живую песочницу сверху с полифонией и музыкальной прогрессией питча.</p>
    </div>
    <div class="mode-bar">
      <button id="modeEnhanced" class="pill active">✨ Расширенный (Гортензия)</button>
      <button id="modeClassic" class="pill">🎵 Классический (оригинал + питч)</button>
      <label style="display:flex;align-items:center;gap:6px;font-size:13px;color:var(--muted);">
        Громкость
        <input id="masterVol" type="range" min="0" max="1" step="0.05" value="0.85" style="width:90px;" />
      </label>
    </div>
  </header>

  <section class="playground">
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
      <div class="section-label" style="margin:0;">Живая песочница («Сумеречная гортензия» + Semitone Sweep)</div>
      <div id="statusLog" class="status-log">Наведи курсор или кликни любой элемент, чтобы услышать текущий микс…</div>
    </div>

    <div class="pg-grid">
      <div>
        <div class="section-label">Главное меню (проведи мышкой вверх-вниз!)</div>
        <div class="nav-sim" id="navSim">
          <div class="nav-item" data-act="confirm"><span class="petal">✿</span> Продолжить</div>
          <div class="nav-item" data-act="confirm"><span class="petal">✿</span> Новая игра</div>
          <div class="nav-item" data-act="nav_click"><span class="petal">✿</span> Загрузить</div>
          <div class="nav-item" data-act="nav_click"><span class="petal">✿</span> Выбор глав</div>
          <div class="nav-item" data-act="nav_click"><span class="petal">✿</span> Воспоминания</div>
          <div class="nav-item" data-act="panel_open"><span class="petal">✿</span> Настройки</div>
          <div class="nav-item" data-act="danger"><span class="petal">✿</span> Выход</div>
        </div>
      </div>

      <div class="pg-right">
        <div>
          <div class="section-label">Карточки (Маджонг) и Вкладки</div>
          <div class="mahjong-row" id="mahjongRow">
            <div class="tile-card" data-tile="1"><strong>Слот 1-1</strong><span>Глава 3</span></div>
            <div class="tile-card" data-tile="2"><strong>Галерея CG</strong><span>14 / 20</span></div>
            <div class="tile-card" data-tile="3"><strong>Глоссарий</strong><span>Серафина</span></div>
            <div class="tile-card" data-tile="4"><strong>Инвентарь</strong><span>Ключ-карта</span></div>
            <div class="tile-card locked" data-locked="1"><strong>Закрыто 🔒</strong><span>Не открыто</span></div>
          </div>
          <div class="row" style="margin-top:10px;" id="tabsRow">
            <button class="btn tab selected">Экран</button>
            <button class="btn tab">Звук</button>
            <button class="btn tab">Доступность</button>
            <button class="btn tab">Язык</button>
            <button class="btn tab">Данные</button>
          </div>
        </div>

        <div class="row">
          <div class="toggle-row" id="demoToggle">
            <span>Тумблер настроек (Вкл↑ / Выкл↓)</span>
            <span id="demoToggleBadge" class="badge off">ВЫКЛ</span>
          </div>
          <div class="slider-box">
            <span style="font-size:13px;white-space:nowrap;">Ползунок (тик):</span>
            <input id="demoSlider" type="range" min="0" max="100" value="50" />
            <span id="demoSliderVal" style="font-size:13px;color:var(--ice);width:36px;text-align:right;">50%</span>
          </div>
        </div>

        <div>
          <div class="section-label">Системные события и тихий режим диалога</div>
          <div class="row">
            <button class="btn" data-ev="click" data-hov="hover">Обычная кнопка</button>
            <button class="btn ok" data-ev="confirm" data-hov="hover">✓ Подтвердить</button>
            <button class="btn back" data-ev="back" data-hov="hover">← Назад / Отмена</button>
            <button class="btn danger" data-ev="danger" data-hov="hover">✕ Удалить</button>
            <button class="btn" data-ev="save" data-hov="hover">💾 Сохранить</button>
            <button class="btn" data-ev="achievement" data-hov="hover">🏆 Достижение</button>
            <button class="btn" data-ev="notify" data-hov="hover">🔔 Уведомление</button>
            <button class="btn" data-ev="panel_open" data-hov="hover">🪟 Откр. панель</button>
            <button class="btn" data-ev="panel_close" data-hov="hover">🪟 Закр. панель</button>
            <button class="btn" data-ev="choice_select" data-hov="choice_hover">💬 Сюжетный выбор</button>
            <button class="btn" data-ev="quick_click" data-hov="quick_hover">⚡ Быстрое меню</button>
          </div>
        </div>
      </div>
    </div>
  </section>

  <div id="rolesContainer"></div>

  <div class="summary-bar">
    <div>
      <div style="font-size:12px;color:var(--muted);margin-bottom:4px;">Твой текущий выбор фаворитов (отправь эту строку в чат или напиши своими словами):</div>
      <code id="selectionCode" class="sel-code"></code>
    </div>
    <button id="copyBtn" class="pill active">📋 Скопировать выбор</button>
  </div>
</div>

<script>
const CATALOG = {catalog_json};
const AUDIO_DATA = {audio_json};
const AUDIO_META = {meta_json};

let audioCtx = null;
const bufferCache = new Map();
let activeMode = "enhanced";
let masterVol = 0.85;

// Current selection per role
const selection = {{}};
for (const role of CATALOG.roles) {{
  selection[role.id] = role.default;
}}

// Melodic sweep & anti-repeat runtime state
const sweepState = {{}};
const lastIdxState = {{}};
let lastSliderTickTime = 0;

function ensureCtx() {{
  if (!audioCtx) {{
    audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  }}
  if (audioCtx.state === "suspended") {{
    audioCtx.resume();
  }}
  return audioCtx;
}}

async function getBuffer(relFile) {{
  if (bufferCache.has(relFile)) return bufferCache.get(relFile);
  const ctx = ensureCtx();
  const b64 = AUDIO_DATA[relFile].split(",")[1];
  const bin = atob(b64);
  const arr = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
  const buf = await ctx.decodeAudioData(arr.buffer.slice(0));
  bufferCache.set(relFile, buf);
  return buf;
}}

async function playFile(relFile, semitones = 0, volume = 0.9, lowpassHz = null) {{
  if (!relFile || !AUDIO_DATA[relFile]) return;
  const ctx = ensureCtx();
  const buf = await getBuffer(relFile);
  const src = ctx.createBufferSource();
  src.buffer = buf;
  src.playbackRate.value = Math.pow(2, semitones / 12);

  const gain = ctx.createGain();
  gain.gain.value = Math.max(0, Math.min(1.2, volume * masterVol));

  if (lowpassHz) {{
    const filter = ctx.createBiquadFilter();
    filter.type = "lowpass";
    filter.frequency.value = lowpassHz;
    src.connect(filter);
    filter.connect(gain);
  }} else {{
    src.connect(gain);
  }}
  gain.connect(ctx.destination);
  src.start();
}}

function pickNoRepeat(key, arr) {{
  if (arr.length <= 1) return 0;
  const prev = lastIdxState[key];
  let idx = Math.floor(Math.random() * arr.length);
  if (idx === prev) idx = (idx + 1 + Math.floor(Math.random() * (arr.length - 1))) % arr.length;
  lastIdxState[key] = idx;
  return idx;
}}

function pickSweep(key, scale) {{
  const now = performance.now();
  const st = sweepState[key] || {{ idx: -1, ts: 0 }};
  if (now - st.ts < 42) return null; // cooldown
  if (now - st.ts > 750) {{
    st.idx = 0;
  }} else {{
    if (st.idx < scale.length - 1) st.idx += 1;
    else st.idx = scale.length - 2; // subtle shimmer at top
  }}
  st.ts = now;
  sweepState[key] = st;
  return scale[st.idx];
}}

function getRoleClip(roleId, clipRole) {{
  const role = CATALOG.roles.find(r => r.id === roleId);
  const opt = role.options.find(o => o.key === selection[roleId]);
  const match = opt.clips.find(c => c.role === clipRole);
  return match ? match.file : opt.clips[0].file;
}}

function getRoleClipsAll(roleId) {{
  const role = CATALOG.roles.find(r => r.id === roleId);
  const opt = role.options.find(o => o.key === selection[roleId]);
  return opt.clips.map(c => c.file);
}}

function setStatus(msg) {{
  document.getElementById("statusLog").textContent = msg;
}}

async function triggerEvent(evName, extra = null) {{
  if (activeMode === "classic") {{
    const hov = CATALOG.classic.hover;
    const clk = CATALOG.classic.click;
    if (evName.includes("hover")) {{
      const scale = [-2, -1, 0, 1, 2, 3, 4];
      const st = pickSweep("classic_hov", scale);
      if (st === null) return;
      const vol = evName.startsWith("quick") ? 0.45 : (evName.startsWith("choice") ? 0.6 : 0.85);
      await playFile(hov, st, vol);
      setStatus(`[Классический] ${{evName}} | питч: ${{st >= 0 ? "+" : ""}}${{st}} полут.`);
    }} else if (evName === "slider_tick") {{
      const now = performance.now();
      if (now - lastSliderTickTime < 55) return;
      lastSliderTickTime = now;
      const st = -4 + (extra || 0.5) * 9;
      await playFile(hov, st, 0.5);
      setStatus(`[Классический] slider_tick | питч: ${{st.toFixed(1)}} полут.`);
    }} else if (evName === "toggle_on") {{
      await playFile(hov, 2.5, 0.9);
      setStatus(`[Классический] toggle_on ↑ (+2.5 полут.)`);
    }} else if (evName === "toggle_off") {{
      await playFile(hov, -2.5, 0.82);
      setStatus(`[Классический] toggle_off ↓ (-2.5 полут.)`);
    }} else if (evName === "back" || evName === "danger") {{
      await playFile(clk, -2.5, 0.82, 4500);
      setStatus(`[Классический] ${{evName}} ↓ (-2.5 полут.)`);
    }} else if (evName === "confirm" || evName === "save" || evName === "achievement") {{
      await playFile(clk, 2.0, 0.98);
      setStatus(`[Классический] ${{evName}} ↑ (+2.0 полут.)`);
    }} else {{
      const pool = [-1.5, -0.7, 0, 0.7, 1.5];
      const st = pool[pickNoRepeat("cls_clk", pool)];
      await playFile(clk, st, 0.9);
      setStatus(`[Классический] ${{evName}} | питч: ${{st >= 0 ? "+" : ""}}${{st}} полут.`);
    }}
    return;
  }}

  // Enhanced mode using user's live candidate selections
  if (evName === "nav_hover" || evName === "choice_hover") {{
    const scale = [-2, 0, 2, 3, 5, 7, 9];
    const st = pickSweep(evName, scale);
    if (st === null) return;
    const f = getRoleClip("bloom_nav", "nav_hover");
    const isChoice = evName === "choice_hover";
    await playFile(f, st, isChoice ? 0.58 : 0.82, isChoice ? 5200 : null);
    setStatus(`✨ ${{evName}} (Роль 2: ${{selection.bloom_nav}}) | Semitone Sweep: ${{st >= 0 ? "+" : ""}}${{st}} полут.`);
  }} else if (evName === "card_hover") {{
    const scale = [-2, 0, 2, 4, 5];
    const st = pickSweep("card_hover", scale);
    if (st === null) return;
    const f = getRoleClip("mahjong", "card_hover");
    await playFile(f, st, 0.70);
    setStatus(`🀄 card_hover (Роль 1: ${{selection.mahjong}}) | Sweep: ${{st >= 0 ? "+" : ""}}${{st}} полут.`);
  }} else if (evName === "card_click" || evName === "tab") {{
    const pool = [-1.5, -0.7, 0, 0.7, 1.5];
    const st = pool[pickNoRepeat(evName, pool)];
    let f = getRoleClip("mahjong", evName);
    if (selection.mahjong === "A") {{
      const all = getRoleClipsAll("mahjong");
      f = all[pickNoRepeat("mahjong_A_take", all)];
    }}
    await playFile(f, st, 0.92);
    setStatus(`🀄 ${{evName}} (Роль 1: ${{selection.mahjong}}) | питч: ${{st >= 0 ? "+" : ""}}${{st}} полут.`);
  }} else if (evName === "confirm" || evName === "save" || evName === "achievement" || evName === "choice_select") {{
    const roleClip = evName === "choice_select" ? "confirm" : evName;
    const f = getRoleClip("bloom_confirm", roleClip);
    const st = evName === "achievement" ? 0 : [0, 0.5, 1.0][pickNoRepeat(evName, [0,1,2])];
    await playFile(f, st, evName === "choice_select" ? 0.76 : 0.96, evName === "choice_select" ? 5800 : null);
    setStatus(`🌸 ${{evName}} (Роль 3: ${{selection.bloom_confirm}}) | питч: +${{st}} полут.`);
  }} else if (evName === "hover" || evName === "quick_hover") {{
    const scale = [-2, -1, 0, 1, 2];
    const st = pickSweep(evName, scale);
    if (st === null) return;
    const f = getRoleClip("ui_click", "hover");
    const isQ = evName === "quick_hover";
    await playFile(f, st, isQ ? 0.45 : 0.74, isQ ? 4600 : null);
    setStatus(`🖱 ${{evName}} (Роль 4: ${{selection.ui_click}}) | питч: ${{st >= 0 ? "+" : ""}}${{st}} полут.`);
  }} else if (evName === "click" || evName === "nav_click" || evName === "quick_click") {{
    const pool = [-1.5, -0.7, 0, 0.7, 1.5];
    const st = pool[pickNoRepeat(evName, pool)];
    const f = getRoleClip("ui_click", "click");
    const isQ = evName === "quick_click";
    await playFile(f, st, isQ ? 0.58 : 0.92, isQ ? 5200 : null);
    setStatus(`🖱 ${{evName}} (Роль 4: ${{selection.ui_click}}) | питч: ${{st >= 0 ? "+" : ""}}${{st}} полут.`);
  }} else if (["toggle_on", "toggle_off", "back", "danger", "locked"].includes(evName)) {{
    const f = getRoleClip("controls", evName);
    const shift = evName === "toggle_on" ? 0.6 : (evName === "toggle_off" ? -0.6 : 0);
    await playFile(f, shift, evName === "locked" ? 0.74 : 0.88);
    setStatus(`🎛 ${{evName}} (Роль 5: ${{selection.controls}})`);
  }} else if (["panel_open", "panel_close", "notify"].includes(evName)) {{
    const f = getRoleClip("atmosphere", evName);
    await playFile(f, 0, evName === "notify" ? 0.82 : 0.68);
    setStatus(`🪟 ${{evName}} (Роль 6: ${{selection.atmosphere}})`);
  }} else if (evName === "slider_tick") {{
    const now = performance.now();
    if (now - lastSliderTickTime < 55) return;
    lastSliderTickTime = now;
    const f = getRoleClip("atmosphere", "slider_tick");
    const st = -4 + (extra || 0.5) * 9;
    await playFile(f, st, 0.55);
    setStatus(`🎚 slider_tick (Роль 6: ${{selection.atmosphere}}) | питч: ${{st.toFixed(1)}} полут.`);
  }}
}}

function updateSelectionCode() {{
  const str = CATALOG.roles.map(r => `${{r.id}}=${{selection[r.id]}}`).join(", ");
  document.getElementById("selectionCode").textContent = str;
}}

function renderRoles() {{
  const container = document.getElementById("rolesContainer");
  container.innerHTML = "";
  for (const role of CATALOG.roles) {{
    const sec = document.createElement("section");
    sec.className = "role-section";
    sec.innerHTML = `
      <div class="role-head">
        <h2>${{role.title}}</h2>
        <p>${{role.subtitle}}</p>
      </div>
      <div class="opts-grid"></div>
    `;
    const grid = sec.querySelector(".opts-grid");
    for (const opt of role.options) {{
      const card = document.createElement("div");
      card.className = "opt-card" + (selection[role.id] === opt.key ? " selected" : "");
      card.innerHTML = `
        <div class="opt-top">
          <span class="opt-key">${{opt.key}}</span>
          <span class="opt-name">${{opt.name}}</span>
          <span class="lic">${{opt.license}}</span>
        </div>
        <p class="opt-desc">${{opt.desc}}</p>
        <div class="clip-list"></div>
      `;
      const clipList = card.querySelector(".clip-list");
      for (const clip of opt.clips) {{
        const btn = document.createElement("button");
        btn.className = "clip-btn";
        const ms = (AUDIO_META[clip.file] || {{}}).duration_ms || 0;
        btn.textContent = `▶ ${{clip.label}} (${{ms}} мс)`;
        btn.addEventListener("click", (e) => {{
          e.stopPropagation();
          playFile(clip.file, 0, 0.95);
          setStatus(`▶ Прослушка сэмпла: [${{role.id}}=${{opt.key}}] ${{clip.label}} (${{clip.file}})`);
        }});
        clipList.appendChild(btn);
      }}
      card.addEventListener("click", () => {{
        selection[role.id] = opt.key;
        activeMode = "enhanced";
        document.getElementById("modeEnhanced").classList.add("active");
        document.getElementById("modeClassic").classList.remove("active");
        renderRoles();
        updateSelectionCode();
        // Play first clip of chosen option as instant confirmation
        if (opt.clips.length) playFile(opt.clips[0].file, 0, 0.92);
        setStatus(`✓ Выбран вариант ${{opt.key}} для "${{role.title}}" — протестируй в песочнице сверху!`);
      }});
      grid.appendChild(card);
    }}
    container.appendChild(sec);
  }}
}}

// Bind Playground interactions
document.querySelectorAll("#navSim .nav-item").forEach(el => {{
  el.addEventListener("mouseenter", () => triggerEvent("nav_hover"));
  el.addEventListener("click", () => triggerEvent(el.dataset.act));
}});

document.querySelectorAll("#mahjongRow .tile-card").forEach(el => {{
  el.addEventListener("mouseenter", () => triggerEvent("card_hover"));
  el.addEventListener("click", () => triggerEvent(el.dataset.locked ? "locked" : "card_click"));
}});

document.querySelectorAll("#tabsRow .tab").forEach(el => {{
  el.addEventListener("mouseenter", () => triggerEvent("hover"));
  el.addEventListener("click", () => {{
    document.querySelectorAll("#tabsRow .tab").forEach(t => t.classList.remove("selected"));
    el.classList.add("selected");
    triggerEvent("tab");
  }});
}});

let toggleState = false;
document.getElementById("demoToggle").addEventListener("mouseenter", () => triggerEvent("hover"));
document.getElementById("demoToggle").addEventListener("click", () => {{
  toggleState = !toggleState;
  const badge = document.getElementById("demoToggleBadge");
  badge.textContent = toggleState ? "ВКЛ" : "ВЫКЛ";
  badge.className = "badge " + (toggleState ? "on" : "off");
  triggerEvent(toggleState ? "toggle_on" : "toggle_off");
}});

const sliderEl = document.getElementById("demoSlider");
sliderEl.addEventListener("input", () => {{
  const val = Number(sliderEl.value);
  document.getElementById("demoSliderVal").textContent = val + "%";
  triggerEvent("slider_tick", val / 100.0);
}});

document.querySelectorAll("[data-ev]").forEach(el => {{
  el.addEventListener("mouseenter", () => triggerEvent(el.dataset.hov || "hover"));
  el.addEventListener("click", () => triggerEvent(el.dataset.ev));
}});

document.getElementById("modeEnhanced").addEventListener("click", () => {{
  activeMode = "enhanced";
  document.getElementById("modeEnhanced").classList.add("active");
  document.getElementById("modeClassic").classList.remove("active");
  setStatus("Режим песочницы: ✨ Расширенный (Гортензия)");
}});

document.getElementById("modeClassic").addEventListener("click", () => {{
  activeMode = "classic";
  document.getElementById("modeClassic").classList.add("active");
  document.getElementById("modeEnhanced").classList.remove("active");
  setStatus("Режим песочницы: 🎵 Классический (оригинальные звуки + живой питч)");
}});

document.getElementById("masterVol").addEventListener("input", (e) => {{
  masterVol = Number(e.target.value);
}});

document.getElementById("copyBtn").addEventListener("click", async () => {{
  const text = document.getElementById("selectionCode").textContent;
  try {{
    await navigator.clipboard.writeText(text);
    setStatus("📋 Скопировано в буфер обмена: " + text);
  }} catch {{
    prompt("Скопируй строку выбора:", text);
  }}
}});

renderRoles();
updateSelectionCode();
</script>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build or audition UI/UX SFX Opus bank for Semitone Resonance."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify manifest and compiled game/gui/sfx/ bank without rebuilding.",
    )
    parser.add_argument(
        "--audition",
        action="store_true",
        help="Generate self-contained offline HTML soundboard for candidate audition.",
    )
    parser.add_argument(
        "--audition-out",
        type=str,
        default=str(PROJECT_ROOT / "tools" / "ui_sfx_audition.html"),
        help="Output path for the audition HTML file.",
    )
    parser.add_argument(
        "--apply-selection",
        type=str,
        default=None,
        help="Apply chosen candidate letters (e.g. 'mahjong=C,bloom_nav=A,...') and build.",
    )
    args = parser.parse_args(argv)

    if args.audition:
        return build_audition(Path(args.audition_out))

    if args.apply_selection:
        apply_selection(args.apply_selection)
        return build_bank()

    if args.check:
        return check_bank()

    return build_bank()


if __name__ == "__main__":
    sys.exit(main())
