"""Mix VO + whisper-soft 1800 Hz low-passed CC0 ambient drone (sidechain ducked) + soft transition swells -> -14.8 LUFS WAV."""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
import soxr
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfiltfilt

SR = 48000


def to_stereo(x: np.ndarray, src_sr: int) -> np.ndarray:
    if src_sr != SR:
        x = soxr.resample(x, src_sr, SR)
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    elif x.shape[1] == 1:
        x = np.repeat(x, 2, axis=1)
    elif x.shape[1] > 2:
        x = x[:, :2]
    return x.astype(np.float32)


def soft_compress(x: np.ndarray, thr: float = 0.22, ratio: float = 3.5) -> np.ndarray:
    mono = np.max(np.abs(x), axis=1)
    env = uniform_filter1d(mono.astype(np.float64), size=int(0.015 * SR), mode="nearest")
    gain = np.ones_like(env)
    over = env > thr
    gain[over] = (thr + (env[over] - thr) / ratio) / (env[over] + 1e-8)
    return (x * gain[:, None]).astype(np.float32)


def simple_room(x: np.ndarray, mix: float = 0.07) -> np.ndarray:
    out = x.copy()
    for d_ms, dec in ((13, 0.28), (21, 0.20), (34, 0.14), (47, 0.09)):
        d = int(d_ms * SR / 1000)
        if d < len(x):
            out[d:] += x[:-d] * dec * mix * 3.0
    return out


def measure_peak_s(x: np.ndarray) -> float:
    mono = np.mean(x, axis=1) if x.ndim > 1 else x
    rms2 = uniform_filter1d(mono.astype(np.float64) ** 2, size=max(1, int(0.005 * SR)), mode="constant")
    return float(int(np.argmax(rms2)) / SR)


