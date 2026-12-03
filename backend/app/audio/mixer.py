# """
# Modules D, F, G - Professional DJ Audio Mixing Engine
# Implements beat-grid locking, 3-band EQ bass swap, progressive high-pass
# filter sweeps, beat-synced echo tails, loudness mastering, and audio export.
# """

# from __future__ import annotations

# import os
# import shutil
# import uuid
# import math
# import warnings
# from typing import List, Dict, Any, Callable, Optional, Tuple

# import numpy as np
# from scipy.signal import butter, sosfilt, resample_poly
# from pydub import AudioSegment

# from app.config import settings

# SAMPLE_RATE = 44100


# # ---------------------------------------------------------------------------
# # Ensure FFmpeg / FFprobe paths are configured on Windows & Linux
# # ---------------------------------------------------------------------------
# def _configure_ffmpeg() -> None:
#     ffmpeg_bin = shutil.which("ffmpeg")
#     ffprobe_bin = shutil.which("ffprobe")

#     if not ffmpeg_bin:
#         common_dirs = [
#             r"C:\ffmpeg\bin",
#             r"C:\Program Files\ffmpeg\bin",
#             r"C:\Program Files (x86)\ffmpeg\bin",
#             os.path.expanduser(r"~\ffmpeg\bin"),
#         ]
#         for d in common_dirs:
#             candidate = os.path.join(d, "ffmpeg.exe")
#             if os.path.isfile(candidate):
#                 ffmpeg_bin = candidate
#                 ffprobe_candidate = os.path.join(d, "ffprobe.exe")
#                 if os.path.isfile(ffprobe_candidate):
#                     ffprobe_bin = ffprobe_candidate
#                 os.environ["PATH"] = d + os.pathsep + os.environ.get("PATH", "")
#                 break

#     if ffmpeg_bin:
#         AudioSegment.converter = ffmpeg_bin
#     if ffprobe_bin:
#         AudioSegment.ffprobe = ffprobe_bin


# _configure_ffmpeg()

# # ---------------------------------------------------------------------------
# # Style configuration (phrase-locked in musical beats)
# # ---------------------------------------------------------------------------
# STYLE_CONFIG = {
#     "party": {
#         "segment_duration_sec": 55,
#         "transition_beats": 16,  # 4 bars energetic EQ + filter slam
#         "energy_bias": "high",
#         "transition_type": "eq_bass_swap_filter",
#     },
#     "smooth": {
#         "segment_duration_sec": 85,
#         "transition_beats": 32,  # 8 bars extended harmonic blend
#         "energy_bias": "mid",
#         "transition_type": "harmonic_filter_sweep",
#     },
#     "club": {
#         "segment_duration_sec": 70,
#         "transition_beats": 16,  # 4 bars tight beat-locked bass drop
#         "energy_bias": "high",
#         "transition_type": "club_bass_drop",
#     },
# }

# MAX_TEMPO_RATIO = 1.05  # max 5% tempo adjustment during transition only
# MAX_TEMPO_DIFF = 0.06  # use 4-beat echo drop if BPMs differ by > 6%


# # ---------------------------------------------------------------------------
# # Audio array conversion helpers
# # ---------------------------------------------------------------------------


# def _seg_to_float(seg: AudioSegment) -> np.ndarray:
#     """Convert stereo 16-bit AudioSegment to float32 array of shape (N, 2) in [-1, 1]."""
#     samples = np.array(seg.get_array_of_samples(), dtype=np.float32) / 32768.0
#     if seg.channels == 2:
#         return samples.reshape(-1, 2)
#     return np.stack([samples, samples], axis=1)


# def _float_to_seg(arr: np.ndarray, frame_rate: int = SAMPLE_RATE) -> AudioSegment:
#     """Convert float32 stereo array of shape (N, 2) back to 16-bit AudioSegment."""
#     clipped = np.clip(arr * 32768.0, -32768, 32767).astype(np.int16)
#     return AudioSegment(
#         clipped.flatten().tobytes(),
#         frame_rate=frame_rate,
#         sample_width=2,
#         channels=2,
#     )


# # ---------------------------------------------------------------------------
# # Beat grid & phrase-locked segment selection (Module F)
# # ---------------------------------------------------------------------------


# def _build_clean_beat_grid(
#     beat_positions: List[float],
#     duration: float,
#     bpm: float,
# ) -> List[float]:
#     """Return sorted beat timestamps, falling back to an even BPM grid if sparse."""
#     beats = sorted(b for b in (beat_positions or []) if 0.0 <= b <= duration)
#     if len(beats) >= 8:
#         return beats

#     step = 60.0 / max(bpm, 60.0)
#     start_offset = beats[0] if beats else 0.0
#     grid = []
#     t = start_offset
#     while t <= duration:
#         grid.append(round(t, 4))
#         t += step
#     return grid


# def _find_beat_index_near(beats: List[float], target_time: float) -> int:
#     """Return index in beats list closest to target_time."""
#     if not beats:
#         return 0
#     return min(range(len(beats)), key=lambda idx: abs(beats[idx] - target_time))


# def select_beat_locked_segment(
#     seg: AudioSegment,
#     duration: float,
#     beat_positions: List[float],
#     bpm: float,
#     segment_duration_sec: int,
#     energy_bias: str,
#     energy_curve: Optional[List[float]] = None,
# ) -> Tuple[AudioSegment, List[float]]:
#     """
#     Extract a musical segment whose start and end snap strictly onto beat boundaries.
#     Returns (trimmed_segment, relative_beat_timestamps).
#     """
#     actual_dur = len(seg) / 1000.0
#     dur = min(duration, actual_dur) if duration > 0 else actual_dur
#     beats = _build_clean_beat_grid(beat_positions, dur, bpm)

#     max_start = max(0.0, dur - segment_duration_sec - 2.0)

#     if energy_bias == "high" and energy_curve:
#         n = len(energy_curve)
#         window = max(1, int(n * segment_duration_sec / max(dur, 1.0)))
#         best_start_idx = 0
#         best_energy = -1.0
#         for i in range(0, max(1, n - window), max(1, window // 4)):
#             e = sum(energy_curve[i : i + window]) / window
#             if e > best_energy:
#                 best_energy = e
#                 best_start_idx = i
#         raw_start = best_start_idx / max(1, n) * dur
#     elif energy_bias == "low" and energy_curve:
#         n = len(energy_curve)
#         window = max(1, int(n * segment_duration_sec / max(dur, 1.0)))
#         best_start_idx = 0
#         best_energy = float("inf")
#         for i in range(0, max(1, n - window), max(1, window // 4)):
#             e = sum(energy_curve[i : i + window]) / window
#             if e < best_energy:
#                 best_energy = e
#                 best_start_idx = i
#         raw_start = best_start_idx / max(1, n) * dur
#     else:
#         raw_start = min(dur * 0.20, max_start)

#     raw_start = max(0.0, min(raw_start, max_start))

#     start_beat_idx = _find_beat_index_near(beats, raw_start)
#     start_sec = beats[start_beat_idx]
#     if start_sec > max_start:
#         start_beat_idx = _find_beat_index_near(beats, max_start)
#         start_sec = beats[start_beat_idx]

#     target_end = min(start_sec + segment_duration_sec, dur - 0.5)
#     end_beat_idx = _find_beat_index_near(beats, target_end)
#     if end_beat_idx <= start_beat_idx + 4:
#         end_beat_idx = len(beats) - 1

#     end_sec = min(beats[end_beat_idx], actual_dur)
#     start_ms = max(0, int(round(start_sec * 1000)))
#     end_ms = min(len(seg), int(round(end_sec * 1000)))

#     if end_ms - start_ms < 3000:
#         return seg, [b for b in beats if b <= actual_dur]

