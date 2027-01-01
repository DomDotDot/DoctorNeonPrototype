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


def synth_logic_chip_snap() -> np.ndarray:
    """Crisp gold-pin IC socket snap-in click + high electronic lock chirp (~0.20s)."""
    dur = 0.20
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(101)
    pin1 = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t, 0.0003, 0.005) * 0.65
    t2 = np.maximum(0.0, t - 0.018)
    g2 = (t >= 0.018).astype(np.float32)
    pin2 = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t2, 0.0004, 0.007) * g2 * 0.55
    chirp_l = (
        0.45 * np.sin(2 * math.pi * 880.0 * t2) * _env_exp(t2, 0.001, 0.045) * g2
        + 0.30 * np.sin(2 * math.pi * 1318.5 * t2) * _env_exp(t2, 0.001, 0.036) * g2
    )
    chirp_r = (
        0.45 * np.sin(2 * math.pi * 882.0 * t2 + 0.2) * _env_exp(t2, 0.001, 0.045) * g2
        + 0.30 * np.sin(2 * math.pi * 1321.0 * t2) * _env_exp(t2, 0.001, 0.036) * g2
    )
    return _normalize(np.stack([pin1 + pin2 + chirp_l, pin1 + pin2 + chirp_r], axis=-1), peak_db=-3.0)


def synth_logic_chip_eject() -> np.ndarray:
    """Soft reverse unseat click + downward electronic release (~0.18s)."""
    dur = 0.18
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(102)
    click = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t, 0.0004, 0.006) * 0.50
    f = 720.0 * np.exp(-t * 9.0) + 340.0
    p = 2 * math.pi * np.cumsum(f) / SR
    body = 0.42 * np.sin(p) * _env_exp(t, 0.002, 0.055)
    return _normalize(np.stack([click + body, click * 0.92 + body], axis=-1), peak_db=-4.0)


def synth_logic_bus_toggle() -> np.ndarray:
    """Tactile heavy miniature toggle switch clack + short rail pulse (~0.19s)."""
    dur = 0.19
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(103)
    clack = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t, 0.0004, 0.008) * 0.72
    thump = 0.52 * np.sin(2 * math.pi * 220.0 * t) * _env_exp(t, 0.001, 0.028)
    ping = 0.28 * np.sin(2 * math.pi * 1046.5 * t) * _env_exp(t, 0.002, 0.042)
    return _normalize(np.stack([clack + thump + ping, clack + thump + ping * 0.94], axis=-1), peak_db=-3.2)


def synth_logic_phase_switch() -> np.ndarray:
    """Crisp dual-tone electronic relay chirp for Phase A / Phase B toggle (~0.22s)."""
    dur = 0.22
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    t2 = np.maximum(0.0, t - 0.045)
    g2 = (t >= 0.045).astype(np.float32)
    s1 = 0.48 * np.sin(2 * math.pi * 659.25 * t) * _env_exp(t, 0.001, 0.036)
    s2 = 0.52 * np.sin(2 * math.pi * 987.77 * t2) * _env_exp(t2, 0.001, 0.058) * g2
    s2_r = 0.52 * np.sin(2 * math.pi * 990.0 * t2 + 0.2) * _env_exp(t2, 0.001, 0.058) * g2
    return _normalize(np.stack([s1 + s2, s1 + s2_r], axis=-1), peak_db=-3.2)


def synth_logic_cascade_lock() -> np.ndarray:
    """Heavy mechanical bulkhead latch + rising radiant sci-fi lock chord (~0.62s)."""
    dur = 0.62
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(104)
    latch = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t, 0.0008, 0.015) * 0.72
    sub_f = 160.0 * np.exp(-t * 14.0) + 64.0
    sub = 0.55 * np.sin(2 * math.pi * np.cumsum(sub_f) / SR) * _env_exp(t, 0.001, 0.085)

    notes = [(587.33, 0.02, 0.36), (880.0, 0.065, 0.30), (1174.66, 0.11, 0.26), (1760.0, 0.15, 0.16)]
    c_l = np.zeros_like(t)
    c_r = np.zeros_like(t)
    for freq, dly, amp in notes:
        td = np.maximum(0.0, t - dly)
        g = (t >= dly).astype(np.float32)
        env = _env_exp(td, 0.006, 0.20) * g
        c_l += amp * np.sin(2 * math.pi * freq * td) * env
        c_r += amp * np.sin(2 * math.pi * (freq * 1.0025) * td + 0.25) * env
    return _normalize(np.stack([latch + sub + c_l, latch + sub + c_r], axis=-1), peak_db=-1.6)


