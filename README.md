# Audio Converter Studio

A lightweight, modern GUI and CLI audio converter utility written in Python. Supports native WAV manipulation out of the box and extended audio formats (MP3, OGG, FLAC, AAC) via `pydub`.

## Features

- **Clean Tkinter GUI**: File queue table, format selector, custom sample rate, channel options, and status log.
- **Dual Mode**: Can be launched with a full graphical interface or executed directly via CLI arguments.
- **Zero-Dependency Core**: Native support for standard WAV processing using Python standard libraries (`wave`, `struct`).
- **Extensible Architecture**: Integrates seamlessly with `pydub` when installed for MP3, FLAC, OGG, and AAC conversion.

## Project Structure

```
. 
├── README.md
├── requirements.txt
├── .gitignore
├── main.py
├── audio_converter/
│   ├── __init__.py
│   ├── converter.py
│   └── audio_utils.py
├── gui/
│   ├── __init__.py
│   └── app.py
└── tests/
    └── test_main.py
```

## Installation

1. Install Python 3.8+
2. Install optional dependencies for extended format support (MP3, OGG, FLAC):

```bash
pip install -r requirements.txt
```

*Note: For MP3/OGG/FLAC export via pydub, ensure `ffmpeg` is installed on your system PATH.*

## Usage

### Running the GUI App
```bash
python main.py
```

### Running in CLI Mode
```bash
python main.py --cli -i input.wav -o output.mp3 -f mp3 -r 44100 -c 2
```

## Running Tests

```bash
python -m unittest discover tests
```