#     trimmed = seg[start_ms:end_ms]
#     rel_beats = [
#         round(b - start_sec, 4)
#         for b in beats[start_beat_idx : end_beat_idx + 1]
#         if 0.0 <= (b - start_sec) <= (len(trimmed) / 1000.0)
#     ]
#     return trimmed, rel_beats


# # ---------------------------------------------------------------------------
# # Pitch-preserving time stretch for transition window (Module D)
# # ---------------------------------------------------------------------------


# def _tempo_ratio(source_bpm: float, target_bpm: float) -> float:
#     """
#     Compute ratio to match source_bpm to target_bpm.
#     Handles half/double BPM detection and returns 1.0 if gap exceeds MAX_TEMPO_DIFF.
#     """
#     if source_bpm <= 0 or target_bpm <= 0:
#         return 1.0

#     ratio = target_bpm / source_bpm
#     if abs(ratio - 2.0) < abs(ratio - 1.0):
#         ratio = ratio / 2.0
#     elif abs(ratio - 0.5) < abs(ratio - 1.0):
#         ratio = ratio * 2.0

#     if abs(ratio - 1.0) > MAX_TEMPO_DIFF:
#         return 1.0

#     return max(1.0 / MAX_TEMPO_RATIO, min(MAX_TEMPO_RATIO, ratio))


# def _stretch_and_fit_samples(arr: np.ndarray, target_num_samples: int) -> np.ndarray:
#     """
#     Pitch-preserving time-stretch of float32 stereo array `arr` so its length
#     matches `target_num_samples` to lock beats sample-accurately.
#     """
#     current_len = len(arr)
#     if current_len <= 0 or target_num_samples <= 0 or current_len == target_num_samples:
#         return arr

#     rate = current_len / float(target_num_samples)
#     if abs(rate - 1.0) < 0.002:
#         # Tiny trim or pad without stretching
#         if current_len > target_num_samples:
#             return arr[:target_num_samples]
#         pad = np.zeros((target_num_samples - current_len, 2), dtype=np.float32)
#         return np.vstack([arr, pad])

#     try:
#         import librosa

#         left = librosa.effects.time_stretch(arr[:, 0], rate=rate)
#         right = librosa.effects.time_stretch(arr[:, 1], rate=rate)
#         min_len = min(len(left), len(right))
#         stretched = np.stack([left[:min_len], right[:min_len]], axis=1)
#     except Exception:
#         from math import gcd

#         precision = 1000
#         up = precision
#         down = max(1, int(round(rate * precision)))
#         g = gcd(up, down)
#         up //= g
#         down //= g
#         left = resample_poly(arr[:, 0], up, down).astype(np.float32)
#         right = resample_poly(arr[:, 1], up, down).astype(np.float32)
#         min_len = min(len(left), len(right))
#         stretched = np.stack([left[:min_len], right[:min_len]], axis=1)

#     # Guarantee exact sample count for zero beat drift
#     if len(stretched) > target_num_samples:
#         return stretched[:target_num_samples]
#     if len(stretched) < target_num_samples:
#         pad = np.zeros((target_num_samples - len(stretched), 2), dtype=np.float32)
#         return np.vstack([stretched, pad])
#     return stretched


# # ---------------------------------------------------------------------------
# # Pro DJ DSP Effects: 3-Band Crossover, High-Pass Sweep, Beat Echo Tail
# # ---------------------------------------------------------------------------


# def _split_low_high(
#     arr: np.ndarray, cutoff_hz: float = 180.0
# ) -> Tuple[np.ndarray, np.ndarray]:
#     """Split stereo float32 signal into sub-bass/kick (<180 Hz) and mid/high (>=180 Hz)."""
#     sos_low = butter(4, cutoff_hz, btype="lowpass", fs=SAMPLE_RATE, output="sos")
#     sos_high = butter(4, cutoff_hz, btype="highpass", fs=SAMPLE_RATE, output="sos")
#     low = sosfilt(sos_low, arr, axis=0).astype(np.float32)
#     high = sosfilt(sos_high, arr, axis=0).astype(np.float32)
#     return low, high


# def _progressive_highpass_sweep(
#     arr: np.ndarray, start_hz: float = 180.0, end_hz: float = 950.0
# ) -> np.ndarray:
#     """
#     Smoothly sweep a high-pass filter upward across `arr` by blending filtered stages,
#     creating a classic DJ filter-out rise without clicks or zipper noise.
#     """
#     n = len(arr)
#     if n < 100:
#         return arr

#     # Create 4 filter stages from start_hz to end_hz and crossfade smoothly between them
#     freqs = np.linspace(start_hz, end_hz, 4)
#     stages = []
#     for f in freqs:
#         sos = butter(3, float(f), btype="highpass", fs=SAMPLE_RATE, output="sos")
#         stages.append(sosfilt(sos, arr, axis=0).astype(np.float32))

#     # Map sample index to continuous stage position [0 .. 3]
#     pos = np.linspace(0.0, 3.0, n, dtype=np.float32)
#     idx0 = np.floor(pos).astype(np.int32)
#     idx0 = np.clip(idx0, 0, 2)
#     frac = (pos - idx0)[:, np.newaxis]

#     out = np.zeros_like(arr)
#     for s in range(3):
#         mask = idx0 == s
#         if np.any(mask):
#             out[mask] = (
#                 stages[s][mask] * (1.0 - frac[mask]) + stages[s + 1][mask] * frac[mask]
#             )
#     return out


# def _apply_beat_echo_tail(
#     arr: np.ndarray, beat_sec: float, wet_start_ratio: float = 0.65
# ) -> np.ndarray:
#     """
#     Add a 3/4-beat dotted DJ delay echo on the tail of the outgoing track
#     so vocals and synths trail off spatially into the incoming drop.
#     """
#     n = len(arr)
#     delay_samples = int(round(beat_sec * 0.75 * SAMPLE_RATE))
#     if delay_samples <= 0 or delay_samples >= n:
#         return arr

#     wet_start = int(n * wet_start_ratio)
#     out = arr.copy()
#     echo_buf = np.zeros_like(arr)
#     echo_buf[wet_start:] = arr[wet_start:]

#     # 3 feedback taps with stereo ping-pong decay
#     gains = [0.38, 0.22, 0.11]
#     for tap_idx, gain in enumerate(gains, start=1):
#         shift = delay_samples * tap_idx
#         if shift >= n:
#             break
#         delayed = echo_buf[: n - shift] * gain
#         if tap_idx % 2 == 1:
#             delayed = delayed[:, ::-1]  # stereo ping-pong flip
#         out[shift:] += delayed

#     return out


# # ---------------------------------------------------------------------------
# # Pro DJ Transition Engine
# # ---------------------------------------------------------------------------


# def pro_dj_transition(
#     seg_a: AudioSegment,
#     beats_a: List[float],
#     seg_b: AudioSegment,
#     beats_b: List[float],
#     bpm_a: float,
#     bpm_b: float,
#     target_beats: int = 16,
#     style: str = "smooth",
# ) -> Tuple[AudioSegment, float, float]:
#     """
#     Perform a beat-locked professional DJ transition between seg_a and seg_b:
#     - Snaps outgoing outro and incoming intro strictly to beat boundaries
#     - Locks incoming intro tempo to outgoing track during overlap (if within 6%)
#     - Executes a 3-band EQ bass swap on the midpoint downbeat
#     - Applies progressive high-pass filter sweep + beat-synced echo tail on Track A

#     Returns (merged_segment, transition_start_sec, transition_duration_sec).
#     """
#     ratio_b = _tempo_ratio(bpm_b, bpm_a)
#     bpm_compatible = (
#         abs((bpm_a / max(bpm_b, 1.0)) - 1.0) <= MAX_TEMPO_DIFF
#         or abs(ratio_b - 1.0) > 0.001
#     )

