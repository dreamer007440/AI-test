# 银龄智伴 · 接口自动化测试平台

针对 **银龄智伴 RuoYi-fast 后端** 的轻量级接口自动化测试平台：Web 管理触发 + **pytest** 执行 + **HTML 报告** + **MySQL 数据校验**。

与 `RuoYi-fast-master` **同级**独立工程，通过 HTTP 调用被测 API，不修改 Java 源码。

---

## 1. 项目定位

| 项目 | 说明 |
|------|------|
| 被测系统 | `RuoYi-fast-master`（默认 `http://127.0.0.1:8080`） |
| 测试对象 | 小程序使用的 REST API（登录、社区、健康等） |
| 不测试 | 微信小程序 UI、后台 Shiro 全量管理端 |

---

## 2. 目录结构

```text
api-test-platform/
├── atp_web/              # FastAPI Web（触发执行、任务记录）
│   ├── main.py
│   ├── database.py       # SQLite 存任务记录
│   └── templates/
├── cases/ruoyi/          # pytest 用例
│   ├── test_smoke.py     # ping、登录
│   ├── test_community.py # 公告、活动
│   └── test_health.py    # 健康档案（含 MySQL 断言）
├── core/                 # 配置、登录、数据库工具
├── engine/runner.py      # 调用 pytest
├── config/
│   └── env_dev.yaml      # 本地配置（从 example 复制）
├── reports/              # 测试报告输出
├── data/                 # 平台 SQLite（自动生成）
├── run_cli.py            # 命令行执行
├── conftest.py           # pytest fixture
└── INTERVIEW.md          # 面试讲稿
```

同级目录示意：

```text
银龄e伴/
├── RuoYi-fast-master/    ← 先启动（8080）
├── miniprogram-1/
└── api-test-platform/    ← 本项目（9000）
```

---

## 3. 环境要求

- Python 3.9+
- MySQL：与 RuoYi 相同（`elder` 库，见 `application-druid.yml`）
- 已启动的 RuoYi-fast

---

## 4. 快速开始

### 4.1 安装依赖

```powershell
cd D:\Users\银龄e伴\api-test-platform
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### 4.2 配置文件

```powershell
copy config\env_dev.yaml.example config\env_dev.yaml
```

按本地环境修改 `config/env_dev.yaml`：

| 配置项 | 说明 | 默认（与 RuoYi 一致） |
|--------|------|------------------------|
| `base_url` | 被测服务地址 | `http://127.0.0.1:8080` |
| `test_user` | miniLogin 账号 | admin / admin123 |
| `mysql.*` | 业务库连接 | `elder` / myroot / 123456 |
| `test_health.user_id` | 健康档案测试用户 | `1` |

> `env_dev.yaml` 已加入 `.gitignore`，请勿提交密码。

### 4.3 启动被测系统

先启动 **RuoYi-fast-master**（端口 8080），浏览器可访问：

`http://127.0.0.1:8080/api/ping`

### 4.4 运行用例（命令行）

```powershell
# 冒烟（4 条）
python run_cli.py --suite smoke

# 场景链（登录→活动列表→详情）
python run_cli.py --suite scenario

# 健康 / 社区 / 订单
python run_cli.py --suite health
python run_cli.py --suite community
python run_cli.py --suite order

# 全部（11 条，含 MySQL 断言）
python run_cli.py --suite full
```

执行后会生成 **pytest-html** 与 **Allure**（若已安装 CLI）报告。

### 4.5 启动 Web 平台

```powershell
python -m uvicorn atp_web.main:app --reload --port 9000
```

浏览器打开：**http://127.0.0.1:9000**

- 点击 **执行冒烟套件** / **执行场景链** / **执行全部用例**
- 在 **最近执行记录** 中查看 **HTML** 或 **Allure** 报告

---

## 5. Allure 报告（可选）

