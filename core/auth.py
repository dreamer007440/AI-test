"""银龄智伴小程序登录前置。"""
import logging

import requests

logger = logging.getLogger(__name__)


def mini_login(
    session: requests.Session,
    base_url: str,
    username: str,
    password: str,
    role_key: str = "admin",
    timeout: int = 10,
) -> dict:
    url = f"{base_url}/api/miniLogin"
    resp = session.get(
        url,
        params={
            "username": username,
            "password": password,
            "roleKey": role_key,
        },
        timeout=timeout,
    )
    logger.info("miniLogin %s -> %s", url, resp.status_code)
    resp.raise_for_status()
    data = resp.json()
    if data.get("code") != 0:
        raise AssertionError(f"miniLogin 失败: {data}")
    return data
