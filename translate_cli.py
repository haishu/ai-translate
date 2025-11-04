#!/usr/bin/env python3
import argparse
import sys
import torch
from transformers import MarianMTModel, MarianTokenizer
from flask import Flask, request, Response
import json
import langid

# ======================
# Model Cache
# ======================
MODEL_CACHE = {}

# ======================
# Language detection optimized for short texts
# ======================
def detect_language(text):
    """Language detection optimized for short texts, covering Chinese, English, European, and East Asian languages"""
    text = text.strip()
    if not text:
        return "en"

    # Prioritize Chinese
    zh_count = sum('\u4e00' <= c <= '\u9fff' for c in text)
    if zh_count / max(len(text), 1) > 0.2:
        return "zh"

    # Use langid.py
    lang, prob = langid.classify(text)

    # Correction for short texts
    if len(text) <= 10 and prob < 0.8:
        # Check for all letters -> possibly European or English
        if all(c.isalpha() for c in text):
            # Example for Swedish characters
            if any(c in "åäöÅÄÖ" for c in text):
                return "sv"
            # Example for French characters
            elif any(c in "éèàçêÉÈÀÇÊ" for c in text):
                return "fr"
            else:
                return "en"
        # Check for Japanese characters
        if any('\u3040' <= c <= '\u30ff' for c in text):
            return "ja"
        # Check for Korean characters
        if any('\uac00' <= c <= '\ud7af' for c in text):
            return "ko"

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
# Core Translation Function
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

    results, direction = translate_text(lines, args.direction, device, fast=args.fast)
    print(f"✅ Translation complete (Direction {direction}):\n")
    for line in results:
        print(line)

# ======================
# HTTP Server Mode
# ======================
def server_mode(port, device, fast=False):
    app = Flask(__name__)

    @app.route("/translate", methods=["POST"])
    def translate_api():
        data = request.get_json(force=True)
        text = data.get("text")
        direction = data.get("direction")
        if not text:
            return Response(
                json.dumps({"error": "Missing 'text' field"}, ensure_ascii=False),
                mimetype="application/json"
            ), 400
        outputs, used_dir = translate_text(text, direction, device, fast)
        return Response(
            json.dumps({"translation": outputs, "direction": used_dir}, ensure_ascii=False),
            mimetype="application/json"
        )

    print(f"🚀 Translation service started on port {port}, using device {device}, fast mode {fast}")
    app.run(host="0.0.0.0", port=port)

# ======================
# Main Entry Point
# ======================
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Intelligent MarianMT Local Translator (Short Text Optimized)")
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
