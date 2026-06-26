#!/usr/bin/env python3
import os
import shutil
from pathlib import Path
from huggingface_hub import hf_hub_download

def download_models():
    # Repos
    v3_repo = "pnnbao-ump/VieNeu-TTS-v3-Turbo"
    codec_repo = "OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX"

    # Destination directories
    base_dir = Path(__file__).resolve().parents[1]
    onnx_dir = base_dir / "onnx_flat"
    codec_dir = base_dir / "codec_flat"

    onnx_dir.mkdir(exist_ok=True)
    codec_dir.mkdir(exist_ok=True)

    # 1. Download V3 Files (ONNX files are in the 'onnx/' subfolder, but we save them flat)
    v3_files_flat = {
        "config.json": "config.json",
        "tokenizer.json": "tokenizer.json",
        "onnx/vieneu_prefill.onnx": "vieneu_prefill.onnx",
        "onnx/vieneu_prefill_quant.onnx": "vieneu_prefill_quant.onnx",
        "onnx/vieneu_decode_step.onnx": "vieneu_decode_step.onnx",
        "onnx/vieneu_decode_step_quant.onnx": "vieneu_decode_step_quant.onnx",
        "onnx/vieneu_acoustic_cached.onnx": "vieneu_acoustic_cached.onnx",
        "onnx/vieneu_acoustic_cached_quant.onnx": "vieneu_acoustic_cached_quant.onnx",
        "onnx/vieneu_backbone_shared.data": "vieneu_backbone_shared.data",
        "onnx/vieneu_v3_heads.npz": "vieneu_v3_heads.npz",
    }

    print("Downloading ONNX models...")
    for src, dst in v3_files_flat.items():
        print(f"Downloading {src} -> {onnx_dir / dst}")
        try:
            cached_path = hf_hub_download(repo_id=v3_repo, filename=src, repo_type="model")
            shutil.copy(cached_path, onnx_dir / dst)
        except Exception as e:
            # Log and continue
            print(f"Skipped/Failed {src}: {e}")

    # 2. Download Codec Files (already flat)
    codec_files = [
        "moss_audio_tokenizer_decode_full.onnx",
        "moss_audio_tokenizer_decode_shared.data",
        "moss_audio_tokenizer_encode.onnx",
        "moss_audio_tokenizer_encode.data",
    ]

    print("\nDownloading Codec models...")
    for filename in codec_files:
        print(f"Downloading {filename} -> {codec_dir / filename}")
        try:
            cached_path = hf_hub_download(repo_id=codec_repo, filename=filename, repo_type="model")
            shutil.copy(cached_path, codec_dir / filename)
        except Exception as e:
            print(f"Skipped/Failed {filename}: {e}")

    print("\nDownload complete!")

if __name__ == "__main__":
    download_models()
