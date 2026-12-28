# Soniox Captions for OBS

**English** | [한국어](README.md)

**Real-time speech-to-text captions + translation** for OBS Studio using the [Soniox](https://soniox.com) API.
Speak in any language and see both the original captions and translated subtitles displayed simultaneously.

---

## What is Soniox?

[Soniox](https://soniox.com) is a best-in-class real-time speech-to-text (STT) API.

- **Speed**: 249ms median latency — top of the industry
- **Accuracy**: 1.29% Word Error Rate (WER) — best-in-class precision
- **60+ languages**: Same accuracy and speed for Korean, Japanese, Chinese, and all non-English languages. Most competitors are "English-first" with accuracy dropping dramatically for other languages
- **Code-switching**: Automatically handles mid-sentence language switching (e.g., Korean → English)
- **Real-time translation**: Streaming translation for 3,600+ language pairs
- **Advanced endpointing**: Uses tone and meaning — not just silence — to detect when a speaker is done

![Daily.co STT Benchmark - Soniox leads in both speed and accuracy](docs/images/daily-co-benchmark.png)
*Source: [Daily.co (Pipecat) STT Benchmark](https://daily.co/blog/benchmarking-stt-for-voice-agents)*

> *"Most 'industry leaders' are English-first. Their accuracy drops off a cliff the moment you move into other languages. Soniox is the only speech API provider you can use today to build voice agents for all 8 billion people on Earth."*
> — [Soniox Blog](https://soniox.com/blog/soniox-named-best-in-class-for-voice-agents)

## Features

- **Real-time speech-to-text** (Soniox stt-rt-v6 model)
- **Real-time translation** — translated subtitles appear alongside original captions instantly (KO↔EN, KO↔JA, KO↔ZH, and more — 63 languages)
- Hotkey support (start/stop without opening Properties)
- Auto-reconnect on disconnect
- CJK font support
- Configurable font size

## Quick Start

### 1. Get Soniox API Key

Sign up at [soniox.com](https://soniox.com), register a payment method, add credits, and get your API key.

### 2. Download

[**Download Latest Release**](../../releases/latest)

| Platform | File |
|----------|------|
| macOS (Apple Silicon) | `soniox-caption-obs-x.x.x-macos-arm64.pkg` |
| macOS (Intel) | `soniox-caption-obs-x.x.x-macos-x86_64.pkg` |
| Windows | `soniox-caption-obs-x.x.x-windows-x64.zip` |
| Linux (Ubuntu) | `soniox-caption-obs-x.x.x-x86_64-linux-gnu.deb` |

### 3. Install

<details>
<summary><b>macOS</b></summary>

1. Quit OBS Studio
2. Download the `.pkg` for your Mac (Apple Silicon: `macos-arm64`, Intel: `macos-x86_64`)
3. Run the pkg. If macOS warns about an unidentified developer, go to **System Settings → Privacy & Security → Open Anyway**
4. Start OBS Studio → **Soniox Captions** in the source **+** list means it is installed

**Uninstall:** In OBS, go to **File** → **Show Settings Folder** → **plugins** folder → delete `soniox-caption-obs.plugin`
</details>

<details>
<summary><b>Windows</b></summary>

1. Quit OBS Studio
2. Download and unzip `soniox-caption-obs-x.x.x-windows-x64.zip`
3. Copy the extracted `soniox-caption-obs` folder into (create it if missing):
   ```
   C:\ProgramData\obs-studio\plugins\
   ```
   Resulting layout:
   ```
   C:\ProgramData\obs-studio\plugins\soniox-caption-obs\bin\64bit\soniox-caption-obs.dll
   C:\ProgramData\obs-studio\plugins\soniox-caption-obs\data\locale\en-US.ini
   ```
   > `ProgramData` is hidden — type `C:\ProgramData` directly into the Explorer address bar.
4. Start OBS Studio — **Soniox Captions** should appear in the Sources **+** list
5. No extra runtime (OpenSSL etc.) is required (OBS 31+, verified on OBS 33.0)

**Uninstall:** delete `C:\ProgramData\obs-studio\plugins\soniox-caption-obs`
</details>

<details>
<summary><b>Linux (Ubuntu)</b></summary>

```bash
sudo dpkg -i soniox-caption-obs-x.x.x-x86_64-linux-gnu.deb
```

Or manually copy to `~/.config/obs-studio/plugins/soniox-caption-obs/`
</details>

### 4. Usage

1. In OBS, click **+** in Sources → select **Soniox Captions**
2. Right-click the source → **Properties**:
   - Enter your **Soniox API Key**
   - Select **Audio Source** (e.g., Mic/Aux)
   - Choose **Language**
   - (Optional) Set **Display Mode** to Translation or Both and pick **Translate To**
   - (Optional) **Caption Hold After Speech** — how long captions stay after speech ends (default 4s, 0 = until next utterance)
3. Click **Test Connection** and check for `Test OK! API key is valid.` (a wrong key shows an error instead)
4. Click **Start Caption**
5. Speak into your microphone — captions appear in real-time!

### Hotkey

Assign a hotkey in **OBS Settings → Hotkeys → Toggle Soniox Captions** to start/stop without opening Properties.

---

## Build from Source

<details>
<summary>Expand</summary>

### Prerequisites

- CMake 3.28+
- Xcode 16+ (macOS) / Visual Studio 2022 (Windows) / GCC 12+ (Linux)
- OpenSSL development package (Linux only — macOS/Windows use the auto-downloaded mbedTLS)

### macOS

```bash
cmake --preset macos
cmake --build --preset macos
# Output: build_macos/RelWithDebInfo/soniox-caption-obs.plugin
```

### Windows

```bash
cmake --preset windows-x64
cmake --build --preset windows-x64
```

### Linux

```bash
cmake --preset ubuntu-x86_64
cmake --build --preset ubuntu-x86_64
```

All dependencies (IXWebSocket, nlohmann/json, OBS SDK) are automatically downloaded via CMake FetchContent.

</details>

## Support

If you find this project helpful, buy me a coffee!

[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black)](https://buymeacoffee.com/inseokko)

## License

GPL-2.0 - see [LICENSE](LICENSE)
