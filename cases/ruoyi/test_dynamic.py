"""邻里动态 API（/system/dynamic/api）。"""
import allure
import pytest


def _user_id(env_config) -> str:
    user = env_config.get("test_user") or {}
    health = env_config.get("test_health") or {}
    return str(health.get("user_id") or user.get("user_id") or "1")


@allure.feature("社区")
@allure.story("邻里动态")
@pytest.mark.community
def test_dynamic_post_list(session, base_url, http_timeout, env_config):
    user_id = _user_id(env_config)
    with allure.step(f"GET 动态列表 userId={user_id}"):
        r = session.get(
            f"{base_url}/system/dynamic/api/list",
            params={"userId": user_id, "pageNum": 1, "pageSize": 10},
            timeout=http_timeout,
        )
    assert r.status_code == 200
    body = r.json()
    assert body.get("code") == 0
    assert "rows" in body
    allure.attach(
        r.text[:2000],
        name="response",
        attachment_type=allure.attachment_type.JSON,
    )
