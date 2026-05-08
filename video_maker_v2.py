import os
import sys
import subprocess
import json
import math
import glob
from pathlib import Path
from pydub.utils import mediainfo

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Both folders are siblings in /home/geeta
ROOT_DIR = os.path.dirname(BASE_DIR)
IMG_GEN_DIR = os.path.join(ROOT_DIR, "img_gen")
# Centralized images now live directly in manhwa_gen
IMG_DIR = os.path.join(BASE_DIR, "story_images") 
AUDIO_GEN_DIR = BASE_DIR

import config_audio
AUDIO_ENV_PYTHON = config_audio.VOXCPM2_PYTHON
IMG_ENV_PYTHON = os.path.join(IMG_GEN_DIR, "img_env/bin/python3")

CONFIG_FILE = os.path.join(AUDIO_GEN_DIR, "story_config.json")
OUTPUT_VIDEO_DIR = os.path.join(AUDIO_GEN_DIR, "video_generated")
CLIPS_DIR = os.path.join(AUDIO_GEN_DIR, "clips")
TEMP_DIR = os.path.join(AUDIO_GEN_DIR, "temp_assembly")

import config_video
VIDEO_GEN_PYTHON = config_video.VIDEO_ENV_PYTHON

os.makedirs(OUTPUT_VIDEO_DIR, exist_ok=True)
os.makedirs(CLIPS_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)

def get_audio_duration(audio_path):
    try:
        info = mediainfo(audio_path)
        return float(info['duration'])
    except:
        return 0.0

def run_command(cmd, cwd=None, env=None):
    print(f"🚀 Running: {' '.join(cmd)}")
    # Streaming output for real-time visibility in logs
    result = subprocess.run(cmd, cwd=cwd, env=env)
    if result.returncode != 0:
        print(f"❌ Error in command execution.")
        return False
    return True

