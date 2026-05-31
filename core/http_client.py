"""HTTP 会话公共配置。"""
from __future__ import annotations

import os


def resolve_ssl_verify(env_config: dict | None = None) -> bool:
    """
    是否校验 HTTPS 证书。
    环境变量 SSL_VERIFY=false 可覆盖配置文件（CI / 证书过期临时使用）。
    """
    env_val = os.environ.get("SSL_VERIFY")
    if env_val is not None and str(env_val).strip() != "":
        return str(env_val).strip().lower() not in ("0", "false", "no", "off")

    if env_config is None:
        return True
    return bool(env_config.get("ssl_verify", True))
