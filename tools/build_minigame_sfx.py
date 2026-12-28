#!/usr/bin/env python3
"""
Procedural Minigame SFX Generator for The Brightest Neon - Semitone Resonance.

Generates clean, normalized 48 kHz stereo .opus sound effects for Chapter 5
Nexus minigames into `game/gui/minigames/sfx/` (included in base distributions
without interfering with `game/gui/sfx/` UI SFX bank validation).

Usage:
    python tools/build_minigame_sfx.py
"""

from __future__ import annotations

import math
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

SR = 48000
PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = PROJECT_ROOT / "game" / "gui" / "minigames" / "sfx"


def _ensure_ffmpeg() -> None:
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("ffmpeg is required in PATH to encode .opus files.")


def _env_exp(t: np.ndarray, attack: float, decay: float) -> np.ndarray:
    a = np.clip(t / max(attack, 1e-5), 0.0, 1.0)
    d = np.exp(-np.maximum(0.0, t - attack) / max(decay, 1e-5))
    return a * d


def _normalize(stereo: np.ndarray, peak_db: float = -2.0) -> np.ndarray:
    peak = float(np.max(np.abs(stereo))) + 1e-9
    target = 10.0 ** (peak_db / 20.0)
    out = stereo * (target / peak)
    # Soft safety fade on very last 5 ms to prevent click
    fade_n = min(int(SR * 0.005), out.shape[0])
    if fade_n > 0:
        fade = np.linspace(1.0, 0.0, fade_n, dtype=np.float32)[:, None]
        out[-fade_n:] *= fade
    return np.clip(out, -0.99, 0.99)


def _save_opus(stereo: np.ndarray, out_path: Path, bitrate: str = "96k") -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(stereo, -1.0, 1.0) * 32767.0).astype(np.int16)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        wav_path = Path(tmp.name)
    try:
        with wave.open(str(wav_path), "wb") as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(SR)
            wf.writeframes(pcm.tobytes())
        cmd = [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(wav_path),
            "-c:a",
            "libopus",
            "-b:a",
            bitrate,
            "-vbr",
            "on",
            str(out_path),
        ]
        subprocess.run(cmd, check=True)
    finally:
        if wav_path.exists():
            wav_path.unlink()


def synth_gen_telegraph() -> np.ndarray:
    """Crisp metallic DbD-style warning ping (~0.34s) before Classic skill check."""
    dur = 0.34
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    # Metallic bell partial ratios (non-integer upper shimmer for unmistakable telegraph)
    f0 = 1174.66  # D6
    s_l = (
        0.55 * np.sin(2 * math.pi * f0 * t) * _env_exp(t, 0.002, 0.095)
        + 0.30 * np.sin(2 * math.pi * (f0 * 2.004) * t) * _env_exp(t, 0.001, 0.055)
        + 0.20 * np.sin(2 * math.pi * (f0 * 2.756) * t) * _env_exp(t, 0.001, 0.032)
        + 0.16 * np.sin(2 * math.pi * (f0 * 0.5) * t) * _env_exp(t, 0.003, 0.110)
    )
    s_r = (
        0.55 * np.sin(2 * math.pi * (f0 * 1.002) * t + 0.15) * _env_exp(t, 0.002, 0.095)
        + 0.30 * np.sin(2 * math.pi * (f0 * 1.997) * t) * _env_exp(t, 0.001, 0.055)
        + 0.20 * np.sin(2 * math.pi * (f0 * 2.764) * t) * _env_exp(t, 0.001, 0.032)
        + 0.16 * np.sin(2 * math.pi * (f0 * 0.5) * t) * _env_exp(t, 0.003, 0.110)
    )
    # Crisp striker click
    rng = np.random.default_rng(11)
    click = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t, 0.0004, 0.004) * 0.35
    return _normalize(np.stack([s_l + click, s_r + click], axis=-1), peak_db=-3.0)