#     # If BPM gap is > 6%, use a tight 4-beat echo-out slam instead of stretching
#     usable_beats = target_beats if bpm_compatible else 4

#     # Clamp usable_beats so neither segment loses more than 35% of its length
#     max_beats_a = max(4, (len(beats_a) - 1) // 3)
#     max_beats_b = max(4, (len(beats_b) - 1) // 3)
#     usable_beats = min(usable_beats, max_beats_a, max_beats_b)

#     if len(beats_a) <= usable_beats or len(beats_b) <= usable_beats:
#         # Fallback simple equal-power blend for very short clips
#         cf_ms = min(2000, len(seg_a) // 3, len(seg_b) // 3)
#         start_sec = max(0, len(seg_a) - cf_ms) / 1000.0
#         return seg_a.append(seg_b, crossfade=cf_ms), start_sec, cf_ms / 1000.0

#     # 1. Exact beat slice at the end of Track A
#     beat_a_start_idx = len(beats_a) - 1 - usable_beats
#     beat_a_end_idx = len(beats_a) - 1
#     a_start_ms = int(round(beats_a[beat_a_start_idx] * 1000))
#     a_end_ms = min(len(seg_a), int(round(beats_a[beat_a_end_idx] * 1000)))

#     body_a_seg = seg_a[:a_start_ms]
#     tail_a_seg = seg_a[a_start_ms:a_end_ms]

#     # 2. Exact beat slice at the start of Track B (starts strictly on Beat 1)
#     beat_b_start_idx = 0
#     beat_b_end_idx = usable_beats
#     b_start_ms = int(round(beats_b[beat_b_start_idx] * 1000))
#     b_end_ms = min(len(seg_b), int(round(beats_b[beat_b_end_idx] * 1000)))

#     raw_head_b_seg = seg_b[b_start_ms:b_end_ms]
#     body_b_seg = seg_b[b_end_ms:]

#     tail_a = _seg_to_float(tail_a_seg)
#     raw_head_b = _seg_to_float(raw_head_b_seg)

#     # 3. Sample-accurate beat lock for Track B's intro slice
#     if bpm_compatible:
#         head_b = _stretch_and_fit_samples(raw_head_b, len(tail_a))
#     else:
#         # Keep Track B at 100% natural speed and match sample window length
#         if len(raw_head_b) >= len(tail_a):
#             head_b = raw_head_b[: len(tail_a)]
#         else:
#             tail_a = tail_a[: len(raw_head_b)]
#             head_b = raw_head_b

#     n = len(tail_a)
#     if n < 100:
#         return seg_a + seg_b, len(seg_a) / 1000.0, 0.0

#     # 4. Split both transition slices into Low (<180 Hz) and Mid/High (>=180 Hz)
#     low_a, high_a = _split_low_high(tail_a, cutoff_hz=180.0)
#     low_b, high_b = _split_low_high(head_b, cutoff_hz=180.0)

#     # 5. Progressive high-pass filter sweep + beat-synced echo on Track A highs
#     beat_sec = 60.0 / max(bpm_a, 60.0)
#     sweep_end_hz = 1100.0 if style == "party" else 850.0
#     high_a_filtered = _progressive_highpass_sweep(
#         high_a, start_hz=180.0, end_hz=sweep_end_hz
#     )
#     high_a_wet = _apply_beat_echo_tail(
#         high_a_filtered, beat_sec=beat_sec, wet_start_ratio=0.60
#     )

#     # 6. Build DJ automation curves across [0 .. 1]
#     t = np.linspace(0.0, 1.0, n, dtype=np.float32)

#     # Mid/High curves: smooth equal-power S-curve
#     mid_gain_a = np.cos(t * (math.pi / 2.0)) ** 1.15
#     mid_gain_b = np.sin(t * (math.pi / 2.0)) ** 0.90

#     # Bass Swap curves: Track A owns the low-end until midpoint (0.50),
#     # then Track A bass cuts over 1 beat while Track B bass slams in
#     swap_center = 0.50
#     swap_width = max(0.03, 1.0 / max(usable_beats, 4))  # ~1 beat sharp swap
#     bass_switch = 0.5 * (1.0 + np.tanh((t - swap_center) / (swap_width * 0.45)))

#     low_gain_a = 1.0 - bass_switch
#     low_gain_b = bass_switch

#     # 7. Sum low and mid/high bands cleanly
#     mixed_low = (low_a * low_gain_a[:, np.newaxis]) + (
#         low_b * low_gain_b[:, np.newaxis]
#     )
#     mixed_high = (high_a_wet * mid_gain_a[:, np.newaxis]) + (
#         high_b * mid_gain_b[:, np.newaxis]
#     )
#     overlap_arr = mixed_low + mixed_high

#     overlap_seg = _float_to_seg(overlap_arr)
#     merged = body_a_seg + overlap_seg + body_b_seg

#     transition_start_sec = len(body_a_seg) / 1000.0
#     transition_dur_sec = len(overlap_seg) / 1000.0

#     return merged, transition_start_sec, transition_dur_sec


# # ---------------------------------------------------------------------------
# # Mastering Glue Compression + Brickwall Peak Limiter
# # ---------------------------------------------------------------------------


# def master_mix(segment: AudioSegment, target_dbfs: float = -12.5) -> AudioSegment:
#     """
#     Apply gentle RMS glue compression and soft-knee peak limiting so transitions
#     have consistent club energy without clipping.
#     """
#     arr = _seg_to_float(segment)
#     if len(arr) == 0:
#         return segment

#     # 1. Fast envelope follower for gentle glue compression (ratio 2.2:1 above -16 dBFS)
#     mono_abs = np.max(np.abs(arr), axis=1)
#     win = int(0.025 * SAMPLE_RATE)  # 25ms RMS window
#     if win > 1 and len(mono_abs) > win:
#         kernel = np.ones(win, dtype=np.float32) / win
#         env = np.sqrt(np.convolve(mono_abs**2, kernel, mode="same") + 1e-12)
#         thresh = 10.0 ** (-16.0 / 20.0)
#         ratio = 2.2
#         over = np.maximum(env / thresh, 1.0)
#         gain_comp = (over ** ((1.0 / ratio) - 1.0))[:, np.newaxis]
#         arr = arr * gain_comp

#     # 2. Normalize RMS/dBFS to punchy target loudness
#     rms = float(np.sqrt(np.mean(arr**2) + 1e-12))
#     current_dbfs = 20.0 * math.log10(rms)
#     gain_db = target_dbfs - current_dbfs
#     arr = arr * (10.0 ** (gain_db / 20.0))

#     # 3. Soft-knee brickwall limiter at -0.8 dBFS (0.912 linear) to prevent clipping
#     ceiling = 10.0 ** (-0.8 / 20.0)
#     peak = float(np.max(np.abs(arr)))
#     if peak > ceiling:
#         arr = ceiling * np.tanh(arr / ceiling)

#     return _float_to_seg(arr)


# # ---------------------------------------------------------------------------
# # Main mixing engine (Module G)
# # ---------------------------------------------------------------------------


# def generate_mix(
#     analyses: List[Dict[str, Any]],
#     mixing_style: str = "smooth",
#     progress_callback: Optional[Callable[[int, str], None]] = None,
# ) -> Dict[str, Any]:
#     """
#     Generate a professional DJ mashup from 2 or more analyzed songs.
#     """
#     if len(analyses) < 2:
#         raise ValueError("At least 2 analyzed tracks are required to generate a mix.")

#     cfg = STYLE_CONFIG.get(mixing_style, STYLE_CONFIG["smooth"])
#     segment_dur = cfg["segment_duration_sec"]
#     transition_beats = cfg["transition_beats"]
#     energy_bias = cfg["energy_bias"]
#     transition_type = cfg["transition_type"]

