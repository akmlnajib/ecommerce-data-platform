from pathlib import Path


def ensure_directory(directory: str):
    """
    Membuat folder jika belum ada.
    """
    Path(directory).mkdir(parents=True, exist_ok=True)


def file_exists(file_path: str) -> bool:
    """
    Mengecek apakah file tersedia.
    """
    return Path(file_path).is_file()