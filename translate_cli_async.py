#!/usr/bin/env python3
import argparse
import sys
import torch
from transformers import MarianMTModel, MarianTokenizer
from flask import Flask, request, jsonify
from threading import Thread
from queue import Queue
import langid
import time

# ======================
# Model Cache
# ======================
MODEL_CACHE = {}

# ======================
# Language detection optimized for short texts
# ======================
def is_latin(text):
    """Check if the text consists entirely of Latin letters"""
    return all('A' <= c <= 'Z' or 'a' <= c <= 'z' for c in text)

def detect_language(text):
    """Optimized for short texts, covering Chinese, English, European, and East Asian languages"""
    text = text.strip()
    if not text:
        return "en"

    lang, prob = langid.classify(text)

    # Correction for short texts
    if len(text) <= 10 and prob < 0.8:
        if is_latin(text):
            if any(c in "åäöÅÄÖ" for c in text):
                return "sv"
            elif any(c in "éèàçêÉÈÀÇÊ" for c in text):
                return "fr"
            else:
                return "en"
    return lang

# ======================
# Model Loading
# ======================
def load_model(direction, device="cpu", fast=False):
    key = f"{direction}-fast" if fast else direction
    if key not in MODEL_CACHE:
        if fast:
            model_name = f"Helsinki-NLP/opus-mt-tiny-{direction}"
        else:
            model_name = f"Helsinki-NLP/opus-mt-{direction}"
        print(f"🚀 Loading model: {model_name} ...")
        tokenizer = MarianTokenizer.from_pretrained(model_name)
        model = MarianMTModel.from_pretrained(model_name).to(device)
        MODEL_CACHE[key] = (tokenizer, model)
        print(f"✅ Model loaded on {device}")
    return MODEL_CACHE[key]

# ======================
# Translation Function
# ======================
def translate_text(texts, direction=None, device="cpu", fast=False):
    if isinstance(texts, str):
        texts = [texts]

    if direction is None:
        lang = detect_language(texts[0])
        # Simple rules: Chinese->English, English->Chinese, others default to English
        if lang == "zh":
            direction = "zh-en"
        elif lang == "en":
            direction = "en-zh"
        elif lang in {"sv","de","fr","es","it","ja","ko"}:
            direction = f"{lang}-en"
        else:
            direction = "en-zh"

    tokenizer, model = load_model(direction, device, fast)
    inputs = tokenizer(texts, return_tensors="pt", padding=True, truncation=True).to(device)
    translated = model.generate(**inputs, max_length=512)
    outputs = [tokenizer.decode(t, skip_special_tokens=True) for t in translated]
    return outputs, direction

# ======================
# CLI Mode
# ======================
def cli_mode(args):
    device = "cuda" if args.device == "auto" and torch.cuda.is_available() else args.device
    print(f"💡 Using device: {device}")
    print("⚙️ Translating, please wait...")

    lines = []
    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            lines = [l.strip() for l in f if l.strip()]
    else:
        lines = [args.text]

    start_time = time.time()
    results, direction = translate_text(lines, args.direction, device, fast=args.fast)
    elapsed = time.time() - start_time

    print(f"✅ Translation complete (Direction {direction}, time taken {elapsed:.3f}s):\n")
    for line in results:
        print(line)

# ======================
# Asynchronous HTTP Service
# ======================
class AsyncTranslator:
    def __init__(self, device="cpu", fast=False):
        self.queue = Queue()
        self.device = device
        self.fast = fast
        self.running = True
        self.thread = Thread(target=self.worker_loop, daemon=True)
        self.thread.start()

    def worker_loop(self):
        while self.running:
            try:
                job = self.queue.get(timeout=0.1)
            except:
                continue
            text, direction, result_queue = job
            start_time = time.time()
            outputs, used_dir = translate_text(text, direction, self.device, self.fast)
            elapsed = time.time() - start_time
            result_queue.put((outputs, used_dir, elapsed)) # No translation needed for code

    def submit(self, text, direction=None):
        result_queue = Queue()
        self.queue.put((text, direction, result_queue))
        return result_queue

    def stop(self):
        self.running = False
        self.thread.join()

def server_mode(port, device, fast=False):
    app = Flask(__name__)
    translator = AsyncTranslator(device=device, fast=fast)

    @app.route("/translate", methods=["POST"])
    def translate_api():
        data = request.get_json(force=True)
        text = data.get("text")
        direction = data.get("direction")
        if not text:
            return jsonify({"error": "Missing 'text' field"}), 400

        result_queue = translator.submit(text, direction)
        outputs, used_dir, elapsed = result_queue.get()  # Blocks until completion
        return jsonify({
            "translation": outputs,
            "direction": used_dir,
            "elapsed_sec": round(elapsed, 3)
        })

    print(f"🚀 翻译服务已启动，端口 {port}, 使用设备 {device}, 快速模式 {fast}")
    print(f"🚀 Translation service started on port {port}, using device {device}, fast mode {fast}")
    try:
        app.run(host="0.0.0.0", port=port)
    finally:
        translator.stop()

# ======================
# Main Entry Point
# ======================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Intelligent MarianMT Local Translator (Async HTTP + CLI + Translation Time)")
    parser.add_argument("--text", help="Input text")
    parser.add_argument("--direction", help="Translation direction, e.g., en-zh, zh-en, en-sv, sv-en")
    parser.add_argument("--device", default="auto", choices=["auto", "cpu", "cuda"], help="Device to run on")
    parser.add_argument("--file", help="Batch translate from a file, one line per entry")
    parser.add_argument("--server", action="store_true", help="Enable HTTP server mode")
    parser.add_argument("--port", type=int, default=5005, help="HTTP server port")
    parser.add_argument("--fast", action="store_true", help="Use fast small model (CPU optimized)")

    args = parser.parse_args()

    if args.server:
        device = "cuda" if torch.cuda.is_available() else "cpu"
        server_mode(args.port, device, fast=args.fast)
    elif not args.text and not args.file:
        print("❗ Please provide --text or --file argument.")
        sys.exit(1)
    else:
        cli_mode(args)