1. 安装 [Allure 2 命令行](https://docs.qameta.io/allure/)（任选其一）：
   - `scoop install allure`（Windows）
   - 或从官网下载并加入 `PATH`
2. 执行 `python run_cli.py --suite full` 后，若成功会生成 `reports/.../allure-report/index.html`
3. Web 平台任务列表中 **Allure** 链接打开 `/allure/{任务ID}/`（托管完整报告目录，含 assets、data）

未安装 CLI 时仍可使用 **pytest-html** 报告，不影响用例执行。

**不要用浏览器直接打开 `file:///.../allure-report/index.html`**  
Allure 需要 HTTP 访问 `data/`、`widgets/` 等文件，用 `file://` 会整页 **500 Failed to fetch**。

正确打开方式（任选其一）：

```powershell
# 方式 1：脚本
scripts\open_allure.bat

# 方式 2：Allure CLI
allure open reports\last\allure-report

# 方式 3：平台 Web（先 uvicorn 9000，执行后用任务里的 Allure 链接）
# http://127.0.0.1:9000/allure/{任务ID}/
```

**HTML 报告**（`report.html`）可以直接双击打开，没有此限制。

**Scoop 安装后仍提示找不到 allure？**

1. **关掉**正在跑 uvicorn 的 CMD 窗口（旧窗口 PATH 里没有 scoop）  
2. 打开 **新的** PowerShell 或 CMD，确认 `allure --version` 有输出  
3. 再启动：`python -m uvicorn atp_web.main:app --reload --port 9000`  
4. 重新点「执行全部用例」

代码已自动查找 `%USERPROFILE%\scoop\shims\allure.cmd`；仍不行则在 `env_dev.yaml` 配置 `allure.bin`。

---

## 6. 用例清单（当前 11 条）

| 模块 | 用例 | 说明 |
|------|------|------|
| 冒烟 | `test_ping` | 服务存活 |
| 冒烟 | `test_mini_login_success` | 登录后 auth/info |
| 登录 | `test_mini_login_wrong_password` | 错误密码 |
| 登录 | `test_auth_info_without_login` | 未登录 |
| 社区 | `test_notices_list` | 公告列表 |
| 社区 | `test_activities_list` | 活动列表 |
| 社区 | `test_dynamic_post_list` | 邻里动态列表 |
| 订单 | `test_orders_list` | 预约订单列表（只读） |
| 健康 | `test_health_profile_query` | 档案查询 |
| 健康 | `test_health_profile_save` | 档案保存 + **MySQL 校验** |
| 场景 | `test_activity_list_then_detail` | 登录→活动列表→详情 |

---

## 7. 架构说明

```text
浏览器 (9000) → FastAPI (atp_web) → subprocess pytest
                                      ↓
                                 requests → RuoYi (8080)
                                      ↓
                                 pymysql → MySQL (elder.health_profile)
```

- **平台**：任务调度、记录、报告展示  
- **pytest**：断言与报告生成  
- **MySQL 断言**：验证接口写入与数据库一致（测试开发能力点）

---

## 8. 套件说明

| 套件 | 命令 | 范围 |
|------|------|------|
| smoke | `--suite smoke` | `-m smoke` |
| scenario | `--suite scenario` | `-m scenario` |
| health | `--suite health` | `-m health` |
| community | `--suite community` | `-m community` |
| order | `--suite order` | `-m order` |
| login | `--suite login` | `-m login` |
| full | `--suite full` | 全部 `cases/ruoyi` |

---

## 9. GitHub Actions CI

仓库内 `.github/workflows/api-test.yml`：

| 触发方式 | 行为 |
|----------|------|
| `push` / `pull_request` | `pytest --collect-only` 校验工程 |
| **手动** `workflow_dispatch` | 若 `base_url` 可访问 `/api/ping`，则跑冒烟并上传报告产物 |

在 GitHub 仓库 **Actions → API Test Platform → Run workflow** 手动触发。

**公网示例（证书过期时）：**

| 参数 | 建议值 |
|------|--------|
| `base_url` | `https://senioraid.top` |
| `ssl_verify` | **false**（证书续签后改 true） |

本地测公网：

```powershell
copy config\env_prod.yaml.example config\env_prod.yaml
# 编辑密码、ssl_verify: false
set ATP_ENV=prod
python run_cli.py --suite smoke
```

**根本解决：** 在服务器用 Let's Encrypt / 云厂商控制台 **续签 SSL**，续签后把 `ssl_verify` 改回 `true`。

---

## 10. 常见问题

### Connection refused (8080)

RuoYi 未启动。先启动后端再执行。

### MySQL 连接失败

1. 确认 MySQL 服务已启动  
2. 核对 `config/env_dev.yaml` 与 `RuoYi-fast-master/src/main/resources/application-druid.yml` 一致  
3. 确认库 `elder`、表 `health_profile` 存在  

### miniLogin 失败

检查 `test_user` 账号、密码、`role_key` 是否与数据库中用户角色匹配。

### Web 首页 500

确认已使用最新 `atp_web/main.py`（`TemplateResponse` 第一个参数为 `request`）。

---

### Web 上 Allure 显示灰色

未安装 Allure CLI 或 `allure generate` 失败。安装后重新执行全量套件即可。

---

## 11. 相关文档

- 需求文档：`../RuoYi-fast-master/doc/接口自动化测试平台-需求文档.md`
- 面试讲稿：[INTERVIEW.md](./INTERVIEW.md)

---

## 12. 许可证

学习与求职作品用途，与银龄智伴业务项目配套使用。
