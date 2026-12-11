#!/usr/bin/env python3
"""Run Cohere Transcribe 2 Nano (community ONNX conversion) on CPU and measure it.

Downloads whisperian/cohere-transcribe-2.0-nano-onnx from Hugging Face,
unpacks it, downloads four short test clips, transcribes them with
ONNX Runtime on the CPU, and writes timings + transcripts to JSON.

Setup (Python 3.11+):
    pip install onnxruntime soundfile huggingface_hub tokenizers numpy
    pip install torch --index-url https://download.pytorch.org/whl/cpu
    Also needs ffmpeg on PATH to convert the Barcelona mp3 clip to wav.
    python run-cohere-nano.py

The model is Cohere's (Apache 2.0); the ONNX bundle is a community
conversion by whisperian, not an official Cohere release.
"""
import json
import re
import resource
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE / "cohere-nano-work"
MODEL_REPO = "whisperian/cohere-transcribe-2.0-nano-onnx"

CLIPS = [
    {
        "name": "fleurs_en",
        "url": "https://huggingface.co/datasets/hf-internal-testing/dummy-audio-samples/resolve/main/fleurs_en_us_test_0346.wav",
        "language": "en",
        "mode": "verbatim",
        "timestamps": True,
        # Reference transcript printed on the Cohere model card.
        "reference": ("Their thermal behavior is not as steady as large caves on Earth that often "
                      "maintain a fairly constant temperature, but is consistent with these being "
                      "deep holes in the ground, said Glenn Cushing of the United States Geological "
                      "Survey Astrogeology Team and of Northern Arizona University located in "
                      "Flagstaff, Arizona."),
    },
    {
        "name": "nano_test_en",
        "url": "https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano/resolve/main/tests/audio/en_us-1671__row_000110.wav",
        "language": "en",
        "mode": "verbatim",
        "timestamps": False,
        "reference": None,  # test clip from the model repo; no published transcript
    },
    {
        "name": "bcn_weather_verbatim",
        "file": "bcn_weather.wav",
        "url": "https://huggingface.co/datasets/hf-internal-testing/dummy-audio-samples/resolve/main/bcn_weather.mp3",
        "language": "en",
        "mode": "verbatim",
        "timestamps": False,
        "reference": ("Yesterday it was, uh, 35 degrees in Barcelona, but today the temperature "
                      "will go go down to minus, uh, 20 degrees."),
    },
    {
        "name": "bcn_weather_clean",
        "file": "bcn_weather.wav",
        "language": "en",
        "mode": "clean",
        "timestamps": False,
        "reference": ("Yesterday it was 35 degrees in Barcelona, but today the temperature "
                      "will go down to minus 20 degrees."),
    },
    {
        "name": "fleur_es_auto",
        "url": "https://huggingface.co/datasets/hf-internal-testing/dummy-audio-samples/resolve/main/fleur_es_sample.wav",
        "language": "auto",
        "mode": "verbatim",
        "timestamps": False,
        "reference": "Esto parece tener sentido, ya que en la Tierra no se percibe su movimiento, ¿cierto?",
    },
]


def normalize(text):
    text = text.lower()
    text = re.sub(r"[^\w\s']", " ", text, flags=re.UNICODE)
    return text.split()


def wer(reference, hypothesis):
    ref, hyp = normalize(reference), normalize(hypothesis)
    # Levenshtein over words.
    prev = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        cur = [i]
        for j, h in enumerate(hyp, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (r != h)))
        prev = cur
    return prev[-1], len(ref)


def download(url, dest):
    if dest.exists():
        return
    print(f"downloading {dest.name}")
    urllib.request.urlretrieve(url, dest)


