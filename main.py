"""Application Entrypoint."""
import sys
import os
import argparse
from audio_converter.converter import AudioConverter

def main():
    parser = argparse.ArgumentParser(description="Audio Converter Application")
    parser.add_argument("--cli", action="store_true", help="Run in CLI mode")
    parser.add_argument("-i", "--input", help="Input audio file path")
    parser.add_argument("-o", "--output", help="Output audio file path")
    parser.add_argument("-f", "--format", default="wav", help="Target format (wav, mp3, ogg, flac)")
    parser.add_argument("-r", "--rate", type=int, help="Target sample rate (e.g. 44100)")
    parser.add_argument("-c", "--channels", type=int, help="Target channels (1 for Mono, 2 for Stereo)")

    args = parser.parse_args()

    if args.cli or args.input:
        if not args.input or not args.output:
            print("Error: Input (-i) and Output (-o) paths are required for CLI mode.")
            sys.exit(1)
        
        converter = AudioConverter()
        print(f"Converting '{args.input}' -> '{args.output}' [{args.format}]...")
        try:
            converter.convert(
                input_path=args.input,
                output_path=args.output,
                target_format=args.format,
                sample_rate=args.rate,
                channels=args.channels
            )
            print("Conversion completed successfully!")
        except Exception as e:
            print(f"Error during conversion: {e}")
            sys.exit(1)
    else:
        try:
            from gui.app import AudioConverterApp
            app = AudioConverterApp()
            app.mainloop()
        except Exception as e:
            print(f"Could not initialize GUI interface: {e}")
            print("Fallback usage: Run with --cli -i <input.wav> -o <output.wav>")

if __name__ == "__main__":
    main()