def synth_logic_short_circuit() -> np.ndarray:
    """Aggressive short-circuit electric arc + dissonant penalty buzz (~0.54s)."""
    dur = 0.54
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(105)
    n_l = rng.standard_normal(len(t)).astype(np.float32)
    n_r = rng.standard_normal(len(t)).astype(np.float32)
    arc = np.abs(np.sin(2 * math.pi * 72.0 * t) * np.sin(2 * math.pi * 163.0 * t))
    sp_l = n_l * (0.30 + 0.70 * arc) * _env_exp(t, 0.002, 0.16)
    sp_r = n_r * (0.30 + 0.70 * arc) * _env_exp(t, 0.002, 0.16)

    # Harsh tritone buzzer dropping slightly
    f1 = 235.0 * np.exp(-t * 2.5) + 120.0
    f2 = 332.0 * np.exp(-t * 2.5) + 168.0
    p1 = 2 * math.pi * np.cumsum(f1) / SR
    p2 = 2 * math.pi * np.cumsum(f2) / SR
    buzz = (0.42 * np.tanh(2.5 * np.sin(p1)) + 0.30 * np.tanh(2.0 * np.sin(p2))) * _env_exp(t, 0.003, 0.24)
    return _normalize(np.stack([sp_l * 0.72 + buzz, sp_r * 0.72 + buzz], axis=-1), peak_db=-1.2)


def synth_logic_alarm_start() -> np.ndarray:
    """Atmospheric dual-pulse Nexus 90s emergency overload klaxon (~0.88s)."""
    dur = 0.88
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    s_l = np.zeros_like(t)
    s_r = np.zeros_like(t)
    for start in (0.0, 0.36):
        td = np.maximum(0.0, t - start)
        g = ((t >= start) & (t < start + 0.30)).astype(np.float32)
        env = np.clip(td / 0.015, 0.0, 1.0) * np.clip((0.30 - td) / 0.045, 0.0, 1.0) * g
        freq = 540.0 - 95.0 * np.clip(td / 0.28, 0.0, 1.0)
        ph = 2 * math.pi * np.cumsum(freq) / SR
        wave_l = (0.55 * np.tanh(1.6 * np.sin(ph)) + 0.22 * np.sin(2.0 * ph)) * env
        wave_r = (0.55 * np.tanh(1.6 * np.sin(ph * 1.003 + 0.18)) + 0.22 * np.sin(2.0 * ph)) * env
        s_l += wave_l
        s_r += wave_r
    return _normalize(np.stack([s_l, s_r], axis=-1), peak_db=-2.2)


def synth_hyd_valve_pump() -> np.ndarray:
    """Short pressurized hydraulic servo impulse (~0.26s)."""
    dur = 0.26
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    f = 105.0 + 75.0 * np.clip(t / 0.20, 0.0, 1.0)
    ph = 2 * math.pi * np.cumsum(f) / SR
    hum = (0.50 * np.sin(ph) + 0.25 * np.sin(2.0 * ph) + 0.14 * np.sin(3.0 * ph)) * _env_exp(t, 0.015, 0.12)
    rng = np.random.default_rng(201)
    air = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t, 0.010, 0.09) * 0.18
    return _normalize(np.stack([hum + air, hum * 0.96 + air], axis=-1), peak_db=-4.5)


def synth_hyd_valve_vent() -> np.ndarray:
    """Crisp high-pressure steam vent hiss (~0.30s)."""
    dur = 0.30
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(202)
    n_l = rng.standard_normal(len(t)).astype(np.float32)
    n_r = rng.standard_normal(len(t)).astype(np.float32)
    # Simple high-pass difference for crisp steam hiss
    hp_l = np.diff(n_l, prepend=0.0) * _env_exp(t, 0.008, 0.13)
    hp_r = np.diff(n_r, prepend=0.0) * _env_exp(t, 0.008, 0.13)
    whistle = 0.14 * np.sin(2 * math.pi * (1650.0 - 450.0 * t) * t) * _env_exp(t, 0.005, 0.09)
    return _normalize(np.stack([hp_l * 0.65 + whistle, hp_r * 0.65 + whistle], axis=-1), peak_db=-4.5)


