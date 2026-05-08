#!/usr/bin/env python3
"""
🎙️ BATCH HINDI AUDIO GENERATOR - VoxCPM2 VERSION
Loads VoxCPM2 model ONCE → generates all scenes in sequence.
Input:  --batch_file  path to a JSON file listing all scenes to generate
Output: WAV files written directly to each scene's output path.
"""

import os
import sys
import json
import re
import argparse
import torch
import soundfile as sf
from voxcpm import VoxCPM

def clean_hindi_text(text: str) -> str:
    # Basic cleaning for Hindi TTS
    text = text.replace("...", ", ").replace("—", ", ")
    return text.strip()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch_file", required=True, help="Path to batch JSON file")
    parser.add_argument("--model_id", default="openbmb/VoxCPM2")
    parser.add_argument("--reference_wav", default=None, help="Reference WAV for voice consistency")
    parser.add_argument("--gpu_id", type=int, default=0)
    args = parser.parse_args()

    # ── Load batch list ──────────────────────────────────────────────
    with open(args.batch_file, 'r', encoding='utf-8') as f:
        batch = json.load(f)

    print(f"📦 Batch TTS (VoxCPM2): {len(batch)} scenes to generate")
    print(f"🤖 Model: {args.model_id}")
    print(f"🖥️  GPU: cuda:{args.gpu_id}")

    # ── Set GPU ──────────────────────────────────────────────────────
    os.environ["CUDA_VISIBLE_DEVICES"] = str(args.gpu_id)
    # Ensure torch sees the right device
    device = "cuda" if torch.cuda.is_available() else "cpu"

    # ── Load VoxCPM2 model ONCE ─────────────────────────────────────
    print("\n⏳ Loading VoxCPM2 model (one-time load)...")
    try:
        # optimize=False is CRITICAL for Tesla P100 compatibility
        model = VoxCPM.from_pretrained(args.model_id, load_denoiser=False, optimize=False)
    except Exception as e:
        print(f"❌ Failed to load model: {e}")
        sys.exit(1)

    print("✅ Model loaded and ready.\n", flush=True)

    # ── Process each scene ───────────────────────────────────────────
    success_count = 0
    skip_count = 0

    for idx, item in enumerate(batch):
        text       = item.get("text", "")
        output_wav = item.get("output", "")

        if not text or not output_wav:
            print(f"⚠️  Scene {idx+1}: missing text or output path — skipping.", flush=True)
            continue

        if os.path.exists(output_wav):
            print(f"✅ Scene {idx+1}/{len(batch)}: already exists — skipping.", flush=True)
            skip_count += 1
            continue

        os.makedirs(os.path.dirname(os.path.abspath(output_wav)), exist_ok=True)

        cleaned = clean_hindi_text(text)
        if not cleaned:
            print(f"⚠️  Scene {idx+1}: empty text after cleaning — skipping.", flush=True)
            continue

        print(f"\n🎙️  Scene {idx+1}/{len(batch)}: {cleaned[:60]}...", flush=True)

        try:
            print(f"   ⚡ Generating scene {idx+1}...", end="", flush=True)
            # VoxCPM generate returns a numpy array
            if args.reference_wav:
                wav = model.generate(text=cleaned, reference_wav_path=args.reference_wav)
            else:
                wav = model.generate(text=cleaned)
            print(" Done.", flush=True)

            # Save audio
            sf.write(output_wav, wav, 48000)
            
            if os.path.exists(output_wav):
                print(f"   ✅ Saved: {output_wav}", flush=True)
                success_count += 1
            else:
                print(f"   ❌ File not written? {output_wav}", flush=True)

        except Exception as e:
            print(f"   ❌ Error on scene {idx+1}: {e}")

    print(f"\n🏁 Batch complete: {success_count} generated, {skip_count} skipped, "
          f"{len(batch) - success_count - skip_count} failed.")


if __name__ == "__main__":
    main()
