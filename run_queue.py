#!/usr/bin/env python3
import os
import glob
import subprocess
import time
import shutil

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
QUEUE_DIR = os.path.join(BASE_DIR, "queue")
COMPLETED_DIR = os.path.join(BASE_DIR, "completed_stories")
IMG_GEN_DIR = os.path.join(os.path.dirname(BASE_DIR), "img_gen")

# Environments
AUDIO_PYTHON = os.path.join(BASE_DIR, "audio_env/bin/python3")
IMG_PYTHON = os.path.join(IMG_GEN_DIR, "img_env/bin/python3")

def run_production(story_path):
    print(f"\n🚀 STARTING PRODUCTION FOR: {os.path.basename(story_path)}")
    
    # 1. Generate Images (using the new --story arg)
    print("🎨 Step 1: Generating High-Consistency Images...")
    img_cmd = [IMG_PYTHON, "gen.py", "--story", story_path]
    subprocess.run(img_cmd, cwd=IMG_GEN_DIR)

    # 2. Build Video (using the new --story arg)
    print("🎬 Step 2: Assembling Video...")
    video_cmd = [AUDIO_PYTHON, "video_maker_v2.py", "--story", story_path]
    subprocess.run(video_cmd, cwd=BASE_DIR)
    
    print(f"✅ FINISHED: {os.path.basename(story_path)}")

def main():
    os.makedirs(QUEUE_DIR, exist_ok=True)
    os.makedirs(COMPLETED_DIR, exist_ok=True)
    
    print("🛰️  Queue System Active. Watching for .json files in 'queue/' folder...")
    
    while True:
        queue_files = sorted(glob.glob(os.path.join(QUEUE_DIR, "*.json")))
        
        if not queue_files:
            # Idle
            time.sleep(10)
            continue
            
        for story_file in queue_files:
            try:
                run_production(os.path.abspath(story_file))
                # Move to completed
                shutil.move(story_file, os.path.join(COMPLETED_DIR, os.path.basename(story_file)))
            except Exception as e:
                print(f"❌ Error processing {story_file}: {e}")
                shutil.move(story_file, f"{story_file}.error")
        
        print("\n🏆 All queued stories processed. Waiting for more...")
        time.sleep(10)

if __name__ == "__main__":
    main()
