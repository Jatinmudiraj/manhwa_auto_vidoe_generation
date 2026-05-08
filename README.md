# 🎌 Manhwa Production Studio

An automated pipeline for generating **Hindi-narrated manhwa video chapters** — from story input to final YouTube-ready video.

---

## 🏗️ Architecture

```
queue/<series>/<chapter>/input.json
        │
        ├── 🎨  Image Gen    → img_gen/gen.py         (cagliostrolab/animagine-xl-3.1)
        ├── 🎙️  Audio Gen    → tts.py                  (tarun7r/vibevoice-hindi-1.5B)
        ├── 🎬  Video Assm.  → video_maker_v2.py       (FFmpeg zoom + sync)
        └── 📤  Upload       → youtube_uploader.py      (YouTube Data API v3)
```

---

## ⚙️ Models

| Component | Model | Notes |
|-----------|-------|-------|
| **Image Generation** | `cagliostrolab/animagine-xl-3.1` | SDXL-based, manhwa/anime art style |
| **Audio (TTS)** | `tarun7r/vibevoice-hindi-1.5B` | Hindi fine-tuned VibeVoice, female voice |
| **Video Generation** | `Wan-Video/Wan2.1-I2V-1.3B-480P` | AI-based video generation for scenes |
| **Audio Fallback** | `edge-tts` → `hi-IN-SwaraNeural` | Female Hindi, auto-fallback if VibeVoice fails |

---

## 📁 Project Structure

```
manhwa_gen/
│
├── 📜 Core Pipeline
│   ├── story_manager.py       # Main production loop — watches queue & runs pipeline
│   ├── tts.py                 # Hindi audio generator (VibeVoice + edge-tts fallback)
│   ├── video_maker_v2.py      # Scene-by-scene video assembly with FFmpeg
│   ├── run_queue.py           # Manual queue runner
│   └── youtube_uploader.py   # Upload final videos to YouTube
│
├── ⚙️ Config
│   ├── config_audio.py        # Audio engine settings (model, voice, GPU)
│   ├── global_config.json     # Global production defaults (resolution, fps, etc.)
│   ├── story_config.json      # Story-specific configurations
│   └── .env                  # API keys (YouTube)
│
├── 🧠 Character System
│   ├── character_manager.py   # Tracks character DNA across chapters
│   └── character_library.json # Persistent character appearance store
│
├── 🎵 Audio Model
│   └── new_audio_model/       # VibeVoice repo (vibenv venv + model code)
│       ├── vibenv/            # Python venv for VibeVoice
│       └── demo/voices/       # Voice reference WAVs (female: en-Maya_woman.wav)
│
├── 🗂️ Data Folders
│   ├── queue/                 # Input: series/<chapter>/input.json
│   ├── completed_stories/     # Finished chapters (moved after done)
│   ├── story_images/          # Generated images (global fallback)
│   ├── video_generated/       # 🎬 Final output videos
│   ├── audio_sample/          # Voice reference WAVs for cloning
│   ├── clips/                 # Scene video clips (auto-cleaned)
│   └── temp_assembly/         # FFmpeg temp files (auto-cleaned)
│
└── 🔧 Setup
    ├── setup.sh               # Environment setup script
    ├── background_production.sh # Run pipeline in background (nohup)
    └── requirements_audio.txt # Python package requirements
```

---

## 🚀 Quick Start

### 1. Setup

```bash
cd manhwa_gen
bash setup.sh
```

> VibeVoice is already installed in `new_audio_model/vibenv/`. If you need to reinstall:
> ```bash
> cd new_audio_model && vibenv/bin/pip install -e .
> ```

### 2. Add a Chapter to the Queue

Create `queue/<SeriesName>/chapters/ch_001/input.json`:

```json
{
  "metadata": { "title": "The Lady's Butler - Chapter 1" },
  "scenes": [
    {
      "scene_id": 1,
      "hindi_text": "यह एक शाही महल था, जहाँ हर दीवार रहस्यों से भरी थी।",
      "image_prompt": "grand royal palace interior, elegant chandelier, manhwa style",
      "mood": "serious"
    }
  ]
}
```

### 3. Run the Pipeline

```bash
# Foreground (see full output)
new_audio_model/vibenv/bin/python3 story_manager.py

# Background (production mode)
bash background_production.sh
```

### 4. Output

Final videos are saved to `video_generated/<chapter_title>.mp4`

---

## 🎙️ Audio Configuration

Edit `config_audio.py` to change audio settings:

```python
TTS_ENGINE = "vibevoice"               # Primary engine
VIBEVOICE_MODEL_ID = "tarun7r/vibevoice-hindi-1.5B"
VIBEVOICE_SPEAKER_NAME = "Maya"        # Female voice preset
VIBEVOICE_GPU_ID = 1                   # Target GPU

# Fallback (if vibevoice fails)
VOICE_EDGE = "hi-IN-SwaraNeural"       # Female Hindi (Microsoft Edge)
```

> **Custom Hindi Female Voice**: Drop a `.wav` file into `new_audio_model/demo/voices/` and update `VIBEVOICE_VOICE_PRESET` in `config_audio.py`.

---

## 🎨 Image Configuration

Image generation lives in `/home/geeta/img_gen/gen.py`:
- Model: `cagliostrolab/animagine-xl-3.1`
- VAE: `madebyollin/sdxl-vae-fp16-fix`
- Resolution: `1280×720` (YouTube HD)
- 2-pass generation for refined output

---

## 📊 Input JSON Schema

```json
{
  "metadata": {
    "title": "Series Name - Chapter N",
    "style_profile": { "genre": "manhwa", "visual_tone": "vibrant masterpiece" }
  },
  "scenes": [
    {
      "scene_id": 1,
      "hindi_text": "Hindi narration text here",
      "image_prompt": "English image generation prompt",
      "video_prompt": "English video motion prompt (Wan 2.1-I2V)",
      "mood": "neutral | happy | sad | angry | scared | whisper | serious",
      "continuity": "Optional: character continuity notes",
      "voiceover_style": "Optional: voice style override"
    }
  ]
}
```

---

## 📤 YouTube Upload

```bash
new_audio_model/vibenv/bin/python3 youtube_uploader.py
```

Requires `client_secrets.json` (OAuth) and will auto-create `credentials.token` on first run.  
See `.env` for YouTube API credentials.

---

## 🔑 Environment Variables (`.env`)

```
YOUTUBE_CLIENT_ID=<your-client-id>
YOUTUBE_CLIENT_SECRET=<your-client-secret>
```

---

## 🧹 Maintenance

```bash
# Clear temp/intermediate files (safe to delete anytime)
rm -rf clips/* temp_assembly/* generated_audio/*

# Clear pycache
find . -name __pycache__ -exec rm -rf {} + 2>/dev/null
```
# manhwa_auto_vidoe_generation
