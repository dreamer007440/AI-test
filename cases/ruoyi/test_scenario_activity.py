"""场景链：登录 → 活动列表 → 活动详情。"""
import allure
import pytest


@allure.feature("场景")
@allure.story("活动浏览链路")
@pytest.mark.scenario
def test_activity_list_then_detail(auth_session, base_url, http_timeout):
    with allure.step("1. 已登录（auth_session / miniLogin）"):
        info = auth_session.get(
            f"{base_url}/api/miniapp/auth/info",
            timeout=http_timeout,
        )
        if info.status_code == 404:
            # 线上部分版本未部署 auth/info，fixture 内 miniLogin 已成功即可
            check = auth_session.post(
                f"{base_url}/api/miniapp/notices/list",
                data={},
                timeout=http_timeout,
            )
            assert check.status_code == 200
            assert check.json().get("code") == 0
        else:
            assert info.status_code == 200
            assert info.json().get("code") == 0

    with allure.step("2. 获取活动列表"):
        list_resp = auth_session.post(
            f"{base_url}/api/miniapp/activities/list",
            data={},
            timeout=http_timeout,
        )
        assert list_resp.status_code == 200
        list_body = list_resp.json()
        assert list_body.get("code") == 0
        rows = list_body.get("rows") or []
        allure.attach(
            list_resp.text[:2000],
            name="activities_list",
            attachment_type=allure.attachment_type.JSON,
        )

    if not rows:
        pytest.skip("当前无活动数据，跳过详情步骤")

    activity_id = rows[0].get("id")
    assert activity_id is not None, "活动列表首条缺少 id 字段"

    with allure.step(f"3. 查看活动详情 id={activity_id}"):
        detail_resp = auth_session.get(
            f"{base_url}/api/miniapp/activities/detail",
            params={"id": activity_id},
            timeout=http_timeout,
        )
    if detail_resp.status_code == 404:
        pytest.skip("线上未部署 /api/miniapp/activities/detail，场景链仅验证到列表")
    assert detail_resp.status_code == 200
    detail_body = detail_resp.json()
    assert detail_body.get("code") == 0
    data = detail_body.get("data") or {}
    assert data.get("activity") is not None
    assert "isJoined" in data