def synth_gen_perfect() -> np.ndarray:
    """Rewarding crystalline-electric Great Skill Check chord + relay snap (~0.50s)."""
    dur = 0.50
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    # Bright major-9th crystalline power surge: F#5 -> C#6 -> G#6
    freqs = [(739.99, 0.45, 0.16), (1108.73, 0.38, 0.14), (1479.98, 0.28, 0.12), (2217.46, 0.16, 0.09)]
    s_l = np.zeros_like(t)
    s_r = np.zeros_like(t)
    for idx, (f, amp, dec) in enumerate(freqs):
        delay = idx * 0.012
        td = np.maximum(0.0, t - delay)
        gate = (t >= delay).astype(np.float32)
        env = _env_exp(td, 0.002, dec) * gate
        s_l += amp * np.sin(2 * math.pi * f * td) * env
        s_r += amp * np.sin(2 * math.pi * (f * 1.003) * td + 0.25) * env
    # Punchy sub-thump + crisp contact snap
    sub_f = 150.0 * np.exp(-t * 18.0) + 58.0
    sub_phase = 2 * math.pi * np.cumsum(sub_f) / SR
    sub = 0.45 * np.sin(sub_phase) * _env_exp(t, 0.001, 0.055)
    rng = np.random.default_rng(22)
    snap = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t, 0.0005, 0.007) * 0.40
    return _normalize(np.stack([s_l + sub + snap, s_r + sub + snap], axis=-1), peak_db=-1.5)


def synth_gen_good() -> np.ndarray:
    """Tactile mechanical relay click + mild confirmation pulse (~0.24s)."""
    dur = 0.24
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(33)
    click = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t, 0.0005, 0.009) * 0.55
    body = (
        0.50 * np.sin(2 * math.pi * 440.0 * t) * _env_exp(t, 0.002, 0.065)
        + 0.28 * np.sin(2 * math.pi * 659.25 * t) * _env_exp(t, 0.002, 0.050)
        + 0.35 * np.sin(2 * math.pi * 165.0 * t) * _env_exp(t, 0.001, 0.032)
    )
    return _normalize(np.stack([body + click, body * 0.96 + click], axis=-1), peak_db=-3.5)


def synth_gen_miss() -> np.ndarray:
    """Harsh electric short-circuit arc burst + power sag clunk (~0.56s)."""
    dur = 0.56
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(44)
    # Crackling electrical spark noise modulated by jagged 60Hz/110Hz arcs
    noise = rng.standard_normal(len(t)).astype(np.float32)
    crackle = np.abs(np.sin(2 * math.pi * 58.0 * t) * np.sin(2 * math.pi * 137.0 * t + 0.7))
    spark_l = noise * (0.35 + 0.65 * crackle) * _env_exp(t, 0.002, 0.14)
    noise_r = rng.standard_normal(len(t)).astype(np.float32)
    spark_r = noise_r * (0.35 + 0.65 * crackle) * _env_exp(t, 0.002, 0.14)

    # Sawtooth-like power sag buzz dropping from 195Hz -> 62Hz
    freq = 195.0 * np.exp(-t * 4.2) + 55.0
    phase = 2 * math.pi * np.cumsum(freq) / SR
    buzz = (
        0.48 * np.tanh(2.4 * np.sin(phase))
        + 0.24 * np.sin(phase * 1.51)
    ) * _env_exp(t, 0.003, 0.22)

    # Heavy mechanical recoil thud
    thud_f = 130.0 * np.exp(-t * 20.0) + 42.0
    thud = 0.65 * np.sin(2 * math.pi * np.cumsum(thud_f) / SR) * _env_exp(t, 0.001, 0.09)
    return _normalize(np.stack([spark_l * 0.75 + buzz + thud, spark_r * 0.75 + buzz + thud], axis=-1), peak_db=-1.0)