def main():
    print("🎬 Starting V3 Video Generator (Queue-Ready)...")
    
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--story", type=str, help="Path to story JSON")
    parser.add_argument("--audio_only", action="store_true", help="Only generate audio, skip video assembly")
    args = parser.parse_known_args()[0]
    
    config_path = args.story if args.story else CONFIG_FILE
    
    if not os.path.exists(config_path):
        print(f"❌ Error: {config_path} not found!")
        return

    with open(config_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        if isinstance(data, dict):
            scenes = data.get("scenes", [])
        else:
            scenes = data

    # Build output filename: <SeriesName>_chapter_<NNN>
    # Expects path: queue/<SeriesName>/chapters/ch_NNN/input.json
    config_path_obj = Path(config_path)
    chapter_dir = config_path_obj.parent          # ch_001
    series_dir   = chapter_dir.parent.parent       # <SeriesName>
    series_name  = series_dir.name                 # e.g. "The_Ladys_Butler"
    chapter_num  = chapter_dir.name                # e.g. "ch_001"
    story_name   = f"{series_name}_{chapter_num}"  # The_Ladys_Butler_ch_001

    print(f"📝 Loaded {len(scenes)} scenes from {os.path.basename(config_path)}.")

    # Chapter-local working dirs
    img_dir_custom   = chapter_dir / "generated" / "images"
    temp_dir_custom  = chapter_dir / "generated" / "temp_assembly"
    clips_dir_custom = chapter_dir / "generated" / "clips"

    os.makedirs(temp_dir_custom,  exist_ok=True)
    os.makedirs(clips_dir_custom, exist_ok=True)

    # 1. Image Check
    if not args.audio_only:
        print("\n   🎨 Step 1: Locating story images...")
        img_dir_to_use = str(img_dir_custom) if img_dir_custom.exists() else IMG_DIR
        print(f"   📂 Using image source: {img_dir_to_use}")

    # 1.5 Batch Audio Generation (SPEED UP: Load model once for all scenes)
    print("\n   🎙️ Step 1.5: Batch Audio Generation...")
    batch_scenes = []
    for i, scene in enumerate(scenes):
        scene_id = scene.get('scene_id', i+1)
        scene_audio = os.path.join(temp_dir_custom, f"scene_{scene_id}.wav")
        if not os.path.exists(scene_audio):
            text = scene.get('hindi_story') or scene.get('hindi_text') or scene.get('text', '')
            mood = scene.get('mood', 'neutral')
            batch_scenes.append({
                "text": text,
                "output": scene_audio,
                "mood": mood
            })

    if batch_scenes:
        batch_file = os.path.join(temp_dir_custom, "tts_batch.json")
        with open(batch_file, 'w', encoding='utf-8') as f:
            json.dump(batch_scenes, f, indent=4)
        
        import config_audio
        # FORCE REGENERATE if using VoxCPM2 (optional but recommended if switching)
        # For now, let's keep the user's request to "change the tts model"
        
        cmd_batch = [
            AUDIO_ENV_PYTHON, 
            "tts_voxcpm2.py", 
            "--batch_file", batch_file,
            "--reference_wav", config_audio.CLONE_REFERENCE_WAV,
            "--gpu_id", str(config_audio.VOXCPM2_GPU_ID)
        ]
        print(f"   🚀 Running batch TTS (VoxCPM2) for {len(batch_scenes)} scenes on GPU {config_audio.VOXCPM2_GPU_ID}...")
        run_command(cmd_batch, cwd=AUDIO_GEN_DIR)
        if os.path.exists(batch_file): os.remove(batch_file)
    else:
        print("   ✅ All audio files already exist.")

    if args.audio_only:
        print("\n✅ Audio generation phase complete.")
        sys.exit(0)

    # Processing Loop
    scene_video_files = []
    env = os.environ.copy()
    env["TTS_AGREEMENT"] = "1"

    for i, scene in enumerate(scenes):
        scene_id = scene.get('scene_id', i+1)
        text = scene.get('hindi_story') or scene.get('hindi_text') or scene.get('text', '')
        
        scene_final = os.path.join(temp_dir_custom, f"scene_{scene_id}_final.mp4")
        if os.path.exists(scene_final):
            print(f"✅ Skipping existing scene: {scene_id}")
            scene_video_files.append(scene_final)
            continue

        print(f"\n🎬 Processing Scene {scene_id}/{len(scenes)}: {text[:40]}...")
        
        # A. Audio already generated by batch step
        scene_audio = os.path.join(temp_dir_custom, f"scene_{scene_id}.wav")
        if not os.path.exists(scene_audio):
            print(f"⚠️ Warning: Audio missing for scene {scene_id}. Skipping.")
            continue
            
        scene_duration = get_audio_duration(scene_audio)
        if scene_duration <= 0: continue

        # B. Get Images for this scene
        img_pattern = os.path.join(img_dir_to_use, f"scene_{i+1:03d}_*.png")
        found_images = sorted(glob.glob(img_pattern))
        if not found_images:
            # Fallback for old style
            img_pattern = os.path.join(img_dir_to_use, f"{i+1:03d}_*.png")
            found_images = sorted(glob.glob(img_pattern))
        
        if not found_images:
            print(f"⚠️ No images for scene {scene_id} in {img_dir_to_use}. Skipping.")
            continue

        # C. Create clips using Wan 2.1-I2V
        fps = config_video.WAN_FPS
        scene_clips = []
        
        # We'll use the first image of the scene as the input for I2V
        if found_images:
            img_path = found_images[0]
            clip_path_raw = os.path.join(clips_dir_custom, f"scene_{scene_id}_wan_raw.mp4")
            clip_path_matched = os.path.join(clips_dir_custom, f"scene_{scene_id}_clip_0.mp4")
            scene_clips.append(clip_path_matched)
            
            if not os.path.exists(clip_path_matched):
                if not os.path.exists(clip_path_raw):
                    video_prompt = scene.get("video_prompt") or f"Cinematic video based on: {scene.get('image_prompt', 'anime scene')}"
                    cmd_wan = [
                        VIDEO_GEN_PYTHON,
                        "video_gen_wan.py",
                        "--image", img_path,
                        "--prompt", video_prompt,
                        "--output", clip_path_raw
                    ]
                    print(f"   🚀 Running Wan 2.1-I2V for scene {scene_id}...")
                    if not run_command(cmd_wan, cwd=BASE_DIR):
                        print(f"   ❌ Wan generation failed for scene {scene_id}. Falling back to static image.")
                        # Fallback logic here if needed, but for now we assume it works or we skip
                
                # Match duration to audio
                # If audio is 10s and video is 5s, we loop.
                # If audio is 2s and video is 5s, we trim.
                print(f"   ⏳ Matching video duration ({scene_duration:.2f}s) to audio...")
                cmd_match = [
                    "ffmpeg", "-y", "-stream_loop", "-1", "-i", clip_path_raw,
                    "-t", f"{scene_duration:.3f}",
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                    clip_path_matched
                ]
                run_command(cmd_match)

        # D. Merge clips and sound
        scene_video_no_audio = os.path.join(temp_dir_custom, f"scene_{scene_id}_temp.mp4")
        list_file = os.path.join(temp_dir_custom, f"scene_{scene_id}_list.txt")
        with open(list_file, "w") as f:
            for c in scene_clips:
                f.write(f"file '{os.path.abspath(c)}'\n")
        
        if run_command(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_file, "-c", "copy", scene_video_no_audio]):
            if run_command([
                "ffmpeg", "-y", "-i", scene_video_no_audio, "-i", scene_audio,
                "-c:v", "copy", "-c:a", "aac", "-map", "0:v:0", "-map", "1:a:0",
                "-shortest", scene_final
            ]):
                scene_video_files.append(scene_final)
                # Cleanup temp file
                if os.path.exists(scene_video_no_audio): os.remove(scene_video_no_audio)

    # Final Global Merge
    if not scene_video_files:
        print("\n❌ Error: No scenes were successfully generated. Skipping final assembly.")
        sys.exit(1)

    print(f"\n🎬 Final Assembly of {len(scene_video_files)} scenes...")
    final_list_path = os.path.join(temp_dir_custom, "final_list.txt")
    with open(final_list_path, "w") as f:
        for s in scene_video_files:
            if os.path.exists(s):
                f.write(f"file '{os.path.abspath(s)}'\n")
            
    final_output = os.path.join(OUTPUT_VIDEO_DIR, f"{story_name}.mp4")
    print(f"   📁 Output filename: {story_name}.mp4")
    run_command([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", final_list_path,
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-c:a", "aac", "-b:a", "192k",
        final_output
    ])

    print(f"\n✅ FULL PRODUCTION COMPLETE! Video: {final_output}")
    print(f"🎬 Total duration should be approx {len(scene_video_files) * 15 / 60:.1f} minutes.")


if __name__ == "__main__":
    main()
