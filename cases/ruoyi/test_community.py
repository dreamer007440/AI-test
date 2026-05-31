"""社区/公告类只读接口。"""
import pytest


@pytest.mark.smoke
def test_notices_list(auth_session, base_url, http_timeout):
    r = auth_session.post(
        f"{base_url}/api/miniapp/notices/list",
        data={},
        timeout=http_timeout,
    )
    assert r.status_code == 200
    body = r.json()
    assert body.get("code") == 0
    assert "rows" in body or "total" in body


@pytest.mark.smoke
def test_activities_list(auth_session, base_url, http_timeout):
    r = auth_session.post(
        f"{base_url}/api/miniapp/activities/list",
        data={},
        timeout=http_timeout,
    )
    assert r.status_code == 200
    assert r.json().get("code") == 0
