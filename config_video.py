# Video Generation Settings for Wan 2.1-I2V
import os

# ─────────────────────────────────────────────
# MODEL SETTINGS
# ─────────────────────────────────────────────
WAN_MODEL_ID = "Wan-Video/Wan2.1-I2V-1.3B-480P" # Smallest and fastest 2.1-I2V
WAN_GPU_ID = 2                                  # Use GPU 2 (relatively free)
WAN_DTYPE = "float16"

# ─────────────────────────────────────────────
# GENERATION PARAMETERS
# ─────────────────────────────────────────────
WAN_NUM_FRAMES = 81                             # Standard for Wan 2.1
WAN_FPS = 16                                    # Standard playback FPS
WAN_HEIGHT = 480
WAN_WIDTH = 832                                 # 16:9 aspect ratio

# ─────────────────────────────────────────────
# ENVIRONMENT
# ─────────────────────────────────────────────
# Reuse image generation environment if it has diffusers >= 0.31.0
VIDEO_ENV_PYTHON = "/raid/home/geeta/manhwa_with_video/audio_env/bin/python3"
