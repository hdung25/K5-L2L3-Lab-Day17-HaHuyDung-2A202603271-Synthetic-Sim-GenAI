"""Sinh ảnh dashcam theo 5 nhóm kịch bản bằng Stable Diffusion 1.5 (bản fine-tune ảnh thật) trên GPU.

    python scripts/gen_ai_images.py --prompts scripts/ai_prompts.json --out out/ai_candidates --n 2

Mỗi prompt sinh `--n` ảnh với seed = seed gốc + i. Ảnh ứng viên lưu ở out/ (không commit);
ảnh được chọn mới chép vào ai_images/ với tên g<nhóm>_<số>.png.
"""
import argparse
import json
from pathlib import Path

import torch
from diffusers import AutoencoderKL, DPMSolverMultistepScheduler, StableDiffusionPipeline

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--prompts", type=Path, required=True)
parser.add_argument("--out", type=Path, required=True)
parser.add_argument("--model", default="SG161222/Realistic_Vision_V5.1_noVAE")
parser.add_argument("--vae", default="stabilityai/sd-vae-ft-mse")
parser.add_argument("--n", type=int, default=2)
parser.add_argument("--steps", type=int, default=30)
parser.add_argument("--cfg", type=float, default=6.5)
parser.add_argument("--width", type=int, default=768)
parser.add_argument("--height", type=int, default=432)
args = parser.parse_args()

spec = json.loads(args.prompts.read_text(encoding="utf-8"))
negative = spec["negative"]
vae = AutoencoderKL.from_pretrained(args.vae, torch_dtype=torch.float16)
pipe = StableDiffusionPipeline.from_pretrained(args.model, vae=vae, torch_dtype=torch.float16,
                                               safety_checker=None, requires_safety_checker=False)
pipe.scheduler = DPMSolverMultistepScheduler.from_config(pipe.scheduler.config, use_karras_sigmas=True,
                                                         algorithm_type="dpmsolver++", solver_order=2)
pipe = pipe.to("cuda")
pipe.enable_attention_slicing()
pipe.vae.enable_slicing()

args.out.mkdir(parents=True, exist_ok=True)
log = []
for name, item in spec["prompts"].items():
    for i in range(args.n):
        seed = item["seed"] + i
        dst = args.out / f"{name}_s{seed}.png"
        if not dst.exists():
            gen = torch.Generator("cuda").manual_seed(seed)
            image = pipe(item["prompt"], negative_prompt=negative, width=args.width, height=args.height,
                         num_inference_steps=args.steps, guidance_scale=args.cfg, generator=gen).images[0]
            image.save(dst)
        log.append({"file": dst.name, "prompt_id": name, "seed": seed})
        print("ok", dst.name, flush=True)
(args.out / "generation_log.json").write_text(json.dumps(
    {"model": args.model, "vae": args.vae, "steps": args.steps, "cfg": args.cfg,
     "size": [args.width, args.height], "negative": negative, "images": log}, indent=1), encoding="utf-8")