def synth_gen_tumbler_up() -> np.ndarray:
    """Heavy industrial breaker switch engagement + rising capacitor charge (~0.44s)."""
    dur = 0.44
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(55)
    # Dual mechanical thunk (t=0.00 and t=0.045s)
    clack1 = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t, 0.0005, 0.010) * 0.70
    t2 = np.maximum(0.0, t - 0.045)
    g2 = (t >= 0.045).astype(np.float32)
    clack2 = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t2, 0.0005, 0.014) * g2 * 0.85
    thump = 0.60 * np.sin(2 * math.pi * 110.0 * t2) * _env_exp(t2, 0.001, 0.045) * g2

    # Rising clean power-rail whine (240Hz -> 720Hz)
    whine_f = 240.0 + 480.0 * np.clip(t2 / 0.30, 0.0, 1.0) ** 1.2
    whine_p = 2 * math.pi * np.cumsum(whine_f) / SR
    whine_env = _env_exp(t2, 0.02, 0.16) * g2
    whine_l = 0.32 * (np.sin(whine_p) + 0.4 * np.sin(2.0 * whine_p)) * whine_env
    whine_r = 0.32 * (np.sin(whine_p * 1.002 + 0.2) + 0.4 * np.sin(2.0 * whine_p)) * whine_env
    return _normalize(np.stack([clack1 + clack2 + thump + whine_l, clack1 + clack2 + thump + whine_r], axis=-1), peak_db=-1.5)


def synth_gen_tumbler_down() -> np.ndarray:
    """Violent tripped circuit-breaker snap-off + power-down groan (~0.50s)."""
    dur = 0.50
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(66)
    clack = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t, 0.0006, 0.018) * 0.85
    # Heavy descending power drop (420Hz -> 78Hz)
    drop_f = 420.0 * np.exp(-t * 5.2) + 65.0
    drop_p = 2 * math.pi * np.cumsum(drop_f) / SR
    drop = (0.55 * np.tanh(1.8 * np.sin(drop_p)) + 0.25 * np.sin(drop_p * 0.5)) * _env_exp(t, 0.003, 0.24)
    # Metallic rattle echo at 0.06s
    t2 = np.maximum(0.0, t - 0.06)
    g2 = (t >= 0.06).astype(np.float32)
    rattle = 0.40 * np.sin(2 * math.pi * 190.0 * t2) * _env_exp(t2, 0.001, 0.04) * g2
    return _normalize(np.stack([clack + drop + rattle, clack * 0.9 + drop + rattle], axis=-1), peak_db=-1.2)


def synth_gen_complete() -> np.ndarray:
    """Satisfying generator online surge + floodlight relay + resonant chord (~1.25s)."""
    dur = 1.25
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(77)

    # Heavy final lock relay clack
    clack = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t, 0.001, 0.020) * 0.65
    # Turbine spin-up sweep (95Hz -> 329.63Hz E4)
    turb_f = 95.0 + 234.63 * (1.0 - np.exp(-t * 3.8))
    turb_p = 2 * math.pi * np.cumsum(turb_f) / SR
    turb = (0.36 * np.sin(turb_p) + 0.20 * np.sin(2.0 * turb_p) + 0.12 * np.sin(3.0 * turb_p)) * _env_exp(t, 0.04, 0.55)

    # Bright power-online chord at t=0.14s: C5 - G5 - B5 - D6 (twilight sci-fi resolve)
    tc = np.maximum(0.0, t - 0.14)
    gc = (t >= 0.14).astype(np.float32)
    chord_l = np.zeros_like(t)
    chord_r = np.zeros_like(t)
    for f, amp in [(523.25, 0.34), (783.99, 0.28), (987.77, 0.22), (1174.66, 0.18)]:
        env = _env_exp(tc, 0.025, 0.42) * gc
        chord_l += amp * np.sin(2 * math.pi * f * tc) * env
        chord_r += amp * np.sin(2 * math.pi * (f * 1.0025) * tc + 0.3) * env

    return _normalize(np.stack([clack + turb + chord_l, clack + turb + chord_r], axis=-1), peak_db=-1.5)


def main() -> None:
    _ensure_ffmpeg()
    generators = {
        "gen_telegraph.opus": synth_gen_telegraph,
        "gen_perfect.opus": synth_gen_perfect,
        "gen_good.opus": synth_gen_good,
        "gen_miss.opus": synth_gen_miss,
        "gen_tumbler_up.opus": synth_gen_tumbler_up,
        "gen_tumbler_down.opus": synth_gen_tumbler_down,
        "gen_complete.opus": synth_gen_complete,
    }
    for filename, fn in generators.items():
        stereo = fn()
        out_path = OUT_DIR / filename
        _save_opus(stereo, out_path)
        print(f"[OK] {out_path.relative_to(PROJECT_ROOT)} ({out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
