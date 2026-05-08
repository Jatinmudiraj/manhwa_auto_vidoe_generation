import os
import json
import glob
import shutil
import subprocess
import time
from pathlib import Path
from character_manager import CharacterManager

class StoryManager:
    """
    MANHWA PRODUCTION MANAGER V4.0 (Series-Centric)
    Handles multiple stories, chapters, and persistent consistency.
    """
    def __init__(self, base_dir):
        self.base_dir = Path(base_dir)
        self.queue_dir = self.base_dir / "queue"
        self.completed_dir = self.base_dir / "completed_stories"
        self.global_config_path = self.base_dir / "global_config.json"
        
        # Load Global Defaults
        with open(self.global_config_path, 'r') as f:
            self.global_config = json.load(f)
            
        print("🏛️  Manhwa Production Studio Manager Initialized.")
        
    def scan_for_series(self):
        """Finds all series folders in the queue, sorted alphabetically."""
        series_folders = sorted([f for f in self.queue_dir.iterdir() if f.is_dir()])
        return series_folders
        
    def run_with_shield(self, cmd, cwd, stage_name, max_retries=3):
        """
        SELF-HEALING UPGRADE: Runs a subprocess with automatic retry logic for CUDA/Network errors.
        """
        for attempt in range(1, max_retries + 1):
            try:
                print(f"🛡️  Guardian: Running {stage_name} (Attempt {attempt}/{max_retries})...")
                result = subprocess.run(cmd, cwd=cwd, check=True)
                return True
            except subprocess.CalledProcessError as e:
                print(f"⚠️  Crash Detected! Stage: {stage_name}. Error: {e}")
                if "CUDA" in str(e) or "memory" in str(e).lower():
                    print("🧊 CUDA Issue Found! Resting GPU for 30 seconds...")
                    time.sleep(30)
                else:
                    time.sleep(10)
        print(f"❌ Critical Error: {stage_name} failed after {max_retries} attempts. Moving to safety...")
        return False

    def process_chapter(self, series_path, chapter_path):
        """Runs the entire production pipeline with 'Self-Healing' shielding."""
        print(f"\n🚀 PRODUCING CHAPTER: {series_path.name} > {chapter_path.name}")
        
        # 0. Initialize Series Bible
        bible_path = series_path / "character_bible.json"
        char_manager = CharacterManager(str(bible_path))
        
        # 1. Load Chapter Input
        input_path = chapter_path / "input.json"
        if not input_path.exists():
            print(f"❌ Error: {input_path} missing!")
            return

        with open(input_path, 'r', encoding='utf-8') as f:
            story_data = json.load(f)

        # Normalize story_data to a scenes list
        scenes = story_data if isinstance(story_data, list) else story_data.get("scenes", [])

        # 2. Check/Initialize Status
        status_path = chapter_path / "status.json"
        status = {"state": "pending", "steps": {}}
        if status_path.exists():
            with open(status_path, 'r', encoding='utf-8') as f:
                status = json.load(f)

        # 3. Discovery Phase (Now scanning scenes directly)
        if status["steps"].get("discovery") != "done":
            print(f"🧬 Scanning for Character Identity in {len(scenes)} scenes...")
            char_manager.auto_discover_from_story(story_data)
            status["steps"]["discovery"] = "done"
            self.save_status(status, status_path)

        # 4. Image Generation Phase (Iterative Art Quality Control)
        output_img_dir = chapter_path / "generated" / "images"
        if status["steps"].get("art") != "done":
            cmd_img = [
                os.path.join(self.base_dir, "../img_gen/img_env/bin/python3"),
                os.path.join(self.base_dir, "../img_gen/gen.py"),
                "--story", str(input_path),
                "--output", str(output_img_dir)
            ]
            if self.run_with_shield(cmd_img, os.path.join(self.base_dir, "../img_gen"), "ART DEPARTMENT"):
                status["steps"]["art"] = "done"
                self.save_status(status, status_path)

        # 5. Video Assembly Phase (VoxCPM2 Hindi Narrator)
        if status["steps"].get("assembly") != "done":
            import config_audio
            audio_py = config_audio.VOXCPM2_PYTHON
            cmd_vid = [
                audio_py,
                os.path.join(self.base_dir, "video_maker_v2.py"),
                "--story", str(input_path)
            ]
            if self.run_with_shield(cmd_vid, str(self.base_dir), "DIRECTOR'S ASSEMBLY"):
                status["steps"]["assembly"] = "done"
                self.save_status(status, status_path)

        # Final Update
        status["state"] = "done"
        self.save_status(status, status_path)
        print(f"✅ PRODUCTION COMPLETE: {chapter_path.name}")

    def _count_wavs(self, chapter_path):
        """Count actual scene WAV files present for a chapter."""
        import glob
        wav_dir = chapter_path / "generated" / "temp_assembly"
        return len(glob.glob(str(wav_dir / "scene_*.wav")))

    def _count_scenes(self, chapter_path):
        """Count scenes in input.json for a chapter."""
        input_path = chapter_path / "input.json"
        if not input_path.exists():
            return 0
        with open(input_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return len(data) if isinstance(data, list) else len(data.get('scenes', []))

    def save_status(self, status, path):
        with open(path, 'w') as f:
            json.dump(status, f, indent=4)

    def scan_queue(self):
        """Scans all series and chapters for work."""
        work_list = []
        series_folders = self.scan_for_series()
        for series in series_folders:
            chapters_dir = series / "chapters"
            if not chapters_dir.exists():
                chapters_dir = series / "Chapters" # Fallback to capitalized
            
            if not chapters_dir.exists(): continue
            chapter_folders = sorted(list(chapters_dir.iterdir()))
            for chapter in chapter_folders:
                input_file = chapter / "input.json"
                if not input_file.exists(): continue
                work_list.append((series, chapter))
        return work_list

    def get_status(self, chapter_path):
        status_path = chapter_path / "status.json"
        status = {"state": "pending", "steps": {}}
        if status_path.exists():
            with open(status_path, 'r', encoding='utf-8') as f:
                status = json.load(f)
        return status, status_path

    def orchestrate_phases(self):
        """STREAMLINED PRODUCTION: For each chapter, run next ready phase"""
        work_items = self.scan_queue()
        if not work_items:
            return

        for series, chapter in work_items:
            status, status_path = self.get_status(chapter)
            if status.get("state") == "done":
                continue

            # --- PHASE 1: ART ---
            if status["steps"].get("art") != "done":
                input_path = chapter / "input.json"
                output_img_dir = chapter / "generated" / "images"
                cmd_img = [
                    os.path.join(self.base_dir, "../img_gen/img_env/bin/python3"),
                    os.path.join(self.base_dir, "../img_gen/gen.py"),
                    "--story", str(input_path),
                    "--output", str(output_img_dir)
                ]
                if self.run_with_shield(cmd_img, os.path.join(self.base_dir, "../img_gen"), f"ART: {chapter.name}"):
                    status["steps"]["art"] = "done"
                    self.save_status(status, status_path)
                else:
                    # If Art failed, don't move to audio for this chapter yet
                    continue

            # --- PHASE 2: AUDIO ---
            if status["steps"].get("audio") != "done":
                input_path = chapter / "input.json"
                import config_audio
                audio_py = config_audio.VOXCPM2_PYTHON
                cmd_voice = [audio_py, os.path.join(self.base_dir, "video_maker_v2.py"), "--story", str(input_path), "--audio_only"]
                
                if self.run_with_shield(cmd_voice, str(self.base_dir), f"VOICE: {chapter.name}"):
                    wav_count = self._count_wavs(chapter)
                    scene_count = self._count_scenes(chapter)
                    if scene_count > 0 and wav_count < scene_count * 0.5:
                        print(f"⚠️  Audio failed for {chapter.name}. Skipping to next.")
                    else:
                        status["steps"]["audio"] = "done"
                        self.save_status(status, status_path)
                else:
                    continue

            # --- PHASE 3: ASSEMBLY & UPLOAD ---
            if status["steps"].get("assembly") != "done":
                input_path = chapter / "input.json"
                import config_audio
                audio_py = config_audio.VOXCPM2_PYTHON
                cmd_vid = [audio_py, os.path.join(self.base_dir, "video_maker_v2.py"), "--story", str(input_path)]
                
                if self.run_with_shield(cmd_vid, str(self.base_dir), f"ASSEMBLY: {chapter.name}"):
                    status["steps"]["assembly"] = "done"
                    status["state"] = "done"
                    self.save_status(status, status_path)
                    print(f"✅ CHAPTER FINISHED: {series.name} > {chapter.name}")
                    self.youtube_upload(series, chapter)

    # ── SERIES TITLE MAP for YouTube ────────────────────────────────────────
    SERIES_TITLES = {
        "After Hope Was Lost, He Finally Loved Me": "After Hope Was Lost, He Finally Loved Me",
        "Rebirth_with_rich_and_wealth":             "Rebirth With Rich and Wealth",
        "Reborn_As_the_General_wife":               "Reborn As the General's Wife",
    }
    SERIES_TAGS = {
        "After Hope Was Lost, He Finally Loved Me": ["manhwa", "romance", "hindi", "rebirth"],
        "Rebirth_with_rich_and_wealth":             ["manhwa", "rebirth", "rich", "hindi", "drama"],
        "Reborn_As_the_General_wife":               ["manhwa", "historical", "rebirth", "hindi"],
    }

    def youtube_upload(self, series, chapter):
        """Upload a completed chapter video to YouTube (skip if already done)."""
        try:
            import pickle, glob as _glob
            import googleapiclient.discovery
            from google.auth.transport.requests import Request
            from googleapiclient.http import MediaFileUpload

            series_slug  = series.name
            chapter_name = chapter.name   # e.g. ch_007
            ch_int = int(chapter_name.split("_")[-1])

            # Locate video file
            video_path = self.base_dir / "video_generated" / f"{series_slug}_{chapter_name}.mp4"
            if not video_path.exists() or video_path.stat().st_size < 10_000:
                print(f"⚠️  YouTube skip: video not found or too small: {video_path}")
                return

            # Check upload log
            log_file = self.base_dir / "upload_log.json"
            log = json.load(open(log_file)) if log_file.exists() else {}
            key = f"{series_slug}_{chapter_name}"
            if log.get(key):
                print(f"⏭️  YouTube: {chapter_name} already uploaded → {log[key]['url']}")
                return

            # Authenticate
            token_file  = self.base_dir / "credentials.token"
            if not token_file.exists():
                print("⚠️  YouTube: credentials.token missing — skipping upload.")
                return
            with open(token_file, "rb") as f:
                creds = pickle.load(f)
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
                with open(token_file, "wb") as f:
                    pickle.dump(creds, f)

            yt = googleapiclient.discovery.build("youtube", "v3", credentials=creds)

            display  = self.SERIES_TITLES.get(series_slug, series_slug.replace("_", " "))
            title    = f"{display} - Chapter {ch_int} (Hindi Narration)"
            desc     = (
                f"📖 {display}\n\n"
                f"🎬 Chapter {ch_int} — Hindi Narration\n\n"
                f"Subscribe for new chapters! 🔔\n"
                f"#manhwa #hindi #anime #story"
            )
            tags = self.SERIES_TAGS.get(series_slug, ["manhwa", "hindi"])

            body = {
                "snippet": {"title": title, "description": desc, "tags": tags, "categoryId": "24"},
                "status":  {"privacyStatus": "private", "selfDeclaredMadeForKids": False},
            }
            media   = MediaFileUpload(str(video_path), chunksize=-1, resumable=True, mimetype="video/mp4")
            request = yt.videos().insert(part=",".join(body.keys()), body=body, media_body=media)

            print(f"🚀 YouTube: Uploading '{title}' ({video_path.stat().st_size//1024//1024} MB)...")
            response = None
            while response is None:
                status_yt, response = request.next_chunk()
                if status_yt:
                    print(f"   📊 {int(status_yt.progress()*100)}%", end="\r", flush=True)
            print()
            vid_id = response["id"]
            log[key] = {"id": vid_id, "title": title, "url": f"https://youtu.be/{vid_id}"}
            json.dump(log, open(log_file, "w"), indent=4)
            print(f"✅ YouTube upload done! https://youtu.be/{vid_id}")

        except Exception as e:
            print(f"⚠️  YouTube upload failed for {chapter.name}: {e}")

    def main_loop(self):
        """Watcher with Global Studio Shielding."""
        print("🛰️  Guardian Initialized. Layered Production Pipeline Active.")
        while True:
            try:
                self.orchestrate_phases()
            except Exception as e:
                print(f"🛑 Primary Studio Crash: {e}. Re-booting in 30s...")
                time.sleep(30)
                
            print("\n😴 Cycle complete. Dreaming for 60 seconds...")
            time.sleep(60)

if __name__ == "__main__":
    manager = StoryManager("/raid/home/geeta/manhwa_with_video")
    manager.main_loop()
