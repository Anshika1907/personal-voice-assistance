import asyncio
import os
import tempfile
import time
from collections import deque

import edge_tts
import numpy as np
import sounddevice as sd
import soundfile as sf
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

VOICE = "en-GB-RyanNeural"


async def _generate_speech(text: str, output_path: str):
    communicate = edge_tts.Communicate(text, VOICE, rate="+10%")
    await communicate.save(output_path)


def speak(text: str):
    """Speaks with crisp British neural voice (edge-tts) and never freezes."""
    print(f"\nJARVIS: {text}")
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp:
            tmp_path = tmp.name
        asyncio.run(_generate_speech(text, tmp_path))
        data, samplerate = sf.read(tmp_path)
        sd.play(data, samplerate)
        sd.wait()
    except Exception as e:
        print(f"(Voice error: {e})")
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


def listen(
    sample_rate: int = 16000,
    silence_seconds: float = 2.0,
    max_seconds: float = 20.0,
    threshold: int = 30,
    boost: int = 5,
) -> str:
    """Listens with a pre-roll buffer and transcribes using Groq Whisper with fallback."""
    time.sleep(0.1)
    print("\nListening...")
    chunk_duration = 0.2
    chunk_size = int(sample_rate * chunk_duration)
    silence_chunks_needed = int(silence_seconds / chunk_duration)

    pre_roll = deque(maxlen=4)
    frames = []
    speech_started = False
    silent_chunks = 0
    max_chunks = int(max_seconds / chunk_duration)
    tmp_wav = None

    try:
        with sd.InputStream(
            samplerate=sample_rate, channels=1, dtype="int16", blocksize=chunk_size
        ) as stream:
            for _ in range(max_chunks):
                data, _ = stream.read(chunk_size)
                volume = np.abs(data).mean()

                if not speech_started:
                    pre_roll.append(data.copy())
                    if volume > threshold:
                        speech_started = True
                        frames.extend(pre_roll)
                        silent_chunks = 0
                else:
                    frames.append(data.copy())
                    if volume < threshold:
                        silent_chunks += 1
                        if silent_chunks >= silence_chunks_needed:
                            break
                    else:
                        silent_chunks = 0

        if not frames or len(frames) < 4:
            return ""

        print("Recognizing...")
        audio_np = np.concatenate(frames, axis=0)
        audio_np = np.clip(audio_np.astype(np.int32) * boost, -32768, 32767).astype(
            np.int16
        )

        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            tmp_wav = tmp.name
        sf.write(tmp_wav, audio_np, sample_rate)

        t0 = time.time()
        with open(tmp_wav, "rb") as audio_file:
            audio_bytes = audio_file.read()

        text = ""
        for stt_model in ("whisper-large-v3-turbo", "whisper-large-v3"):
            try:
                transcription = groq_client.audio.transcriptions.create(
                    file=(os.path.basename(tmp_wav), audio_bytes),
                    model=stt_model,
                    language="en",
                )
                text = transcription.text.strip()
                print(f"You: {text}  [{stt_model}: {time.time() - t0:.2f}s]")
                break
            except Exception as stt_err:
                if "429" in str(stt_err):
                    print(f"({stt_model} quota reached, trying fallback...)")
                    continue
                raise

        return text
    except Exception as e:
        print(f"(Speech error: {e})")
        return ""
    finally:
        if tmp_wav and os.path.exists(tmp_wav):
            try:
                os.remove(tmp_wav)
            except OSError:
                pass