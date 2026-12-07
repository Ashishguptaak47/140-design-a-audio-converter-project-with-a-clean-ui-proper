"""Audio utility helper functions."""
import os

def format_bytes(size_bytes: int) -> str:
    """Format byte count to human-readable string."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if abs(size_bytes) < 1024.0:
            return f"{size_bytes:3.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"

def get_extension(filepath: str) -> str:
    """Return lowercase extension without leading dot."""
    return os.path.splitext(filepath)[1].lower().lstrip('.')