def synth_hyd_damper_engage() -> np.ndarray:
    """Heavy pneumatic friction damper lock clunk (~0.22s)."""
    dur = 0.22
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(203)
    clack = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t, 0.0006, 0.012) * 0.65
    f = 180.0 * np.exp(-t * 16.0) + 68.0
    thud = 0.62 * np.sin(2 * math.pi * np.cumsum(f) / SR) * _env_exp(t, 0.001, 0.065)
    lock = 0.26 * np.sin(2 * math.pi * 520.0 * t) * _env_exp(t, 0.002, 0.040)
    return _normalize(np.stack([clack + thud + lock, clack + thud + lock * 0.94], axis=-1), peak_db=-3.2)


def synth_hyd_damper_overheat() -> np.ndarray:
    """Thermal steam whistle + descending cutout beep (~0.52s)."""
    dur = 0.52
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(204)
    steam = np.diff(rng.standard_normal(len(t)).astype(np.float32), prepend=0.0) * _env_exp(t, 0.01, 0.22) * 0.48
    f = 1280.0 * np.exp(-t * 3.5) + 420.0
    beep = 0.42 * np.sin(2 * math.pi * np.cumsum(f) / SR) * _env_exp(t, 0.003, 0.18)
    return _normalize(np.stack([steam + beep, steam * 0.92 + beep], axis=-1), peak_db=-2.2)


def synth_hyd_stage_lock() -> np.ndarray:
    """Satisfying hydraulic seal lock + bright harmonic chime (~0.56s)."""
    dur = 0.56
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(205)
    detent = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t, 0.0008, 0.014) * 0.60
    sub = 0.48 * np.sin(2 * math.pi * 120.0 * t) * _env_exp(t, 0.002, 0.075)
    s_l = np.zeros_like(t)
    s_r = np.zeros_like(t)
    for freq, dly, amp in ((523.25, 0.015, 0.36), (783.99, 0.055, 0.32), (1046.5, 0.095, 0.28)):
        td = np.maximum(0.0, t - dly)
        g = (t >= dly).astype(np.float32)
        env = _env_exp(td, 0.005, 0.20) * g
        s_l += amp * np.sin(2 * math.pi * freq * td) * env
        s_r += amp * np.sin(2 * math.pi * (freq * 1.003) * td + 0.2) * env
    return _normalize(np.stack([detent + sub + s_l, detent + sub + s_r], axis=-1), peak_db=-1.8)


def synth_hyd_shock_warn() -> np.ndarray:
    """Urgent dual pipe-hammer warning ping before Stage 3 hydraulic shock (~0.58s)."""
    dur = 0.58
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    out_l = np.zeros_like(t)
    out_r = np.zeros_like(t)
    for start, f0 in ((0.0, 880.0), (0.24, 1174.66)):
        td = np.maximum(0.0, t - start)
        g = (t >= start).astype(np.float32)
        env = _env_exp(td, 0.002, 0.095) * g
        pipe = (0.55 * np.sin(2 * math.pi * f0 * td) + 0.28 * np.sin(2 * math.pi * (f0 * 1.505) * td)) * env
        knock = 0.45 * np.sin(2 * math.pi * 145.0 * td) * _env_exp(td, 0.001, 0.035) * g
        out_l += pipe + knock
        out_r += pipe * 0.96 + knock
    return _normalize(np.stack([out_l, out_r], axis=-1), peak_db=-1.8)


def synth_hyd_glass_creak() -> np.ndarray:
    """Sharp tense glass micro-fracture stress tick (~0.24s)."""
    dur = 0.24
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(207)
    # High crystalline stress partials (2.8kHz, 4.1kHz, 5.7kHz)
    s_l = np.zeros_like(t)
    s_r = np.zeros_like(t)
    for dly, amp in ((0.0, 0.85), (0.048, 0.55), (0.085, 0.35)):
        td = np.maximum(0.0, t - dly)
        g = (t >= dly).astype(np.float32)
        env = _env_exp(td, 0.0005, 0.022) * g
        cr = (
            0.45 * np.sin(2 * math.pi * 2840.0 * td)
            + 0.35 * np.sin(2 * math.pi * 4120.0 * td + 0.6)
            + 0.25 * np.sin(2 * math.pi * 5680.0 * td + 1.2)
        ) * env * amp
        s_l += cr
        s_r += cr * 0.93
    snap = np.diff(rng.standard_normal(len(t)).astype(np.float32), prepend=0.0) * _env_exp(t, 0.0003, 0.009) * 0.45
    return _normalize(np.stack([s_l + snap, s_r + snap], axis=-1), peak_db=-2.0)