#     def _progress(pct: int, stage: str):
#         if progress_callback:
#             progress_callback(pct, stage)

#     total_tracks = len(analyses)
#     _progress(10, "Loading audio files")

#     # 1. Load all tracks at uniform 44100 Hz stereo
#     loaded_segments: List[AudioSegment] = []
#     for i, analysis in enumerate(analyses):
#         pct = 10 + int((i / total_tracks) * 22)
#         _progress(pct, f"Loading track {i + 1} of {total_tracks}")
#         seg = AudioSegment.from_file(analysis["file_path"])
#         seg = seg.set_channels(2).set_frame_rate(SAMPLE_RATE)
#         loaded_segments.append(seg)

#     _progress(35, "Detecting musical phrases & beat grids")

#     # 2. Extract beat-locked segments at 100% natural speed
#     beat_locked_segments: List[Tuple[AudioSegment, List[float]]] = []
#     for analysis, seg in zip(analyses, loaded_segments):
#         energy_curve = (
#             analysis.get("metadata", {}).get("energy_curve")
#             if analysis.get("metadata")
#             else None
#         )
#         trimmed, rel_beats = select_beat_locked_segment(
#             seg=seg,
#             duration=analysis["duration"],
#             beat_positions=analysis["beat_positions"],
#             bpm=analysis["bpm"],
#             segment_duration_sec=segment_dur,
#             energy_bias=energy_bias,
#             energy_curve=energy_curve,
#         )
#         beat_locked_segments.append((trimmed, rel_beats))

#     _progress(50, "Applying beat-locked EQ bass swaps")

#     # 3. Chain all tracks with pro DJ transitions
#     transitions = []
#     mix_seg, mix_beats = beat_locked_segments[0]
#     num_transitions = total_tracks - 1

#     for i in range(num_transitions):
#         pct = 50 + int(((i + 1) / num_transitions) * 30)
#         _progress(pct, f"DJ transition {i + 1} of {num_transitions}")

#         next_seg, next_beats = beat_locked_segments[i + 1]
#         bpm_a = analyses[i]["bpm"]
#         bpm_b = analyses[i + 1]["bpm"]
#         ratio_b = _tempo_ratio(bpm_b, bpm_a)

#         prev_len_sec = len(mix_seg) / 1000.0
#         mix_seg, trans_start, trans_dur = pro_dj_transition(
#             seg_a=mix_seg,
#             beats_a=mix_beats,
#             seg_b=next_seg,
#             beats_b=next_beats,
#             bpm_a=bpm_a,
#             bpm_b=bpm_b,
#             target_beats=transition_beats,
#             style=mixing_style,
#         )

#         # Shift next track's beats into the combined mix timeline for subsequent transitions
#         offset_sec = trans_start
#         mix_beats = [b for b in mix_beats if b < trans_start] + [
#             round(offset_sec + b, 4) for b in next_beats
#         ]

#         transitions.append(
#             {
#                 "source_song_id": analyses[i]["song_id"],
#                 "target_song_id": analyses[i + 1]["song_id"],
#                 "transition_start": round(trans_start, 2),
#                 "transition_duration": round(trans_dur, 2),
#                 "tempo_adjustment": round(ratio_b, 4),
#                 "transition_type": transition_type,
#             }
#         )

#     _progress(84, "Mastering loudness & dynamics")
#     mix_seg = master_mix(mix_seg)

#     _progress(92, "Exporting master audio")

#     output_name = f"{uuid.uuid4().hex}"
#     output_path_mp3 = os.path.join(settings.output_dir, f"{output_name}.mp3")
#     output_path_wav = os.path.join(settings.output_dir, f"{output_name}.wav")

#     mix_seg.export(output_path_wav, format="wav")

#     primary_path = output_path_wav
#     try:
#         mix_seg.export(output_path_mp3, format="mp3", bitrate="320k")
#         primary_path = output_path_mp3
#     except Exception as exc:
#         warnings.warn(f"MP3 export failed ({exc}); using WAV output.")

#     duration_sec = len(mix_seg) / 1000.0
#     _progress(100, "Done!")

#     return {
#         "output_path": primary_path,
#         "output_path_wav": output_path_wav,
#         "duration": round(duration_sec, 2),
#         "transitions": transitions,
#     }


"""
Modules D, F, G - Universal Genre-Adaptive AI DJ Mixing Engine
Automatically adapts to any music style (romantic ballads, pop, hip-hop, EDM)
using Vocal Activity Detection, phrase-end cueing, dynamic vocal ducking,
4/4 downbeat alignment, and mastering.
"""

from __future__ import annotations

import os
import shutil
import uuid
import math
import warnings
from typing import List, Dict, Any, Callable, Optional, Tuple

import numpy as np
import librosa
from scipy.signal import butter, sosfilt, resample_poly
from pydub import AudioSegment

from app.config import settings

SAMPLE_RATE = 44100


# ---------------------------------------------------------------------------
# Ensure FFmpeg / FFprobe paths are configured on Windows & Linux
# ---------------------------------------------------------------------------
def _configure_ffmpeg() -> None:
    ffmpeg_bin = shutil.which("ffmpeg")
    ffprobe_bin = shutil.which("ffprobe")

    if not ffmpeg_bin:
        common_dirs = [
            r"C:\ffmpeg\bin",
            r"C:\Program Files\ffmpeg\bin",
            r"C:\Program Files (x86)\ffmpeg\bin",
            os.path.expanduser(r"~\ffmpeg\bin"),
        ]
        for d in common_dirs:
            candidate = os.path.join(d, "ffmpeg.exe")
            if os.path.isfile(candidate):
                ffmpeg_bin = candidate
                ffprobe_candidate = os.path.join(d, "ffprobe.exe")
                if os.path.isfile(ffprobe_candidate):
                    ffprobe_bin = ffprobe_candidate
                os.environ["PATH"] = d + os.pathsep + os.environ.get("PATH", "")
                break

    if ffmpeg_bin:
        AudioSegment.converter = ffmpeg_bin
    if ffprobe_bin:
        AudioSegment.ffprobe = ffprobe_bin


_configure_ffmpeg()

# ---------------------------------------------------------------------------
# Style configuration
# ---------------------------------------------------------------------------
STYLE_CONFIG = {
    "smooth": {
        "segment_duration_sec": 80,
        "transition_bars": 4,
        "transition_type": "harmonic_vocal_duck_blend",
    },
    "club": {
        "segment_duration_sec": 65,
        "transition_bars": 4,
        "transition_type": "downbeat_bass_swap",
    },
    "party": {
        "segment_duration_sec": 55,
        "transition_bars": 4,
        "transition_type": "energy_phrase_slam",
    },
}

MAX_TEMPO_RATIO = 1.05  # max 5% tempo adjustment strictly inside transition window
MAX_TEMPO_DIFF = 0.07  # skip time-stretch if BPMs differ by > 7%


# ---------------------------------------------------------------------------
# Audio array conversion helpers
# ---------------------------------------------------------------------------


def _seg_to_float(seg: AudioSegment) -> np.ndarray:
    """Convert stereo 16-bit AudioSegment to float32 array of shape (N, 2) in [-1, 1]."""
    samples = np.array(seg.get_array_of_samples(), dtype=np.float32) / 32768.0
    if seg.channels == 2:
        return samples.reshape(-1, 2)
    return np.stack([samples, samples], axis=1)


def _float_to_seg(arr: np.ndarray, frame_rate: int = SAMPLE_RATE) -> AudioSegment:
    """Convert float32 stereo array of shape (N, 2) back to 16-bit AudioSegment."""
    clipped = np.clip(arr * 32768.0, -32768, 32767).astype(np.int16)
    return AudioSegment(
        clipped.flatten().tobytes(),
        frame_rate=frame_rate,
        sample_width=2,
        channels=2,
    )


