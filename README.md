# MarianMT Local Translator

This project provides a versatile local translation tool powered by Hugging Face's MarianMT models. It offers both a command-line interface (CLI) and an HTTP server (synchronous and asynchronous versions) for flexible usage.

---

## Table of Contents

- [English](#english)
- [Svenska (Swedish)](#svenska-swedish)
- [中文 (Chinese)](#中文-chinese)

---

## English

### Features

- **Multiple Interfaces**: Use it as a command-line tool or as a web service.
- **Automatic Language Detection**: Automatically detects the source language (optimized for short texts, with a focus on Chinese, English, and several European languages).
- **Asynchronous Server**: The `translate_cli_async.py` script provides a non-blocking HTTP server for better performance under load.
- **Device Selection**: Automatically uses CUDA if available, with a manual override to CPU.
- **Fast Mode**: A `--fast` option to use smaller, CPU-optimized models for quicker translations.
- **Model Caching**: Loaded models are cached in memory to speed up subsequent requests.

### Requirements

- Python 3.6+
- PyTorch
- Transformers
- Flask
- langid

### Installation

1.  Clone the repository.
2.  Install the required packages:
    ```bash
    pip install torch transformers flask langid
    ```

### Usage

#### 1. Command-Line Interface (CLI)

**Translate a single piece of text:**
```bash
# Auto-detect language (e.g., English to Chinese)
python translate_cli.py --text "Hello world"

# Specify translation direction
python translate_cli.py --text "Hej världen" --direction "sv-en"
```

**Translate a file (one sentence per line):**
```bash
python translate_cli.py --file your_file.txt --direction "zh-en"
```

#### 2. HTTP Server Mode

Start the server. For better performance, use the asynchronous version.

**Start the asynchronous server (recommended):**
```bash
python translate_cli_async.py --server
```

**Start the synchronous server:**
```bash
python translate_cli.py --server
```

Once the server is running, send a POST request to the `/translate` endpoint.

**Example using `curl`:**
```bash
# Auto-detect language and translate
curl -X POST -H "Content-Type: application/json" \
  -d '{"text": "This is a test."}' \
  http://127.0.0.1:5005/translate

# Specify direction (e.g., Swedish to English)
curl -X POST -H "Content-Type: application/json" \
  -d '{"text": "Sverige är ett vackert land.", "direction": "sv-en"}' \
  http://127.0.0.1:5005/translate
```

---

## Svenska (Swedish)

### Funktioner

- **Flera gränssnitt**: Använd det som ett kommandoradsverktyg (CLI) eller som en webbtjänst.
- **Automatisk språkdetektering**: Känner automatiskt av källspråket (optimerad för korta texter, med fokus på kinesiska, engelska och flera europeiska språk).
- **Asynkron server**: Skriptet `translate_cli_async.py` tillhandahåller en icke-blockerande HTTP-server för bättre prestanda under belastning.
- **Val av enhet**: Använder automatiskt CUDA om det är tillgängligt, med möjlighet att manuellt byta till CPU.
- **Snabbläge**: Ett `--fast`-alternativ för att använda mindre, CPU-optimerade modeller för snabbare översättningar.
- **Modell-cache**: Laddade modeller cachelagras i minnet för att snabba upp efterföljande förfrågningar.

### Krav

- Python 3.6+
- PyTorch
- Transformers
- Flask
- langid

### Installation

1.  Klona repot.
2.  Installera de nödvändiga paketen:
    ```bash
    pip install torch transformers flask langid
    ```

### Användning

#### 1. Kommandoradsgränssnitt (CLI)

**Översätt en enskild text:**
```bash
# Automatisk språkdetektering (t.ex. engelska till kinesiska)
python translate_cli.py --text "Hello world"

# Ange översättningsriktning
python translate_cli.py --text "Hej världen" --direction "sv-en"
```

**Översätt en fil (en mening per rad):**
```bash
python translate_cli.py --file din_fil.txt --direction "zh-en"
```

#### 2. HTTP-serverläge

Starta servern. För bättre prestanda, använd den asynkrona versionen.

**Starta den asynkrona servern (rekommenderas):**
```bash
python translate_cli_async.py --server
```

**Starta den synkrona servern:**
```bash
python translate_cli.py --server
```

När servern körs, skicka en POST-förfrågan till `/translate`-slutpunkten.

**Exempel med `curl`:**
```bash
# Autodetektera språk och översätt
curl -X POST -H "Content-Type: application/json" \
  -d '{"text": "This is a test."}' \
  http://127.0.0.1:5005/translate

# Ange riktning (t.ex. svenska till engelska)
curl -X POST -H "Content-Type: application/json" \
  -d '{"text": "Sverige är ett vackert land.", "direction": "sv-en"}' \
  http://127.0.0.1:5005/translate
```

---

## 中文 (Chinese)

### 功能特性

- **多种接口**: 可作为命令行工具 (CLI) 或 HTTP Web 服务使用。
- **自动语言检测**: 自动检测源语言（针对短文本优化，侧重于中文、英文和几种欧洲语言）。
- **异步服务器**: `translate_cli_async.py` 脚本提供了一个非阻塞的 HTTP 服务器，以在负载下获得更好的性能。
- **设备选择**: 如果有可用的 CUDA，则自动使用，同时支持手动切换到 CPU。
- **快速模式**: 提供 `--fast` 选项以使用更小的、为 CPU 优化的模型，以实现更快的翻译。
- **模型缓存**: 已加载的模型会缓存在内存中，以加快后续请求的速度。

### 环境要求

- Python 3.6+
- PyTorch
- Transformers
- Flask
- langid

### 安装

1.  克隆本仓库。
2.  安装所需依赖包：
    ```bash
    pip install torch transformers flask langid
    ```

### 使用说明

#### 1. 命令行接口 (CLI)

**翻译单条文本：**
```bash
# 自动检测语言（例如，英文到中文）
python translate_cli.py --text "Hello world"

# 指定翻译方向
python translate_cli.py --text "Hej världen" --direction "sv-en"
```

**翻译文件（每行一个句子）：**
```bash
python translate_cli.py --file your_file.txt --direction "zh-en"
```

#### 2. HTTP 服务器模式

启动服务器。为获得更好的性能，请使用异步版本。

**启动异步服务器（推荐）：**
```bash
python translate_cli_async.py --server
```

**启动同步服务器：**
```bash
python translate_cli.py --server
```

服务器运行后，向 `/translate` 端点发送 POST 请求。

**使用 `curl` 的示例：**
```bash
# 自动检测语言并翻译
curl -X POST -H "Content-Type: application/json" \
  -d '{"text": "This is a test."}' \
  http://127.0.0.1:5005/translate

# 指定方向（例如，瑞典语到英语）
curl -X POST -H "Content-Type: application/json" \
  -d '{"text": "Sverige är ett vackert land.", "direction": "sv-en"}' \
  http://127.0.0.1:5005/translate
```
