"""Core Audio Converter Engine."""
import os
import wave
import contextlib
from dataclasses import dataclass
from typing import Optional, Callable

@dataclass
class AudioFileInfo:
    filepath: str
    filename: str
    format: str
    size_bytes: int
    duration_sec: float = 0.0
    channels: int = 0
    sample_rate: int = 0
    sample_width: int = 0

    @classmethod
    def from_file(cls, filepath: str) -> "AudioFileInfo":
        filename = os.path.basename(filepath)
        ext = os.path.splitext(filepath)[1].lower().lstrip(".")
        size = os.path.getsize(filepath)
        info = cls(filepath=filepath, filename=filename, format=ext, size_bytes=size)

        if ext == "wav":
            try:
                with contextlib.closing(wave.open(filepath, 'rb')) as wf:
                    info.channels = wf.getnchannels()
                    info.sample_width = wf.getsampwidth()
                    info.sample_rate = wf.getframerate()
                    frames = wf.getnframes()
                    if info.sample_rate > 0:
                        info.duration_sec = round(frames / float(info.sample_rate), 2)
            except Exception:
                pass
        return info

class AudioConverter:
    """Handles audio format conversion and signal modification."""
    SUPPORTED_FORMATS = ["wav", "mp3", "ogg", "flac"]

    def convert(
        self,
        input_path: str,
        output_path: str,
        target_format: str,
        sample_rate: Optional[int] = None,
        channels: Optional[int] = None,
        progress_callback: Optional[Callable[[float], None]] = None
    ) -> str:
        target_format = target_format.lower()
        src_ext = os.path.splitext(input_path)[1].lower().lstrip(".")

        # Use native python wave module if both source and target are WAV
        if src_ext == "wav" and target_format == "wav":
            return self._convert_wav_native(input_path, output_path, sample_rate, channels, progress_callback)

        # Fallback to pydub for non-WAV formats
        try:
            from pydub import AudioSegment
            sound = AudioSegment.from_file(input_path)
            if sample_rate:
                sound = sound.set_frame_rate(sample_rate)
            if channels:
                sound = sound.set_channels(channels)
            sound.export(output_path, format=target_format)
            if progress_callback:
                progress_callback(1.0)
            return output_path
        except ImportError:
            if src_ext == "wav" and target_format == "wav":
                return self._convert_wav_native(input_path, output_path, sample_rate, channels, progress_callback)
            raise RuntimeError("pydub library is required for non-WAV format conversion.")

    def _convert_wav_native(
        self,
        input_path: str,
        output_path: str,
        sample_rate: Optional[int] = None,
        channels: Optional[int] = None,
        progress_callback: Optional[Callable[[float], None]] = None
    ) -> str:
        with contextlib.closing(wave.open(input_path, 'rb')) as src:
            src_ch = src.getnchannels()
            sampwidth = src.getsampwidth()
            framerate = sample_rate or src.getframerate()
            nframes = src.getnframes()
            frames = src.readframes(nframes)
            out_ch = channels or src_ch

        with contextlib.closing(wave.open(output_path, 'wb')) as dst:
            dst.setnchannels(out_ch)
            dst.setsampwidth(sampwidth)
            dst.setframerate(framerate)

            if src_ch != out_ch:
                frames = self._adjust_channels(frames, src_ch, out_ch, sampwidth)
            dst.writeframes(frames)

        if progress_callback:
            progress_callback(1.0)
        return output_path

    @staticmethod
    def _adjust_channels(data: bytes, src_ch: int, dst_ch: int, sampwidth: int) -> bytes:
        if src_ch == 2 and dst_ch == 1:
            # Downmix Stereo to Mono
            out = bytearray()
            step = sampwidth * 2
            for i in range(0, len(data), step):
                left = int.from_bytes(data[i:i+sampwidth], byteorder='little', signed=True)
                right = int.from_bytes(data[i+sampwidth:i+step], byteorder='little', signed=True)
                avg = (left + right) // 2
                out.extend(avg.to_bytes(sampwidth, byteorder='little', signed=True))
            return bytes(out)
        elif src_ch == 1 and dst_ch == 2:
            # Upmix Mono to Stereo
            out = bytearray()
            step = sampwidth
            for i in range(0, len(data), step):
                sample = data[i:i+step]
                out.extend(sample)
                out.extend(sample)
            return bytes(out)
        return data
