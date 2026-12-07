"""Unit tests for Audio Converter logic."""
import os
import math
import wave
import struct
import tempfile
import unittest
from audio_converter.converter import AudioConverter, AudioFileInfo
from audio_converter.audio_utils import format_bytes, get_extension

def create_synthetic_wav(filepath: str, duration_sec: float = 0.5, sample_rate: int = 44100, channels: int = 1):
    num_samples = int(sample_rate * duration_sec)
    frequency = 440.0
    with wave.open(filepath, 'w') as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        raw_data = bytearray()
        for i in range(num_samples):
            sample_val = int(32767.0 * 0.5 * math.sin(2.0 * math.pi * frequency * i / sample_rate))
            packed = struct.pack('<h', sample_val)
            for _ in range(channels):
                raw_data.extend(packed)
        wf.writeframes(bytes(raw_data))

class TestAudioConverter(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.src_wav = os.path.join(self.temp_dir.name, "test_mono.wav")
        create_synthetic_wav(self.src_wav, duration_sec=0.5, sample_rate=44100, channels=1)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_audio_file_info(self):
        info = AudioFileInfo.from_file(self.src_wav)
        self.assertEqual(info.filename, "test_mono.wav")
        self.assertEqual(info.format, "wav")
        self.assertEqual(info.channels, 1)
        self.assertEqual(info.sample_rate, 44100)
        self.assertGreater(info.duration_sec, 0)

    def test_native_wav_conversion(self):
        converter = AudioConverter()
        dst_wav = os.path.join(self.temp_dir.name, "output_stereo.wav")
        res_path = converter.convert(
            input_path=self.src_wav,
            output_path=dst_wav,
            target_format="wav",
            sample_rate=22050,
            channels=2
        )
        self.assertTrue(os.path.exists(res_path))
        info = AudioFileInfo.from_file(res_path)
        self.assertEqual(info.channels, 2)
        self.assertEqual(info.sample_rate, 22050)

    def test_audio_utils(self):
        self.assertEqual(format_bytes(1024), "1.0 KB")
        self.assertEqual(get_extension("song.mp3"), "mp3")

if __name__ == "__main__":
    unittest.main()