def synth_hyd_glass_shatter() -> np.ndarray:
    """Visceral crimson ampoule glass shatter + steel jaws slamming shut (~0.88s)."""
    dur = 0.88
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(208)

    # Heavy steel clamp crunch impact
    slam_f = 165.0 * np.exp(-t * 16.0) + 46.0
    slam = 0.62 * np.sin(2 * math.pi * np.cumsum(slam_f) / SR) * _env_exp(t, 0.001, 0.10)
    burst_l = np.diff(rng.standard_normal(len(t)).astype(np.float32), prepend=0.0) * _env_exp(t, 0.001, 0.14) * 0.72
    burst_r = np.diff(rng.standard_normal(len(t)).astype(np.float32), prepend=0.0) * _env_exp(t, 0.001, 0.14) * 0.72

    # Cascading glass shard tinkles (18 scattered crystalline pings)
    shards_l = np.zeros_like(t)
    shards_r = np.zeros_like(t)
    for idx in range(18):
        dly = 0.008 + float(rng.uniform(0.0, 0.42))
        freq = float(rng.uniform(2400.0, 7200.0))
        pan = float(rng.uniform(0.2, 0.8))
        td = np.maximum(0.0, t - dly)
        g = (t >= dly).astype(np.float32)
        ping = np.sin(2 * math.pi * freq * td) * _env_exp(td, 0.0004, 0.045) * g * 0.22
        shards_l += ping * (1.0 - pan)
        shards_r += ping * pan

    return _normalize(np.stack([slam + burst_l + shards_l, slam + burst_r + shards_r], axis=-1), peak_db=-1.0)


def synth_hyd_clamp_release() -> np.ndarray:
    """Satisfying full pressure blowdown steam hiss + heavy jaws opening + resolve chord (~1.15s)."""
    dur = 1.15
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(209)

    # Long hydraulic steam blowdown hiss
    hiss_l = np.diff(rng.standard_normal(len(t)).astype(np.float32), prepend=0.0) * _env_exp(t, 0.025, 0.36) * 0.55
    hiss_r = np.diff(rng.standard_normal(len(t)).astype(np.float32), prepend=0.0) * _env_exp(t, 0.025, 0.36) * 0.55

    # Mechanical jaw unlatch clunk at t=0.14s
    t1 = np.maximum(0.0, t - 0.14)
    g1 = (t >= 0.14).astype(np.float32)
    unlatch = 0.55 * np.sin(2 * math.pi * 135.0 * t1) * _env_exp(t1, 0.002, 0.07) * g1

    # Warm scientific completion chord at t=0.22s (D5 - A5 - C#6 - F#6)
    tc = np.maximum(0.0, t - 0.22)
    gc = (t >= 0.22).astype(np.float32)
    c_l = np.zeros_like(t)
    c_r = np.zeros_like(t)
    for freq, amp in ((587.33, 0.32), (880.0, 0.26), (1108.73, 0.20), (1479.98, 0.16)):
        env = _env_exp(tc, 0.025, 0.38) * gc
        c_l += amp * np.sin(2 * math.pi * freq * tc) * env
        c_r += amp * np.sin(2 * math.pi * (freq * 1.0025) * tc + 0.25) * env

    return _normalize(np.stack([hiss_l + unlatch + c_l, hiss_r + unlatch + c_r], axis=-1), peak_db=-1.5)


def synth_gameover_sting() -> np.ndarray:
    """Haunting Semitone Resonance Game Over sting (~2.60s): deep sub-impact + crystalline E4/F4 minor-second decay."""
    dur = 2.60
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)

    # 1. Soft cinematic sub-drop impact (82 Hz -> 41 Hz E1)
    sub_f = 82.41 * np.exp(-t * 2.2) + 41.20
    sub_p = 2 * math.pi * np.cumsum(sub_f) / SR
    sub = 0.42 * np.sin(sub_p) * _env_exp(t, 0.018, 0.72)

    # 2. Glassy dissonant semitone chord: B2 (123.47), E3 (164.81), E4 (329.63), F4 (349.23 — the semitone!), B4 (493.88)
    partials = [
        (123.47, 0.00, 0.28, 1.30),
        (164.81, 0.02, 0.24, 1.20),
        (329.63, 0.05, 0.26, 1.05),
        (349.23, 0.14, 0.24, 0.98),  # Semitone tension entrance!
        (493.88, 0.08, 0.14, 0.82),
        (659.25, 0.06, 0.09, 0.55),
    ]
    c_l = np.zeros_like(t)
    c_r = np.zeros_like(t)
    for freq, dly, amp, dec in partials:
        td = np.maximum(0.0, t - dly)
        g = (t >= dly).astype(np.float32)
        env = _env_exp(td, 0.035, dec) * g
        # Subtle slow cold shimmer detuning
        c_l += amp * (np.sin(2 * math.pi * freq * td) + 0.18 * np.sin(2 * math.pi * (freq * 2.0) * td)) * env
        c_r += amp * (np.sin(2 * math.pi * (freq * 1.0022) * td + 0.35) + 0.18 * np.sin(2 * math.pi * (freq * 2.001) * td)) * env

    # 3. Delicate fading flatline high sine whisper (880 Hz -> silent)
    t_fl = np.maximum(0.0, t - 0.35)
    g_fl = (t >= 0.35).astype(np.float32)
    flat = 0.045 * np.sin(2 * math.pi * 659.25 * t_fl) * _env_exp(t_fl, 0.12, 0.95) * g_fl

    return _normalize(np.stack([sub + c_l + flat, sub + c_r + flat], axis=-1), peak_db=-2.8)


