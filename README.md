# Live Translator (Bluetooth)

Live Translator (Bluetooth) is an app for real-time speech translation during phone calls (GSM) and VoIP calls. It captures the audio from your phone via Bluetooth (A2DP Sink), recognizes speech using the Gladia API, and translates it using DeepL directly onto your PC or laptop screen

## Features
- Audio capture from phone via Bluetooth (A2DP Sink).
- Real-time speech recognition using Gladia API (Gladia Streaming API).
- Translation on 37 languages (DeepL API) {
    "Russian": "RU",
    "English (US)": "EN-US",
    "English (UK)": "EN-GB",
    "German": "DE",
    "French": "FR",
    "Spanish": "ES",
    "Italian": "IT",
    "Ukrainian": "UK",
    "Polish": "PL",
    "Portuguese (Brazil)": "PT-BR",
    "Portuguese (Portugal)": "PT-PT",
    "Bulgarian": "BG",
    "Czech": "CS",
    "Danish": "DA",
    "Greek": "EL",
    "Estonian": "ET", 
    "Finnish": "FI", 
    "Hungarian": "HU", 
    "Lithuanian": "LT", 
    "Latvian": "LV", 
    "Norwegian": "NB", 
    "Romanian": "RO",
    "Slovak": "SK", 
    "Slovenian": "SL", 
    "Swedish": "SV",
    "Catalan": "CA",
    "Turkish": "TR",
    "Arabic": "AR",
    "Hebrew": "HE",
    "Hindi": "HI",
    "Punjabi": "PA",
    "Thai": "TH",
    "Vietnamese": "VI",
    "Chinese (Simplified)": "ZH",
    "Japanese": "JA",
    "Korean": "KO",
    "Indonesian": "ID"
}
- A beautiful, semi-transparent interface built with PyQt6 (drag-and-drop, resizing).
- Saving the translation history to a text file with timestamps.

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
3. Build the Translator.exe:
```bash
pyinstaller --onefile --windowed --name "Translator" translator_stream.py
```
This will create dist/Translator.exe.

## Important: Copy the generated Translator.exe into the dist/BluetoothAudioSink/ folder (next to BluetoothAudioSink.exe). Also, make sure your .env file with API keys is placed in this same folder.

## Credits
The logic behind the Bluetooth audio capture (A2DP Sink) is based on the [bt-audio-sink](https://github.com/InfiArtt/bt-audio-sink) project (by InfiArtt), distributed under the MIT license.
I developed the entire translation pipeline, the PyQt6 interface, and the logic for working with Gladia/DeepL.

##  Contact & Social

- **GitHub:** [github.com/AndriiCoder1](https://github.com/AndriiCoder1)
- **Email:** [denisov20051985@gmail.com](mailto:denisov20051985@gmail.com)

## License
This project is licensed under the **MIT License**. See the file [LICENSE](LICENSE).

Copyright (c) 2026 Andrii Kovalov

---

*Built with ❤️ for the open-source community*
