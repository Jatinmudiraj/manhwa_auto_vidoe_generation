import os
import argparse
import json
import torch
from diffusers import WanPipeline
from diffusers.utils import export_to_video
from PIL import Image
import config_video

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--image", type=str, required=True, help="Path to input image")
    parser.add_argument("--prompt", type=str, required=True, help="Video prompt")
    parser.add_argument("--output", type=str, required=True, help="Output video path")
    args = parser.parse_args()

    device = f"cuda:{config_video.WAN_GPU_ID}"
    dtype = torch.float16 if config_video.WAN_DTYPE == "float16" else torch.float32

    print(f"🎬 Loading Wan 2.1-I2V model: {config_video.WAN_MODEL_ID}...")
    pipe = WanPipeline.from_pretrained(
        config_video.WAN_MODEL_ID, 
        torch_dtype=dtype
    )
    pipe.to(device)

    print(f"🖼️ Loading image: {args.image}")
    input_image = Image.open(args.image).convert("RGB")
    input_image = input_image.resize((config_video.WAN_WIDTH, config_video.WAN_HEIGHT))

    print(f"🚀 Generating video with prompt: {args.prompt}")
    video_frames = pipe(
        prompt=args.prompt,
        image=input_image,
        num_frames=config_video.WAN_NUM_FRAMES,
        height=config_video.WAN_HEIGHT,
        width=config_video.WAN_WIDTH,
        num_inference_steps=30,
        guidance_scale=5.0
    ).frames[0]

    print(f"💾 Exporting to: {args.output}")
    export_to_video(video_frames, args.output, fps=config_video.WAN_FPS)
    print("✅ Video generation complete.")

if __name__ == "__main__":
    main()
