"""MySQL 查询工具（连接信息与 RuoYi application-druid.yml 一致）。"""
from __future__ import annotations

import pymysql

from core.config_loader import load_env_config


def get_mysql_config() -> dict:
    cfg = load_env_config()
    mysql = cfg.get("mysql") or {}
    if not mysql:
        raise RuntimeError("未配置 mysql，请在 config/env_dev.yaml 中填写（参考 env_dev.yaml.example）")
    return mysql


def get_connection():
    mysql = get_mysql_config()
    return pymysql.connect(
        host=mysql.get("host", "localhost"),
        port=int(mysql.get("port", 3306)),
        user=mysql.get("username"),
        password=mysql.get("password"),
        database=mysql.get("database"),
        charset=mysql.get("charset", "utf8mb4"),
        cursorclass=pymysql.cursors.DictCursor,
    )


def query_one(sql: str, params: tuple | None = None) -> dict | None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchone()
