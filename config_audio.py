# Updated to use: openbmb/VoxCPM2
# Language: Hindi ONLY | Voice Preference: Female

# ─────────────────────────────────────────────
# ENGINE SELECTION
# Options: "vibevoice" (new default), "edge-tts" (fallback), "cloning" (legacy)
# ─────────────────────────────────────────────
TTS_ENGINE = "voxcpm2"
AUDIO_ENGINE = "voxcpm2"

# ─────────────────────────────────────────────
# VOXCPM2 SETTINGS
# Model: openbmb/VoxCPM2
# ─────────────────────────────────────────────
VOXCPM2_MODEL_ID = "openbmb/VoxCPM2"
VOXCPM2_PYTHON = "/raid/home/geeta/manhwa_with_video/audio_env/bin/python"
VOXCPM2_GPU_ID = 1

# ─────────────────────────────────────────────
# VOICE SELECTION — Female preferred, Hindi
# Available presets in new_audio_model/demo/voices/:
#   Female: en-Maya_woman.wav, en-Alice_woman.wav, zh-Xinran_woman.wav, en-Mary_woman_bgm.wav
#   Male:   en-Carter_man.wav, en-Frank_man.wav, in-Samuel_man.wav
#
# Since no dedicated Hindi female .wav exists yet, we prefer en-Maya_woman.wav
# (clear female voice, best for Hindi cross-lingual transfer).
# You can replace this with a custom Hindi female .wav in VIBEVOICE_DIR/demo/voices/
# ─────────────────────────────────────────────
VIBEVOICE_SPEAKER_NAME = "Maya"          # Maps to en-Maya_woman.wav in voice presets
VIBEVOICE_VOICE_PRESET = "/raid/home/geeta/manhwa_with_video/audio_sample/voice1_ultra_clean.wav"

# VibeVoice generation settings
VIBEVOICE_CFG_SCALE = 1.3               # Classifier-Free Guidance scale
VIBEVOICE_GPU_ID = 1                    # Which GPU to use (0-indexed)
VIBEVOICE_DISABLE_PREFILL = False       # True = skip voice cloning (faster, less consistent)

# ─────────────────────────────────────────────
# OUTPUT
# ─────────────────────────────────────────────
OUTPUT_DIR = "generated_audio"

# ─────────────────────────────────────────────
# LEGACY / FALLBACK (Edge-TTS) — used if engine = "edge-tts"
# Hindi female preference: hi-IN-SwaraNeural (female) > hi-IN-MadhurNeural (male)
# ─────────────────────────────────────────────
VOICE_EDGE = "hi-IN-SwaraNeural"        # ← Female Hindi voice (Swara)
VOICE_EDGE_HINDI = "hi-IN-SwaraNeural"

# ─────────────────────────────────────────────
# LEGACY CLONING — only used if engine = "cloning"
# ─────────────────────────────────────────────
CLONE_REFERENCE_WAV = "/raid/home/geeta/manhwa_with_video/audio_sample/voice1_ultra_clean.wav"

# ─────────────────────────────────────────────
# CHUNKING
# ─────────────────────────────────────────────
MAX_CHUNK_LENGTH_EDGE = 300
MAX_CHUNK_LENGTH_BARK = 150
MAX_CHUNK_LENGTH_VIBEVOICE = 500        # VibeVoice supports very long sequences

# ─────────────────────────────────────────────
# AUDIO PRODUCTION SETTINGS
# ─────────────────────────────────────────────
CLIP_SPEED = 1.05
LOUDNESS_TARGET = -16.0                 # dB (Movie-grade normalization)
MAX_PEAK = -1.5                         # dB

# Device selection
import torch
DEVICE = f"cuda:{VIBEVOICE_GPU_ID}" if torch.cuda.is_available() else "cpu"