# Standard ITU-T DTMF dual-tone frequencies for realistic physical security keypads
_DTMF_FREQS = {
    "1": (697.0, 1209.0),
    "2": (697.0, 1336.0),
    "3": (697.0, 1477.0),
    "4": (770.0, 1209.0),
    "5": (770.0, 1336.0),
    "6": (770.0, 1477.0),
    "7": (852.0, 1209.0),
    "8": (852.0, 1336.0),
    "9": (852.0, 1477.0),
    "0": (941.0, 1336.0),
}


def _make_keypad_digit_synth(digit: str):
    f_lo, f_hi = _DTMF_FREQS[digit]
    seed = 300 + int(digit)

    def _synth() -> np.ndarray:
        dur = 0.135
        t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
        rng = np.random.default_rng(seed)
        # Crisp tactile mechanical keycap switch click + subtle bottom-out thock
        click = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t, 0.0003, 0.0045) * 0.62
        thock = 0.38 * np.sin(2 * math.pi * 175.0 * t) * _env_exp(t, 0.0008, 0.016)
        # Subtle clean security-lock DTMF dual-tone beep
        env = _env_exp(t, 0.002, 0.048)
        tone_l = 0.34 * (np.sin(2 * math.pi * f_lo * t) + 0.85 * np.sin(2 * math.pi * f_hi * t)) * env
        tone_r = 0.34 * (np.sin(2 * math.pi * (f_lo * 1.001) * t + 0.12) + 0.85 * np.sin(2 * math.pi * f_hi * t)) * env
        return _normalize(np.stack([click + thock + tone_l, click + thock + tone_r], axis=-1), peak_db=-4.5)

    return _synth


def synth_keypad_clr() -> np.ndarray:
    """Crisp mechanical keycap click + short descending clear blip (~0.17s)."""
    dur = 0.17
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(311)
    click = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t, 0.0004, 0.0055) * 0.58
    f = 680.0 * np.exp(-t * 10.5) + 320.0
    p = 2 * math.pi * np.cumsum(f) / SR
    blip = 0.42 * np.sin(p) * _env_exp(t, 0.002, 0.055)
    return _normalize(np.stack([click + blip, click * 0.94 + blip], axis=-1), peak_db=-4.0)


def synth_keypad_ok() -> np.ndarray:
    """Firm mechanical keycap click + clean confirmation relay chirp (~0.16s)."""
    dur = 0.16
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(312)
    click = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t, 0.0004, 0.006) * 0.65
    thock = 0.45 * np.sin(2 * math.pi * 155.0 * t) * _env_exp(t, 0.001, 0.022)
    chirp = 0.36 * np.sin(2 * math.pi * 1046.5 * t) * _env_exp(t, 0.002, 0.048)
    return _normalize(np.stack([click + thock + chirp, click + thock + chirp * 0.95], axis=-1), peak_db=-3.8)


