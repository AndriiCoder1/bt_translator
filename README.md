# Live Translator (Bluetooth)

Live Translator (Bluetooth) is an app for real-time speech translation of media audio (TikTok, YouTube, Telegram, WhatsApp voice messages, VoIP calls) played on your phone. It captures audio via Bluetooth A2DP Sink, recognizes speech using Gladia API, and translates it using DeepL onto your PC screen.

## Features
- Audio capture from phone via Bluetooth (A2DP Sink).
- Real-time speech recognition using Gladia API (Gladia Streaming API).
- Translation on 37 languages (DeepL API). 
- A beautiful, semi-transparent interface built with PyQt6 (drag-and-drop, resizing).
- Saving the translation history to a text file with timestamps.

## Live Demo

[▶ Watch the 2-minute video demonstration](https://drive.google.com/file/d/1r5U4TL_N5MIJCpP5AGKSZjBXkrv8uEtG/view?usp=sharing)

This video demonstrates real-time speech translation using audio from a smartphone, with TikTok as an example.

The demonstration includes:
- Live audio capture from the smartphone via Bluetooth.
- Real-time speech recognition and translation.
- Translation latency during natural speech.
- Switching the target language on the fly without interrupting the session.
- Instant display of translated speech on the computer screen.

The video includes original audio to demonstrate the actual translation workflow and response delay.

  
### Supported Languages
Russian, English (US/UK), German, French, Spanish, Italian, Ukrainian, Polish, Portuguese (Brazil/Portugal), Bulgarian, Czech, Danish, Greek, Estonian, Finnish, Hungarian, Lithuanian, Latvian, Norwegian, Romanian, Slovak, Slovenian, Swedish, Catalan, Turkish, Arabic, Hebrew, Hindi, Punjabi, Thai, Vietnamese, Chinese (Simplified), Japanese, Korean, Indonesian.

## Implementation Highlights

- ✅ **Real-time Audio Streaming** — Bypasses file-saving, sending raw PCM data directly to Gladia via WebSocket.
- ✅ **Multi-threaded Architecture** — Heavy API calls and audio capture run in the background, keeping the PyQt6 interface completely fluid.
- ✅ **Dynamic Language Switching** — Change the target language on the fly without restarting the translation.
- ✅ **Graceful Error Handling** — Handles Bluetooth disconnects and API limits without crashing the app.
- ✅ **Session History & Export** — Keeps a local memory of translations and allows exporting to `.txt` with a single click.
  
## Requirements
- Windows 10 (version 2004 or newer) or Windows 11.
- Bluetooth adapter on PC.
- A phone that supports A2DP (paired with a PC).
- API keys from [Gladia](https://gladia.io) and [DeepL](https://deepl.com).

## Installation and Running
1. Clone the repository:
```bash
git clone https://github.com/AndriiCoder1/bt_translator.git
cd bt_translator
```
2. Create a virtual environment and install the dependencies:
```bash
python -m venv .venv
source .venv/Scripts/activate # For Windows (Git Bash)
```
```bash
pip install -r requirements.txt
```
3. Create a `.env` file in the project root and add your API keys:

- GLADIA_API_KEY=your_gladia_api_key

- DEEPL_API_KEY=your_deepl_api_key

4. Run the application:
```bash
python translator_stream.py
```

## Building the .exe

You need to build **two separate executables**: one for the Bluetooth receiver and one for the translator.

1. Install PyInstaller:
```bash
pip install pyinstaller
```
2. Build the Bluetooth Receiver (using the included build.spec file):
```bash
pyinstaller build.spec
```
This creates a folder dist/BluetoothAudioSink/ containing BluetoothAudioSink.exe.

3. Build the Translator.exe:
```bash
pyinstaller --onefile --windowed --name "Translator" translator_stream.py
```
This will create dist/Translator.exe.

## How to run:
You can place Translator.exe anywhere you like. Just make sure your .env file with API keys is either in the same folder as Translator.exe, or in the project root (one level up from the dist/ folder). The app will automatically find it.

## Technologies & APIs Used

- **Gladia** — Real-time speech recognition (Streaming API).
- **DeepL** — Machine translation (Free API).
- **PyQt6** — Cross-platform GUI framework.
- **SoundCard** — Audio capture from Windows loopback/A2DP devices.
- **Bluetooth A2DP** — Wireless audio streaming protocol (Sink mode).
  
---

## Credits

The logic behind the Bluetooth audio capture (A2DP Sink) is based on the [bt-audio-sink](https://github.com/InfiArtt/bt-audio-sink) project (by InfiArtt), distributed under the MIT license.
I developed the entire translation pipeline, the PyQt6 interface, and the logic for working with Gladia/DeepL.

## About the Author

This project was created by **Andrii Kovalov** ([@AndriiCoder1](https://github.com/AndriiCoder1)).

- **Purpose:** To break down language barriers during international calls and remote meetings by providing real-time visual translation.
- **Tech Stack:** Python, PyQt6, Gladia API, DeepL API, Bluetooth A2DP.
- **License:** MIT

If you find this project useful, feel free to **star ⭐** the repository or fork it for your own needs!

### Related Projects

| Project | Description | Tech Stack |
|---------|-------------|------------|
| [**SwissLegalAssist**](https://github.com/AndriiCoder1/swiss-legal-assistant)	| AI legal research assistant (RAG)	| Django, pgvector, Groq, Hugging Face |
| [**Kolo**](https://github.com/AndriiCoder1/kolo) | Cooperative CivicTech for migrant integration | Django, DRF, Stripe, Ollama AI, Resend |
| [**EverRest**](https://github.com/AndriiCoder1/copy_everest) | Digital memorial platform (SaaS) | Django, PostgreSQL, Docker, Celery, Ollama AI |
| [**Video Chat with Sign Language**](https://github.com/AndriiCoder1/video-chat) | Real-time sign language translation | React, Three.js, MediaPipe, Ollama AI, WebRTC |
| [**ChatHelp**](https://github.com/AndriiCoder1/chathelp) | Personal AI assistant with voice | Node.js, Python, Hugging Face, Whisper |

---

##  Contact & Social

- **GitHub:** [github.com/AndriiCoder1](https://github.com/AndriiCoder1)
- **Email:** [denisov20051985@gmail.com](mailto:denisov20051985@gmail.com)

## License
This project is licensed under the **MIT License**. See the file [LICENSE](LICENSE).

Copyright (c) 2026 Andrii Kovalov

---

*Built with ❤️ for the open-source community*
