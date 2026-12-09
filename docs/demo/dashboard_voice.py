"""Render the dashboard's optional build-time voice asset with Kokoro-ONNX 0.5 and FFmpeg."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

from dashboard_data import build


def render(model, voices, output):
    engine = Kokoro(str(model), str(voices))
    result = {}
    with tempfile.TemporaryDirectory() as temp:
        wav = Path(temp) / "call.wav"
        for key, receipt in build()["receipts"].items():
            turns = receipt["turns"]
            chunks, starts, samples = [], [], 0
            for turn in turns:
                for text, voice, lang in zip(turn, ("af_heart", "bm_george"), ("en-us", "en-gb"), strict=True):
                    speech, rate = engine.create(text, voice=voice, lang=lang, speed=1.05)
                    if rate != 24000 or not len(speech) or not np.isfinite(speech).all():
                        raise ValueError(f"Invalid narration in receipt {key}")
                    starts.append(round(samples / rate, 3))
                    pause = np.zeros(round(rate * .28), dtype=np.float32)
                    chunks.extend([speech, pause])
                    samples += len(speech) + len(pause)
            sf.write(wav, np.concatenate(chunks), 24000)
            mp3 = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(wav), "-codec:a",
                                          "libmp3lame", "-b:a", "56k", "-f", "mp3", "pipe:1"])
            result[key] = dict(starts=starts, duration=samples / 24000,
                               transcript=hashlib.sha256(json.dumps(turns).encode()).hexdigest(),
                               mp3=base64.b64encode(mp3).decode())
            print(f"Rendered receipt {key} ({samples / 24000:.1f} seconds)", flush=True)
    output.write_text(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("voices", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    render(args.model, args.voices, args.output)
