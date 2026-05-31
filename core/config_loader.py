from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG_DIR = ROOT / "config"


def load_env_config(name: str | None = None) -> dict:
    import os

    if name is None:
        name = os.environ.get("ATP_ENV", "env_dev")
        if not name.startswith("env_"):
            name = f"env_{name}"
    path = CONFIG_DIR / f"{name}.yaml"
    if not path.exists():
        example = CONFIG_DIR / f"{name}.yaml.example"
        if example.exists():
            path = example
        else:
            raise FileNotFoundError(
                f"未找到配置文件 {path}，请复制 config/env_dev.yaml.example 为 config/env_dev.yaml"
            )
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}
