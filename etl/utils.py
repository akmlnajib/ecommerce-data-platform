from pathlib import Path


def ensure_directory(directory: str):
    
    Path(directory).mkdir(parents=True, exist_ok=True)


def file_exists(file_path: str) -> bool:
    
    return Path(file_path).is_file()