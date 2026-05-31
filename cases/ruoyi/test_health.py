"""健康模块 API（/system/health/api）。"""
import time

import pytest

from core.db_util import query_one


def _health_user_id(env_config) -> str:
    health = env_config.get("test_health") or {}
    user = env_config.get("test_user") or {}
    return str(health.get("user_id") or user.get("user_id") or "1")


@pytest.mark.health
def test_health_profile_query(session, base_url, http_timeout, env_config):
    user_id = _health_user_id(env_config)
    r = session.get(
        f"{base_url}/system/health/api/profile",
        params={"userId": user_id},
        timeout=http_timeout,
    )
    assert r.status_code == 200
    assert r.json().get("code") == 0


@pytest.mark.health
@pytest.mark.needs_mysql
def test_health_profile_save(session, base_url, http_timeout, env_config):
    """保存健康档案并通过 MySQL 校验落库。"""
    user_id = _health_user_id(env_config)
    unique_name = f"AT_{int(time.time())}"
    payload = {
        "userId": user_id,
        "name": unique_name,
        "gender": "男",
        "age": 72,
        "bloodType": "A",
        "allergies": "无",
        "emergencyContact": "测试联系人",
        "emergencyPhone": "13800138000",
    }

    r = session.post(
        f"{base_url}/system/health/api/profile/save",
        json=payload,
        timeout=http_timeout,
    )
    assert r.status_code == 200
    body = r.json()
    assert body.get("code") == 0, body.get("msg")

    if not env_config.get("mysql"):
        pytest.skip("当前环境未配置 mysql，跳过库表校验（公网 env_prod 仅测接口；本地 dev 请配置 mysql）")

    row = query_one(
        "SELECT name, gender, age, blood_type FROM health_profile "
        "WHERE user_id = %s AND status = '0' ORDER BY update_time DESC LIMIT 1",
        (user_id,),
    )
    assert row is not None, "health_profile 中未找到对应记录"
    assert row["name"] == unique_name
    assert row["gender"] == "男"
    assert int(row["age"]) == 72
    assert row["blood_type"] == "A"
