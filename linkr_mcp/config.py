from pathlib import Path
import yaml


CONFIG_PATH = Path(__file__).parent.parent / "config.yaml"

with CONFIG_PATH.open("r", encoding="utf-8") as config_file:
	CONFIG = yaml.safe_load(config_file)

LINKR_API_KEY = CONFIG["linkr"]["api_key"]
LINKR_HOST = CONFIG["linkr"]["host"]
MODEL_PROVIDERS = CONFIG["model_providers"]
MODELS = CONFIG["models"]
