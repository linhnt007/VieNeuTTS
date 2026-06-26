import argparse
import time
import sys
import subprocess
import numpy as np
from pathlib import Path
from vieneu import Vieneu

def float32_to_pcm16(audio_float):
    """Convert float32 [-1, 1] numpy array to int16 bytes"""
    return (audio_float * 32767).clip(-32768, 32767).astype(np.int16).tobytes()

def play_text_stream(text, tts, voice_data=None):
    """Streams text-to-speech audio chunks directly to the system speaker in real-time"""
    print(f"\n🗣️ Playing text: \"{text[:60]}...\"")
    print("⏳ Initializing audio stream...")
    
    start_time = time.time()
    first_chunk_played = False
    
    # 1. Try playing using Linux built-in 'aplay' via subprocess (Zero-dependency)
    if sys.platform.startswith('linux'):
        try:
            aplay_cmd = ['aplay', '-t', 'raw', '-f', 'S16_LE', '-r', str(tts.sample_rate)]
            player_process = subprocess.Popen(aplay_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            for chunk in tts.infer_stream(text, voice=voice_data):
                if not first_chunk_played:
                    latency = time.time() - start_time
                    print(f"⚡ Audio started playing (Time to first chunk: {latency:.3f}s)")
                    first_chunk_played = True
                
                pcm_bytes = float32_to_pcm16(chunk)
                player_process.stdin.write(pcm_bytes)
                player_process.stdin.flush()
                
            player_process.stdin.close()
            player_process.wait()
            print("🎵 Playback completed successfully.")
            return
        except FileNotFoundError:
            print("⚠️ 'aplay' not found on system. Trying fallback player...")
        except Exception as e:
            print(f"⚠️ Linux built-in playback failed: {e}. Trying fallback player...")

    # 2. Fallback to sounddevice (PortAudio) for cross-platform support
    try:
        import sounddevice as sd
        with sd.OutputStream(samplerate=tts.sample_rate, channels=1, dtype='float32') as stream:
            for chunk in tts.infer_stream(text, voice=voice_data):
                if not first_chunk_played:
                    latency = time.time() - start_time
                    print(f"⚡ Audio started playing (Time to first chunk: {latency:.3f}s)")
                    first_chunk_played = True
                
                stream.write(chunk)
        print("🎵 Playback completed successfully.")
    except Exception as e:
        print(f"❌ Audio playback error: {e}")
        print("💡 Hint: If you are on Linux, ensure 'aplay' is installed. On Windows/macOS, ensure the 'PortAudio' library is installed.")

def main():
    parser = argparse.ArgumentParser(description="VieNeu-TTS Real-time Speaker Streaming Playback")
    parser.add_argument("--text", help="Text sentence to speak directly")
    parser.add_argument("--input", help="Path to input text file or folder containing .txt files")
    parser.add_argument("--voice", default="Ngọc Lan", help="Voice preset name (default: Ngọc Lan)")
    parser.add_argument("--mode", default="v3turbo", choices=["v3turbo", "standard"], 
                        help="TTS Engine Mode ('v3turbo' for ONNX, 'standard' for GGUF CPU)")
    args = parser.parse_args()

    if not args.text and not args.input:
        parser.error("At least one of --text or --input is required.")

    # Initialize VieNeu
    print(f"⏳ Initializing VieNeu-TTS in '{args.mode}' mode...")
    kwargs = {"gguf_filename": None} if args.mode == "standard" else {}
    tts = Vieneu(mode=args.mode, **kwargs)

    # Resolve Voice
    voice_data = None
    if args.voice:
        try:
            voice_data = tts.get_preset_voice(args.voice)
            print(f"👤 Selected voice: {args.voice}")
        except Exception:
            print(f"⚠️ Voice '{args.voice}' not found. Using default voice.")

    # Process and Play
    if args.text:
        play_text_stream(args.text, tts, voice_data)
    
    elif args.input:
        input_path = Path(args.input)
        if input_path.is_file():
            with open(input_path, "r", encoding="utf-8") as f:
                text = f.read().strip()
            if text:
                play_text_stream(text, tts, voice_data)
            else:
                print("❌ Input file is empty.")
        elif input_path.is_dir():
            txt_files = list(input_path.glob("*.txt"))
            if not txt_files:
                print(f"❌ No .txt files found in directory: {input_path}")
                return
            
            print(f"Found {len(txt_files)} text files. Starting playlist playback...")
            for txt_file in txt_files:
                print(f"\n📄 Playing file: {txt_file.name}")
                with open(txt_file, "r", encoding="utf-8") as f:
                    text = f.read().strip()
                if text:
                    play_text_stream(text, tts, voice_data)
                else:
                    print(f"⏩ Skipping empty file: {txt_file.name}")

if __name__ == "__main__":
    main()
