"""预约订单 API（/api/miniapp/orders，只读）。"""
import allure
import pytest


@allure.feature("订单")
@allure.story("订单列表")
@pytest.mark.order
def test_orders_list(auth_session, base_url, http_timeout):
    with allure.step("POST 查询订单列表"):
        r = auth_session.post(
            f"{base_url}/api/miniapp/orders/list",
            data={},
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