def place_at_peak(mix: np.ndarray, sfx: np.ndarray, target_t: float, peak_s: float, gain: float):
    start_idx = int(round((target_t - peak_s) * SR))
    src_start = max(0, -start_idx)
    start_idx = max(0, start_idx)
    if src_start >= len(sfx) or start_idx >= len(mix):
        return
    n = min(len(sfx) - src_start, len(mix) - start_idx)
    seg = sfx[src_start : src_start + n] * gain
    fn = min(int(0.04 * SR), n // 2)
    if fn > 1:
        seg[-fn:] *= np.linspace(1.0, 0.0, fn)[:, None]
    mix[start_idx : start_idx + n] += seg


def mix_episode(base_dir: Path, beat_sheet_path: Path, manifest_path: Path, vo_path: Path, out_wav: Path):
    beat_sheet = json.loads(beat_sheet_path.read_text(encoding="utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    total_s = float(beat_sheet["total_duration"])
    n_samples = int(round(total_s * SR))

    vo_raw, vo_sr = sf.read(vo_path, dtype="float32")
    vo_st = to_stereo(vo_raw, vo_sr)
    vo_st = vo_st / (np.max(np.abs(vo_st)) + 1e-6) * 0.85
    vo_st = simple_room(soft_compress(vo_st, thr=0.22, ratio=3.5), mix=0.07)
    vo_buf = np.zeros((n_samples, 2), dtype=np.float32)
    vn = min(n_samples, len(vo_st))
    vo_buf[:vn] = vo_st[:vn]

    vo_mono = np.max(np.abs(vo_buf), axis=1)
    vo_env = uniform_filter1d(vo_mono.astype(np.float64), size=int(0.25 * SR), mode="nearest")
    vo_env = np.clip(vo_env / (np.percentile(vo_env, 95) + 1e-6), 0.0, 1.0)
    active = vo_mono > 0.02
    vo_rms = float(np.sqrt(np.mean(vo_buf[active] ** 2))) if np.any(active) else 0.10

    amb_raw, amb_sr = sf.read(base_dir / manifest["ambient"]["file"], dtype="float32")
    amb_st = to_stereo(amb_raw, amb_sr)
    trim = min(int(1.5 * SR), len(amb_st) // 6)
    core = amb_st[trim : len(amb_st) - trim]
    xf = min(int(2.5 * SR), len(core) // 3)
    step = len(core) - xf
    amb_bed = np.zeros((n_samples, 2), dtype=np.float32)
    pos, first = 0, True
    while pos < n_samples:
        take = min(len(core), n_samples - pos)
        chunk = core[:take].copy()
        if not first and xf > 1:
            fi_n = min(xf, take)
            ang = np.linspace(0.0, 0.5 * np.pi, fi_n, dtype=np.float32)[:, None]
            chunk[:fi_n] *= np.sin(ang)
            prev_n = min(xf, len(amb_bed) - pos)
            amb_bed[pos : pos + prev_n] *= np.cos(ang[:prev_n])
        amb_bed[pos : pos + take] += chunk
        pos += step
        first = False

    sos = butter(2, 1800.0 / (0.5 * SR), btype="low", output="sos")
    amb_bed = sosfiltfilt(sos, amb_bed, axis=0).astype(np.float32)
    amb_rms = float(np.sqrt(np.mean(amb_bed ** 2))) + 1e-8
    amb_bed = amb_bed * (vo_rms * 0.065 / amb_rms)
    amb_pk = float(np.max(np.abs(amb_bed)))
    if amb_pk > 0.07:
        amb_bed *= 0.07 / amb_pk

    fi, fo = int(0.8 * SR), int(1.6 * SR)
    amb_bed[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    amb_bed[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]
    amb_bed *= (1.0 - 0.35 * vo_env)[:, None]

    sfx_buf = np.zeros((n_samples, 2), dtype=np.float32)
    loaded = {}
    for name, info in manifest.get("sfx", {}).items():
        sx, ssr = sf.read(base_dir / info["file"], dtype="float32")
        sx = to_stereo(sx, ssr)
        sx = sx / (np.max(np.abs(sx)) + 1e-6)
        loaded[name] = (sx, measure_peak_s(sx))
    for t, nm, g in beat_sheet.get("sfx_cues", []):
        if nm in loaded:
            sx, pk = loaded[nm]
            place_at_peak(sfx_buf, sx, float(t), pk, float(g) * 0.55)
    sfx_buf *= (1.0 - 0.35 * vo_env)[:, None]

    pre_mix = vo_buf * 0.94 + amb_bed + sfx_buf
    peak = np.max(np.abs(pre_mix))
    if peak > 0.85:
        pre_mix *= 0.85 / peak

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    pre_wav = out_wav.with_name("_pre_mix_tmp.wav")
    sf.write(pre_wav, pre_mix, SR, subtype="PCM_16")

    p1 = subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-i", str(pre_wav), "-af", "loudnorm=I=-14.8:TP=-1.8:LRA=4.0:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    txt = p1.stderr
    stats = json.loads(txt[txt.rfind("{") : txt.rfind("}") + 1])
    af_p2 = (
        f"loudnorm=I=-14.8:TP=-1.8:LRA=4.0:measured_I={stats['input_i']}:"
        f"measured_TP={stats['input_tp']}:measured_LRA={stats['input_lra']}:"
        f"measured_thresh={stats['input_thresh']}:offset={stats['target_offset']}:linear=true"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", str(pre_wav), "-af", af_p2, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(out_wav)],
        check=True,
    )
    pre_wav.unlink(missing_ok=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-dir", required=True, type=Path)
    ap.add_argument("--beat-sheet", default=None, type=Path)
    ap.add_argument("--manifest", default=None, type=Path)
    ap.add_argument("--vo", default=None, type=Path)
    ap.add_argument("--out", default=None, type=Path)
    args = ap.parse_args()
    b = args.base_dir
    mix_episode(
        b,
        args.beat_sheet or (b / "beat_sheet.json"),
        args.manifest or (b / "sound" / "openverse_manifest.json"),
        args.vo or (b / "sound" / "vo_tight.wav"),
        args.out or (b / "assets" / "master_mix.wav"),
    )
    print("AMBIENT_MASTER_MIX_DONE")