# ---------------------------------------------------------------------------
# Vocal Activity, Energy & 4/4 Downbeat Analysis
# ---------------------------------------------------------------------------


def _analyze_song_structure(
    seg: AudioSegment,
    beat_positions: List[float],
    bpm: float,
) -> Tuple[List[float], List[float], np.ndarray, np.ndarray, float, float]:
    """
    Extract:
    - beats: sorted beat timestamps
    - downbeats: 4/4 bar Beat-1 timestamps
    - rms_curve: 10 Hz normalized loudness envelope
    - vocal_curve: 10 Hz lead-vocal presence envelope (0..1)
    - percussive_ratio: how drum-heavy vs melodic/ballad the track is (0..1)
    - duration: audio length in seconds
    """
    dur = len(seg) / 1000.0
    arr = _seg_to_float(seg)
    mono = 0.5 * (arr[:, 0] + arr[:, 1])

    hop = SAMPLE_RATE // 10  # 10 Hz (0.1s per bin)
    n_frames = max(1, len(mono) // hop)
    trimmed_len = n_frames * hop

    # 1. Total RMS energy envelope
    mono_frames = mono[:trimmed_len].reshape(n_frames, hop)
    rms_curve = np.sqrt(np.mean(mono_frames**2, axis=1) + 1e-12)
    max_rms = float(np.max(rms_curve))
    if max_rms > 0:
        rms_curve = rms_curve / max_rms

    # 2. Lead Vocal Presence envelope (center Mid channel in 300 Hz - 3400 Hz formant band)
    sos_vocal = butter(
        4, [300.0, 3400.0], btype="bandpass", fs=SAMPLE_RATE, output="sos"
    )
    vocal_sig = sosfilt(sos_vocal, mono[:trimmed_len]).astype(np.float32)
    vocal_frames = vocal_sig.reshape(n_frames, hop)
    vocal_rms = np.sqrt(np.mean(vocal_frames**2, axis=1) + 1e-12)

    # Smooth vocal curve over 0.3s to capture continuous singing vs instrumental gaps
    if len(vocal_rms) >= 3:
        vocal_rms = np.convolve(vocal_rms, np.ones(3) / 3.0, mode="same")
    max_v = float(np.max(vocal_rms))
    vocal_curve = (vocal_rms / max_v) if max_v > 0 else np.zeros_like(rms_curve)

    # 3. Percussive ratio (distinguishes rhythmic club tracks from soft ballads)
    sos_kick = butter(3, 150.0, btype="lowpass", fs=SAMPLE_RATE, output="sos")
    kick_sig = sosfilt(sos_kick, mono)
    onset_env = librosa.onset.onset_strength(y=kick_sig, sr=SAMPLE_RATE, hop_length=512)
    percussive_ratio = float(
        np.clip(
            np.percentile(onset_env, 90) / (np.mean(onset_env) + 1e-6) / 6.0, 0.0, 1.0
        )
    )

    # 4. Beat grid & 4/4 Downbeat detection
    beats = sorted(set(round(b, 4) for b in (beat_positions or []) if 0.0 <= b <= dur))
    if len(beats) < 16:
        try:
            _, beat_frames = librosa.beat.beat_track(
                y=mono, sr=SAMPLE_RATE, hop_length=512, start_bpm=max(bpm, 70.0)
            )
            beats = [
                round(float(t), 4)
                for t in librosa.frames_to_time(
                    beat_frames, sr=SAMPLE_RATE, hop_length=512
                )
            ]
        except Exception:
            step = 60.0 / max(bpm, 75.0)
            beats = [round(t, 4) for t in np.arange(0.0, dur, step)]

    if len(beats) < 8:
        step = 60.0 / max(bpm, 75.0)
        beats = [round(t, 4) for t in np.arange(0.0, dur, step)]

    phase_scores = [0.0, 0.0, 0.0, 0.0]
    for idx, b_time in enumerate(beats):
        f_idx = int(round(b_time * SAMPLE_RATE / 512))
        if 0 <= f_idx < len(onset_env):
            phase_scores[idx % 4] += float(onset_env[f_idx])

    best_phase = int(np.argmax(phase_scores))
    downbeats = [beats[i] for i in range(best_phase, len(beats), 4)]
    if len(downbeats) < 4:
        downbeats = beats[::4]

    return beats, downbeats, rms_curve, vocal_curve, percussive_ratio, dur


def _nearest_idx(values: List[float], target: float) -> int:
    return min(range(len(values)), key=lambda i: abs(values[i] - target))


# ---------------------------------------------------------------------------
# Smart Cue Point Selection (Instrumental In-Cue & Vocal-End Out-Cue)
# ---------------------------------------------------------------------------


def select_smart_cue_segment(
    seg: AudioSegment,
    beat_positions: List[float],
    bpm: float,
    target_duration_sec: int,
    transition_bars: int,
    is_incoming: bool,
    is_outgoing: bool,
) -> Tuple[AudioSegment, List[float], float]:
    """
    Choose musically clean start and end downbeats for any genre:
    - Incoming tracks: searches for an instrumental intro or musical interlude
      (low vocal presence) right before a strong vocal/chorus entry so Track B's
      music blends underneath Track A and Track B's vocals start cleanly after Track A exits.
    - Outgoing tracks: ends right after a vocal phrase finishes (where vocal presence drops)
      so singers are never cut off mid-word.
    """
    beats, downbeats, rms_curve, vocal_curve, perc_ratio, dur = _analyze_song_structure(
        seg, beat_positions, bpm
    )
    if dur <= 12.0 or len(downbeats) < 6:
        return seg, downbeats, perc_ratio

    effective_dur = min(float(target_duration_sec), dur * 0.88)
    bar_sec = (60.0 / max(bpm, 70.0)) * 4.0
    trans_sec = min(10.0, max(3.0, transition_bars * bar_sec))

    def _mean_window(curve: np.ndarray, t0: float, t1: float) -> float:
        i0 = max(0, int(round(t0 * 10)))
        i1 = min(len(curve), max(i0 + 1, int(round(t1 * 10))))
        return float(np.mean(curve[i0:i1]))

    # 1. Select Start Downbeat
    if is_incoming:
        best_start_idx = 0
        best_score = -999.0
        max_start_t = max(2.0, dur - effective_dur)

        for idx, db_t in enumerate(downbeats):
            if db_t > max_start_t:
                break
            # Vocal activity DURING the transition lead-in window (want LOW)
            vocal_during_entry = _mean_window(
                vocal_curve, db_t, min(dur, db_t + trans_sec)
            )
            # Vocal & musical energy AFTER the transition finishes (want HIGH)
            after_t0 = min(dur - 1.0, db_t + trans_sec)
            after_t1 = min(dur, after_t0 + 14.0)
            energy_after = _mean_window(rms_curve, after_t0, after_t1)
            vocal_after = _mean_window(vocal_curve, after_t0, after_t1)

            # Slight bonus for starting near the natural intro (first 25s) if it's instrumental
            intro_bonus = 0.15 if db_t <= 22.0 and vocal_during_entry < 0.45 else 0.0

            score = (
                0.50 * energy_after
                + 0.40 * vocal_after
                - 0.95 * vocal_during_entry
                + intro_bonus
            )
            if score > best_score:
                best_score = score
                best_start_idx = idx

        start_db_idx = best_start_idx
        start_sec = downbeats[start_db_idx]
    else:
        # First track opener: pick a clean phrase start in the first 30% of the song
        best_start_idx = 0
        best_score = -999.0
        for idx, db_t in enumerate(downbeats):
            if db_t > dur * 0.30 or (dur - db_t) < effective_dur:
                break
            e_body = _mean_window(rms_curve, db_t, min(dur, db_t + effective_dur))
            v_start = _mean_window(vocal_curve, db_t, min(dur, db_t + 6.0))
            sc = 0.65 * e_body + 0.35 * v_start
            if sc > best_score:
                best_score = sc
                best_start_idx = idx
        start_db_idx = best_start_idx
        start_sec = downbeats[start_db_idx]

    # 2. Select End Downbeat (Out-Cue at Vocal Phrase Completion)
    raw_end = min(dur - 0.5, start_sec + effective_dur)
    end_db_idx = _nearest_idx(downbeats, raw_end)

    if is_outgoing:
        search_lo = max(start_db_idx + 3, end_db_idx - 5)
        search_hi = min(len(downbeats) - 1, end_db_idx + 5)
        best_out_idx = end_db_idx
        best_out_score = -999.0

        for idx in range(search_lo, search_hi + 1):
            t_out = downbeats[idx]
            # Look for a strong phrase leading up to t_out followed by a vocal breath/dip at t_out
            phrase_energy = _mean_window(
                rms_curve, max(start_sec, t_out - 12.0), t_out - 1.0
            )
            vocal_before_cut = _mean_window(
                vocal_curve, max(start_sec, t_out - 6.0), t_out - 1.2
            )
            vocal_at_cut = _mean_window(
                vocal_curve, max(start_sec, t_out - 1.0), min(dur, t_out + 0.8)
            )

            out_score = (
                0.45 * phrase_energy + 0.45 * vocal_before_cut - 0.85 * vocal_at_cut
            )
            if out_score > best_out_score:
                best_out_score = out_score
                best_out_idx = idx

        end_db_idx = best_out_idx

    if end_db_idx <= start_db_idx + 2:
        end_db_idx = len(downbeats) - 1

    end_sec = min(downbeats[end_db_idx], dur)
    start_ms = max(0, int(round(start_sec * 1000)))
    end_ms = min(len(seg), int(round(end_sec * 1000)))

    if end_ms - start_ms < 6000:
        return seg, downbeats, perc_ratio

    trimmed = seg[start_ms:end_ms]
    trimmed_dur = len(trimmed) / 1000.0
    rel_downbeats = [
        round(db - start_sec, 4)
        for db in downbeats
        if 0.0 <= (db - start_sec) <= trimmed_dur
    ]
    return trimmed, rel_downbeats, perc_ratio


# ---------------------------------------------------------------------------
# Harmonic BPM Normalization & Transition-Only Time Stretch
# ---------------------------------------------------------------------------


def _harmonic_bpm(source_bpm: float, target_bpm: float) -> float:
    """Align octave-equivalent BPMs (e.g., 62 BPM -> 124 BPM) before comparing."""
    if source_bpm <= 0 or target_bpm <= 0:
        return source_bpm
    candidates = [source_bpm * 0.5, source_bpm, source_bpm * 2.0]
    return min(candidates, key=lambda c: abs(c - target_bpm))


def _tempo_ratio(source_bpm: float, target_bpm: float) -> float:
    """Compute transition stretch ratio within MAX_TEMPO_DIFF; returns 1.0 if too far."""
    if source_bpm <= 0 or target_bpm <= 0:
        return 1.0
    adj_source = _harmonic_bpm(source_bpm, target_bpm)
    ratio = target_bpm / adj_source
    if abs(ratio - 1.0) > MAX_TEMPO_DIFF:
        return 1.0
    return max(1.0 / MAX_TEMPO_RATIO, min(MAX_TEMPO_RATIO, ratio))


def _stretch_and_fit_samples(arr: np.ndarray, target_num_samples: int) -> np.ndarray:
    """Pitch-preserving time-stretch so sample count matches target downbeat window."""
    current_len = len(arr)
    if current_len <= 0 or target_num_samples <= 0 or current_len == target_num_samples:
        return arr

    rate = current_len / float(target_num_samples)
    if abs(rate - 1.0) < 0.002:
        if current_len > target_num_samples:
            return arr[:target_num_samples]
        pad = np.zeros((target_num_samples - current_len, 2), dtype=np.float32)
        return np.vstack([arr, pad])

    try:
        left = librosa.effects.time_stretch(arr[:, 0], rate=rate)
        right = librosa.effects.time_stretch(arr[:, 1], rate=rate)
        min_len = min(len(left), len(right))
        stretched = np.stack([left[:min_len], right[:min_len]], axis=1)
    except Exception:
        from math import gcd

        precision = 1000
        up = precision
        down = max(1, int(round(rate * precision)))
        g = gcd(up, down)
        up //= g
        down //= g
        left = resample_poly(arr[:, 0], up, down).astype(np.float32)
        right = resample_poly(arr[:, 1], up, down).astype(np.float32)
        min_len = min(len(left), len(right))
        stretched = np.stack([left[:min_len], right[:min_len]], axis=1)

    if len(stretched) > target_num_samples:
        return stretched[:target_num_samples]
    if len(stretched) < target_num_samples:
        pad = np.zeros((target_num_samples - len(stretched), 2), dtype=np.float32)
        return np.vstack([stretched, pad])
    return stretched


# ---------------------------------------------------------------------------
# DJ Filters, Stereo Echo Tail & Anti-Clash Vocal Ducking
# ---------------------------------------------------------------------------


def _split_low_high(
    arr: np.ndarray, cutoff_hz: float = 165.0
) -> Tuple[np.ndarray, np.ndarray]:
    sos_low = butter(4, cutoff_hz, btype="lowpass", fs=SAMPLE_RATE, output="sos")
    sos_high = butter(4, cutoff_hz, btype="highpass", fs=SAMPLE_RATE, output="sos")
    low = sosfilt(sos_low, arr, axis=0).astype(np.float32)
    high = sosfilt(sos_high, arr, axis=0).astype(np.float32)
    return low, high


def _progressive_filter_sweep(
    arr: np.ndarray, btype: str, start_hz: float, end_hz: float
) -> np.ndarray:
    """Smoothly sweep a high-pass or low-pass filter across `arr` without clicks."""
    n = len(arr)
    if n < 100:
        return arr

    freqs = np.linspace(start_hz, end_hz, 5)
    stages = []
    for f in freqs:
        sos = butter(3, float(f), btype=btype, fs=SAMPLE_RATE, output="sos")
        stages.append(sosfilt(sos, arr, axis=0).astype(np.float32))

    pos = np.linspace(0.0, 4.0, n, dtype=np.float32)
    idx0 = np.clip(np.floor(pos).astype(np.int32), 0, 3)
    frac = (pos - idx0)[:, np.newaxis]

    out = np.zeros_like(arr)
    for s in range(4):
        mask = idx0 == s
        if np.any(mask):
            out[mask] = (
                stages[s][mask] * (1.0 - frac[mask]) + stages[s + 1][mask] * frac[mask]
            )
    return out


def _apply_beat_echo_tail(
    arr: np.ndarray, beat_sec: float, wet_start_ratio: float = 0.50
) -> np.ndarray:
    """Add a 3/4-beat dotted stereo delay tail so outgoing vocals/chords dissolve naturally."""
    n = len(arr)
    delay_samples = int(round(beat_sec * 0.75 * SAMPLE_RATE))
    if delay_samples <= 0 or delay_samples >= n:
        return arr

    wet_start = int(n * wet_start_ratio)
    out = arr.copy()
    echo_buf = np.zeros_like(arr)
    echo_buf[wet_start:] = arr[wet_start:]

    gains = [0.38, 0.22, 0.12]
    for tap_idx, gain in enumerate(gains, start=1):
        shift = delay_samples * tap_idx
        if shift >= n:
            break
        delayed = echo_buf[: n - shift] * gain
        if tap_idx % 2 == 1:
            delayed = delayed[:, ::-1]
        out[shift:] += delayed

    return out


def _duck_outgoing_vocals(out_arr: np.ndarray, in_arr: np.ndarray) -> np.ndarray:
    """
    Sidechain Vocal Clarity Guard:
    Whenever incoming track `in_arr` has vocal energy (280 Hz - 3800 Hz),
    carve out the same vocal frequency band in `out_arr` by up to -15 dB
    so two lead singers NEVER clash during a transition.
    """
    n = min(len(out_arr), len(in_arr))
    if n < 200:
        return out_arr

    sos_v = butter(4, [280.0, 3800.0], btype="bandpass", fs=SAMPLE_RATE, output="sos")
    in_vocal = sosfilt(sos_v, 0.5 * (in_arr[:n, 0] + in_arr[:n, 1])).astype(np.float32)

    # 40ms RMS envelope of incoming vocal presence
    win = int(0.04 * SAMPLE_RATE)
    kernel = np.ones(win, dtype=np.float32) / win
    env = np.sqrt(np.convolve(in_vocal**2, kernel, mode="same") + 1e-12)
    peak_env = float(np.percentile(env, 95))
    if peak_env <= 1e-4:
        return out_arr

    norm_env = np.clip(env / peak_env, 0.0, 1.0)
    # Duck vocal band up to 82% (-15 dB) when incoming track is singing
    duck_gain = (1.0 - 0.82 * (norm_env**0.8))[:, np.newaxis]

    out_vocal_band = sosfilt(sos_v, out_arr[:n], axis=0).astype(np.float32)
    out_non_vocal = out_arr[:n] - out_vocal_band

    result = out_arr.copy()
    result[:n] = out_non_vocal + (out_vocal_band * duck_gain)
    return result


# ---------------------------------------------------------------------------
# Universal Genre-Adaptive Transition Engine
# ---------------------------------------------------------------------------


def universal_dj_transition(
    seg_a: AudioSegment,
    downbeats_a: List[float],
    perc_a: float,
    seg_b: AudioSegment,
    downbeats_b: List[float],
    perc_b: float,
    bpm_a: float,
    bpm_b: float,
    target_bars: int = 4,
    style: str = "smooth",
) -> Tuple[AudioSegment, float, float, float]:
    """
    Adaptively mix Track A into Track B based on musical character and tempo:
    - Rhythmic/Beat-matched tracks: 4-bar downbeat lock + midpoint EQ bass swap + HPF sweep
    - Melodic/Romantic ballads or large BPM gaps: zero speed warping, warm low-pass +
      stereo beat-echo dissolve on Track A while Track B's instrumental intro enters
    - Mandatory Sidechain Vocal Ducking in all modes so vocals never clash.
    """
    adj_bpm_b = _harmonic_bpm(bpm_b, bpm_a)
    bpm_diff = abs(adj_bpm_b - bpm_a) / max(bpm_a, 1.0)
    can_beat_lock = bpm_diff <= MAX_TEMPO_DIFF

    is_ballad_pair = (perc_a < 0.45 and perc_b < 0.45) or style == "smooth"
    usable_bars = target_bars if can_beat_lock else 2

    max_bars_a = max(1, (len(downbeats_a) - 1) // 3)
    max_bars_b = max(1, (len(downbeats_b) - 1) // 3)
    usable_bars = min(usable_bars, max_bars_a, max_bars_b)

    if len(downbeats_a) <= usable_bars or len(downbeats_b) <= usable_bars:
        cf_ms = min(2500, len(seg_a) // 3, len(seg_b) // 3)
        start_sec = max(0, len(seg_a) - cf_ms) / 1000.0
        return (
            seg_a.append(seg_b, crossfade=cf_ms),
            start_sec,
            cf_ms / 1000.0,
            cf_ms / 1000.0,
        )

    # 1. Extract bar-locked exit of Track A and entry of Track B
    a_start_idx = len(downbeats_a) - 1 - usable_bars
    a_end_idx = len(downbeats_a) - 1
    a_start_ms = int(round(downbeats_a[a_start_idx] * 1000))
    a_end_ms = min(len(seg_a), int(round(downbeats_a[a_end_idx] * 1000)))

    body_a_seg = seg_a[:a_start_ms]
    tail_a_seg = seg_a[a_start_ms:a_end_ms]

    b_start_ms = int(round(downbeats_b[0] * 1000))
    b_intro_end_sec = downbeats_b[usable_bars]
    b_end_ms = min(len(seg_b), int(round(b_intro_end_sec * 1000)))

    raw_head_b_seg = seg_b[b_start_ms:b_end_ms]
    body_b_seg = seg_b[b_end_ms:]

    tail_a = _seg_to_float(tail_a_seg)
    raw_head_b = _seg_to_float(raw_head_b_seg)

    if len(tail_a) < 400 or len(raw_head_b) < 400:
        return seg_a + seg_b, len(seg_a) / 1000.0, 0.0, 0.0

    # 2. Align overlap duration without warping tempos when BPM gap > 7%
    if can_beat_lock:
        head_b = _stretch_and_fit_samples(raw_head_b, len(tail_a))
    else:
        overlap_samples = min(len(tail_a), len(raw_head_b))
        if len(tail_a) > overlap_samples:
            body_a_seg = body_a_seg + _float_to_seg(
                tail_a[: len(tail_a) - overlap_samples]
            )
            tail_a = tail_a[len(tail_a) - overlap_samples :]
        if len(raw_head_b) > overlap_samples:
            body_b_seg = _float_to_seg(raw_head_b[overlap_samples:]) + body_b_seg
            b_intro_end_sec = downbeats_b[0] + (overlap_samples / float(SAMPLE_RATE))
        head_b = raw_head_b[:overlap_samples]

    n = len(tail_a)
    beat_sec = 60.0 / max(bpm_a, 70.0)
    t = np.linspace(0.0, 1.0, n, dtype=np.float32)

    # 3. Apply Sidechain Vocal Ducking so Track B's voice never clashes with Track A
    tail_a_ducked = _duck_outgoing_vocals(tail_a, head_b)

    if is_ballad_pair or not can_beat_lock:
        # MELODIC / BALLAD HARMONIC DISSOLVE:
        # Track A warms down via gentle low-pass + stereo echo tail while Track B rises cleanly
        warmed_a = _progressive_filter_sweep(
            tail_a_ducked, btype="lowpass", start_hz=16000.0, end_hz=650.0
        )
        warmed_a = _apply_beat_echo_tail(
            warmed_a, beat_sec=beat_sec, wet_start_ratio=0.45
        )

        # Cut sub-bass of Track B slightly during first half so bass notes don't muddy
        low_b, high_b = _split_low_high(head_b, cutoff_hz=150.0)
        bass_in_b = 0.5 * (1.0 + np.tanh((t - 0.55) / 0.12))
        shaped_b = (low_b * bass_in_b[:, np.newaxis]) + high_b

        gain_a = np.cos(t * (math.pi / 2.0)) ** 1.25
        gain_b = np.sin(t * (math.pi / 2.0)) ** 0.85

        overlap_arr = (warmed_a * gain_a[:, np.newaxis]) + (
            shaped_b * gain_b[:, np.newaxis]
        )
    else:
        # CLUB / PARTY BEAT-LOCKED BASS SWAP & FILTER RISE:
        low_a, high_a = _split_low_high(tail_a_ducked, cutoff_hz=165.0)
        low_b, high_b = _split_low_high(head_b, cutoff_hz=165.0)

        half_n = n // 2
        high_a_first = high_a[:half_n]
        high_a_second = _progressive_filter_sweep(
            high_a[half_n:], btype="highpass", start_hz=165.0, end_hz=1250.0
        )
        high_a_proc = np.vstack([high_a_first, high_a_second])
        high_a_proc = _apply_beat_echo_tail(
            high_a_proc, beat_sec=beat_sec, wet_start_ratio=0.55
        )

        mid_gain_a = np.where(
            t < 0.5,
            1.0 - 0.12 * (t / 0.5),
            0.88 * np.cos(((t - 0.5) / 0.5) * (math.pi / 2.0)) ** 1.15,
        )
        mid_gain_b = np.sin(t * (math.pi / 2.0)) ** 0.85

        total_beats = max(4, usable_bars * 4)
        swap_width = 1.0 / total_beats
        bass_switch = 0.5 * (1.0 + np.tanh((t - 0.50) / (swap_width * 0.40)))

        low_gain_a = 1.0 - bass_switch
        low_gain_b = 0.08 + 0.92 * bass_switch

        mixed_low = (low_a * low_gain_a[:, np.newaxis]) + (
            low_b * low_gain_b[:, np.newaxis]
        )
        mixed_high = (high_a_proc * mid_gain_a[:, np.newaxis]) + (
            high_b * mid_gain_b[:, np.newaxis]
        )
        overlap_arr = mixed_low + mixed_high

    overlap_seg = _float_to_seg(overlap_arr)
    merged = body_a_seg + overlap_seg + body_b_seg

    transition_start_sec = len(body_a_seg) / 1000.0
    transition_dur_sec = len(overlap_seg) / 1000.0

    return merged, transition_start_sec, transition_dur_sec, b_intro_end_sec


# ---------------------------------------------------------------------------
# Mastering Glue Compression + Brickwall Peak Limiter
# ---------------------------------------------------------------------------


def master_mix(segment: AudioSegment, target_dbfs: float = -12.5) -> AudioSegment:
    """Apply gentle RMS glue compression and soft-knee peak limiting."""
    arr = _seg_to_float(segment)
    if len(arr) == 0:
        return segment

    mono_abs = np.max(np.abs(arr), axis=1)
    win = int(0.025 * SAMPLE_RATE)
    if win > 1 and len(mono_abs) > win:
        kernel = np.ones(win, dtype=np.float32) / win
        env = np.sqrt(np.convolve(mono_abs**2, kernel, mode="same") + 1e-12)
        thresh = 10.0 ** (-16.0 / 20.0)
        ratio = 2.1
        over = np.maximum(env / thresh, 1.0)
        gain_comp = (over ** ((1.0 / ratio) - 1.0))[:, np.newaxis]
        arr = arr * gain_comp

    rms = float(np.sqrt(np.mean(arr**2) + 1e-12))
    current_dbfs = 20.0 * math.log10(rms)
    gain_db = target_dbfs - current_dbfs
    arr = arr * (10.0 ** (gain_db / 20.0))

    ceiling = 10.0 ** (-0.6 / 20.0)
    peak = float(np.max(np.abs(arr)))
    if peak > ceiling:
        arr = ceiling * np.tanh(arr / ceiling)

    return _float_to_seg(arr)


# ---------------------------------------------------------------------------
# Main mixing engine (Module G)
# ---------------------------------------------------------------------------


def generate_mix(
    analyses: List[Dict[str, Any]],
    mixing_style: str = "smooth",
    progress_callback: Optional[Callable[[int, str], None]] = None,
) -> Dict[str, Any]:
    """Generate a genre-adaptive DJ mix from 2 or more analyzed songs."""
    if len(analyses) < 2:
        raise ValueError("At least 2 analyzed tracks are required to generate a mix.")

    cfg = STYLE_CONFIG.get(mixing_style, STYLE_CONFIG["smooth"])
    segment_dur = cfg["segment_duration_sec"]
    transition_bars = cfg["transition_bars"]
    transition_type = cfg["transition_type"]

    def _progress(pct: int, stage: str):
        if progress_callback:
            progress_callback(pct, stage)

    total_tracks = len(analyses)
    _progress(10, "Loading audio files")

    loaded_segments: List[AudioSegment] = []
    for i, analysis in enumerate(analyses):
        pct = 10 + int((i / total_tracks) * 20)
        _progress(pct, f"Loading track {i + 1} of {total_tracks}")
        seg = AudioSegment.from_file(analysis["file_path"])
        seg = seg.set_channels(2).set_frame_rate(SAMPLE_RATE)
        loaded_segments.append(seg)

    _progress(32, "Analyzing vocal phrases & 4/4 downbeats")

    prepared_tracks: List[Tuple[AudioSegment, List[float], float]] = []
    for i, (analysis, seg) in enumerate(zip(analyses, loaded_segments)):
        trimmed, rel_downbeats, perc_ratio = select_smart_cue_segment(
            seg=seg,
            beat_positions=analysis["beat_positions"],
            bpm=analysis["bpm"],
            target_duration_sec=segment_dur,
            transition_bars=transition_bars,
            is_incoming=(i > 0),
            is_outgoing=(i < total_tracks - 1),
        )
        prepared_tracks.append((trimmed, rel_downbeats, perc_ratio))

    _progress(52, "Blending tracks with vocal-ducking & beat sync")

    transitions = []
    mix_seg, mix_downbeats, mix_perc = prepared_tracks[0]
    num_transitions = total_tracks - 1

    for i in range(num_transitions):
        pct = 52 + int(((i + 1) / num_transitions) * 30)
        _progress(pct, f"Transition {i + 1} of {num_transitions}")

        next_seg, next_downbeats, next_perc = prepared_tracks[i + 1]
        bpm_a = analyses[i]["bpm"]
        bpm_b = analyses[i + 1]["bpm"]
        ratio_b = _tempo_ratio(bpm_b, bpm_a)

        mix_seg, trans_start, trans_dur, b_intro_end_sec = universal_dj_transition(
            seg_a=mix_seg,
            downbeats_a=mix_downbeats,
            perc_a=mix_perc,
            seg_b=next_seg,
            downbeats_b=next_downbeats,
            perc_b=next_perc,
            bpm_a=bpm_a,
            bpm_b=bpm_b,
            target_bars=transition_bars,
            style=mixing_style,
        )

        drop_time_in_mix = trans_start + trans_dur
        mix_downbeats = [db for db in mix_downbeats if db < drop_time_in_mix] + [
            round(drop_time_in_mix + (db - b_intro_end_sec), 4)
            for db in next_downbeats
            if db >= b_intro_end_sec
        ]
        mix_perc = next_perc

        transitions.append(
            {
                "source_song_id": analyses[i]["song_id"],
                "target_song_id": analyses[i + 1]["song_id"],
                "transition_start": round(trans_start, 2),
                "transition_duration": round(trans_dur, 2),
                "tempo_adjustment": round(ratio_b, 4),
                "transition_type": transition_type,
            }
        )

    _progress(85, "Mastering dynamics & loudness")
    mix_seg = master_mix(mix_seg)

    _progress(92, "Exporting master audio")

    output_name = f"{uuid.uuid4().hex}"
    output_path_mp3 = os.path.join(settings.output_dir, f"{output_name}.mp3")
    output_path_wav = os.path.join(settings.output_dir, f"{output_name}.wav")

    mix_seg.export(output_path_wav, format="wav")

    primary_path = output_path_wav
    try:
        mix_seg.export(output_path_mp3, format="mp3", bitrate="320k")
        primary_path = output_path_mp3
    except Exception as exc:
        warnings.warn(f"MP3 export failed ({exc}); using WAV output.")

    duration_sec = len(mix_seg) / 1000.0
    _progress(100, "Done!")

    return {
        "output_path": primary_path,
        "output_path_wav": output_path_wav,
        "duration": round(duration_sec, 2),
        "transitions": transitions,
    }
