"""pytest 全局 fixture。"""
import pytest

from core.config_loader import load_env_config
from core.auth import mini_login
from core.http_client import resolve_ssl_verify


@pytest.fixture(scope="session")
def env_config():
    return load_env_config()


@pytest.fixture(scope="session")
def base_url(env_config):
    return env_config["base_url"].rstrip("/")


@pytest.fixture(scope="session")
def http_timeout(env_config):
    return env_config.get("timeout", 10)


@pytest.fixture
def session(env_config):
    import requests

    s = requests.Session()
    s.verify = resolve_ssl_verify(env_config)
    if not s.verify:
        import urllib3

        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    yield s
    s.close()


@pytest.fixture
def auth_session(session, base_url, http_timeout, env_config):
    """已登录 Session（miniLogin）。"""
    user = env_config.get("test_user", {})
    mini_login(
        session,
        base_url,
        username=user.get("username", "admin"),
        password=user.get("password", "admin123"),
        role_key=user.get("role_key", "admin"),
        timeout=http_timeout,
    )
    return session