def main():
    WORK.mkdir(exist_ok=True)
    bundle = WORK / "nano-onnx"
    unpacked = WORK / "model-unpacked"
    audio_dir = WORK / "audio"
    audio_dir.mkdir(exist_ok=True)

    if not bundle.exists():
        from huggingface_hub import snapshot_download
        t0 = time.time()
        snapshot_download(MODEL_REPO, local_dir=str(bundle))
        print(f"model download: {time.time() - t0:.1f} s")
    download_bytes = sum(p.stat().st_size for p in bundle.rglob("*")
                         if p.is_file() and ".cache" not in p.parts and "__pycache__" not in p.parts)
    if not unpacked.exists():
        t0 = time.time()
        subprocess.run([sys.executable, str(bundle / "unpack.py"), "--source", str(bundle),
                        "--output", str(unpacked), "--timestamps"], check=True)
        print(f"unpack: {time.time() - t0:.1f} s")
    unpacked_bytes = sum(p.stat().st_size for p in unpacked.rglob("*") if p.is_file())

    for clip in CLIPS:
        if "url" in clip:
            download(clip["url"], audio_dir / Path(clip["url"]).name)
    # The Barcelona clip ships as mp3; the runner wants mono 16 kHz wav.
    if not (audio_dir / "bcn_weather.wav").exists():
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(audio_dir / "bcn_weather.mp3"),
                        "-ar", "16000", "-ac", "1", str(audio_dir / "bcn_weather.wav")], check=True)

    sys.path.insert(0, str(bundle))
    import numpy as np
    import onnxruntime as ort
    import soundfile as sf
    import torch
    from tokenizers import Tokenizer
    import transcribe as runner

    config = json.loads((unpacked / "config.json").read_text())["onnx_bundle"]
    threads = 4
    torch.set_num_threads(threads)
    ort.disable_telemetry_events()

    def load_sessions(with_timestamps):
        graphs = ["encoder/model.onnx", "cache_init/model.onnx", "decoder/model.onnx"]
        if with_timestamps:
            graphs[0] = "encoder/model_with_timestamps.onnx"
            graphs.append("alignment/model.onnx")
        sessions = []
        for graph in graphs:
            options = ort.SessionOptions()
            options.intra_op_num_threads = threads
            options.inter_op_num_threads = 1
            options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
            options.enable_cpu_mem_arena = graph == "decoder/model.onnx"
            sessions.append(ort.InferenceSession(str(unpacked / graph), options,
                                                 providers=["CPUExecutionProvider"]))
        return sessions

    t0 = time.time()
    sessions = load_sessions(with_timestamps=True)
    tokenizer = Tokenizer.from_file(str(unpacked / "tokenizer.json"))
    tables = np.fromfile(unpacked / "frontend.f32", dtype="<f4")
    from word_timestamps import WordAligner
    settings = json.loads((unpacked / "processor_config.json").read_text())
    aligner = WordAligner(unpacked, tokenizer, settings)
    load_seconds = time.time() - t0
    print(f"model load (4 sessions incl. timestamps): {load_seconds:.2f} s")

    results = {"model_repo": MODEL_REPO, "download_bytes": download_bytes,
               "unpacked_bytes": unpacked_bytes, "load_seconds": round(load_seconds, 3),
               "threads": threads, "clips": []}
    with torch.inference_mode():
        for clip in CLIPS:
            fname = clip.get("file") or Path(clip["url"]).name
            audio, rate = sf.read(audio_dir / fname, dtype="float32")
            seconds = len(audio) / rate
            use_aligner = aligner if clip["timestamps"] else None
            t0 = time.time()
            texts, words, offset = [], [], 0
            for chunk in runner.chunks(audio, config):
                text, timed, _ = runner.transcribe_chunk(
                    chunk, config, tables, sessions, tokenizer,
                    clip["language"], clip["mode"], use_aligner, offset / rate)
                if text:
                    texts.append(text)
                words.extend(timed)
                offset += len(chunk)
            wall = time.time() - t0
            text = " ".join(texts)
            entry = {"name": clip["name"], "file": fname, "audio_seconds": round(seconds, 2),
                     "language": clip["language"], "mode": clip["mode"],
                     "wall_seconds": round(wall, 3),
                     "real_time_factor": round(wall / seconds, 3), "text": text}
            if clip["reference"]:
                errors, ref_words = wer(clip["reference"], text)
                entry["reference"] = clip["reference"]
                entry["word_errors"] = errors
                entry["reference_words"] = ref_words
                entry["wer_percent"] = round(100 * errors / ref_words, 1)
            if words:
                entry["words"] = words
            results["clips"].append(entry)
            print(f"{clip['name']}: {seconds:.2f}s audio in {wall:.2f}s "
                  f"(RTF {wall / seconds:.3f}) -> {text[:100]}")

    results["peak_rss_mib"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
    out = HERE / "run-cohere-nano.json"
    out.write_text(json.dumps(results, indent=1, ensure_ascii=False))
    print(f"peak RSS: {results['peak_rss_mib']} MiB; wrote {out}")


if __name__ == "__main__":
    main()
