from pathlib import Path
import yaml

CONFIG_FILE = Path("config/datasets.yaml")

def load_config() -> dict:
    """
    Membaca konfigurasi dataset dari file YAML.

    Returns:
        dict: Konfigurasi dataset.
    """
    with CONFIG_FILE.open("r", encoding="utf-8") as file:
        return yaml.safe_load(file)