def synth_keypad_grant() -> np.ndarray:
    """Security access granted dual chime + heavy electromagnetic deadbolt unlatch (~0.62s)."""
    dur = 0.62
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(313)
    # Dual bright access beep: B5 (987.77) -> E6 (1318.51)
    b1 = 0.44 * np.sin(2 * math.pi * 987.77 * t) * _env_exp(t, 0.002, 0.055) * (t < 0.095).astype(np.float32)
    t2 = np.maximum(0.0, t - 0.095)
    g2 = (t >= 0.095).astype(np.float32)
    b2_l = 0.48 * np.sin(2 * math.pi * 1318.51 * t2) * _env_exp(t2, 0.002, 0.14) * g2
    b2_r = 0.48 * np.sin(2 * math.pi * 1321.0 * t2 + 0.2) * _env_exp(t2, 0.002, 0.14) * g2
    # Heavy magnetic deadbolt slide + clunk at t=0.17s
    t3 = np.maximum(0.0, t - 0.17)
    g3 = (t >= 0.17).astype(np.float32)
    clack = rng.standard_normal(len(t)).astype(np.float32) * _env_exp(t3, 0.0008, 0.016) * g3 * 0.72
    bolt = 0.62 * np.sin(2 * math.pi * 115.0 * t3) * _env_exp(t3, 0.001, 0.065) * g3
    return _normalize(np.stack([b1 + b2_l + clack + bolt, b1 + b2_r + clack + bolt], axis=-1), peak_db=-1.8)


def synth_keypad_deny() -> np.ndarray:
    """Harsh dual-pulse electronic security denial buzzer (~0.42s)."""
    dur = 0.42
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)
    out_l = np.zeros_like(t)
    out_r = np.zeros_like(t)
    for start in (0.0, 0.18):
        td = np.maximum(0.0, t - start)
        g = ((t >= start) & (t < start + 0.14)).astype(np.float32)
        env = np.clip(td / 0.004, 0.0, 1.0) * np.clip((0.14 - td) / 0.015, 0.0, 1.0) * g
        b = (0.48 * np.tanh(2.4 * np.sin(2 * math.pi * 185.0 * td)) + 0.30 * np.tanh(2.0 * np.sin(2 * math.pi * 262.0 * td))) * env
        out_l += b
        out_r += b * 0.96
    return _normalize(np.stack([out_l, out_r], axis=-1), peak_db=-2.2)


def main() -> None:
    import sys
    _ensure_ffmpeg()
    prefix = ""
    if "--prefix" in sys.argv:
        idx = sys.argv.index("--prefix")
        if idx + 1 < len(sys.argv):
            prefix = sys.argv[idx + 1]
    generators = {
        "gen_telegraph.opus": synth_gen_telegraph,
        "gen_perfect.opus": synth_gen_perfect,
        "gen_good.opus": synth_gen_good,
        "gen_miss.opus": synth_gen_miss,
        "gen_tumbler_up.opus": synth_gen_tumbler_up,
        "gen_tumbler_down.opus": synth_gen_tumbler_down,
        "gen_complete.opus": synth_gen_complete,
        "logic_chip_snap.opus": synth_logic_chip_snap,
        "logic_chip_eject.opus": synth_logic_chip_eject,
        "logic_bus_toggle.opus": synth_logic_bus_toggle,
        "logic_phase_switch.opus": synth_logic_phase_switch,
        "logic_cascade_lock.opus": synth_logic_cascade_lock,
        "logic_short_circuit.opus": synth_logic_short_circuit,
        "logic_alarm_start.opus": synth_logic_alarm_start,
        "hyd_valve_pump.opus": synth_hyd_valve_pump,
        "hyd_valve_vent.opus": synth_hyd_valve_vent,
        "hyd_damper_engage.opus": synth_hyd_damper_engage,
        "hyd_damper_overheat.opus": synth_hyd_damper_overheat,
        "hyd_stage_lock.opus": synth_hyd_stage_lock,
        "hyd_shock_warn.opus": synth_hyd_shock_warn,
        "hyd_glass_creak.opus": synth_hyd_glass_creak,
        "hyd_glass_shatter.opus": synth_hyd_glass_shatter,
        "hyd_clamp_release.opus": synth_hyd_clamp_release,
        "gameover_sting.opus": synth_gameover_sting,
        "keypad_clr.opus": synth_keypad_clr,
        "keypad_ok.opus": synth_keypad_ok,
        "keypad_grant.opus": synth_keypad_grant,
        "keypad_deny.opus": synth_keypad_deny,
    }
    for _d in _DTMF_FREQS:
        generators[f"keypad_d{_d}.opus"] = _make_keypad_digit_synth(_d)
    for filename, fn in generators.items():
        if prefix and not filename.startswith(prefix):
            continue
        stereo = fn()
        out_path = OUT_DIR / filename
        _save_opus(stereo, out_path)
        print(f"[OK] {out_path.relative_to(PROJECT_ROOT)} ({out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
