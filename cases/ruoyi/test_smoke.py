"""冒烟与登录基础用例。"""
import pytest


@pytest.mark.smoke
def test_ping(session, base_url, http_timeout):
    r = session.get(f"{base_url}/api/ping", timeout=http_timeout)
    assert r.status_code == 200
    body = r.json()
    assert body.get("code") == 0


@pytest.mark.smoke
@pytest.mark.login
def test_mini_login_success(auth_session, base_url, http_timeout):
    """auth_session 内已 miniLogin 成功；优先校验 auth/info，线上未部署则用列表接口验证登录态。"""
    r = auth_session.get(f"{base_url}/api/miniapp/auth/info", timeout=http_timeout)
    if r.status_code == 404:
        r2 = auth_session.post(
            f"{base_url}/api/miniapp/notices/list",
            data={},
            timeout=http_timeout,
        )
        assert r2.status_code == 200
        assert r2.json().get("code") == 0
        return
    assert r.status_code == 200
    body = r.json()
    assert body.get("code") == 0
    data = body.get("data") or body
    assert data.get("loginName") or data.get("userId")


@pytest.mark.login
def test_mini_login_wrong_password(session, base_url, http_timeout, env_config):
    user = env_config.get("test_user", {})
    r = session.get(
        f"{base_url}/api/miniLogin",
        params={
            "username": user.get("username", "admin"),
            "password": "wrong_password_xxx",
            "roleKey": user.get("role_key", "admin"),
        },
        timeout=http_timeout,
    )
    assert r.status_code == 200
    body = r.json()
    assert body.get("code") != 0


@pytest.mark.login
def test_auth_info_without_login(session, base_url, http_timeout):
    r = session.get(f"{base_url}/api/miniapp/auth/info", timeout=http_timeout)
    if r.status_code == 404:
        pytest.skip("线上未部署 /api/miniapp/auth/info")
    assert r.status_code == 200
    body = r.json()
    assert body.get("code") != 0
