# 慧食图谱 · Huishi Health Recipes

基于 Flask + MySQL + DeepSeek 的 AI 饮食管理与健康推荐平台：三餐食谱推荐、体质健康分析、AI 营养师问答、舌象识别、打卡积分与会员体系。

## 项目简介

慧食图谱是一个面向日常饮食健康管理的 Web 平台：用户记录三餐与运动，系统按体质推荐菜谱，AI 营养师答疑；上传舌象照片可识别并生成结构化体质报告；配合今日任务卡、打卡连续天数与积分体系，形成"记录 → 推荐 → 反馈"的日常使用闭环。

后端 Flask + MySQL，会员、打卡、舌诊、商城、社区等模块各有独立路由；AI 能力（DeepSeek 对话、视觉舌诊）按会员权益门控。

## 功能特性

| 模块 | 说明 |
| --- | --- |
| 三餐推荐 | 按体质与偏好推荐早 / 午 / 晚餐食谱 |
| AI 营养师 | DeepSeek 驱动的对话问答，VIP 权益门控（会员每天 20 次对话 / 2 次舌诊） |
| 舌象识别 | 上传舌象照片，视觉模型生成结构化体质报告与推荐菜谱 |
| 今日任务卡 | 三餐 / 饮水 / 运动 / 舌诊四任务 + 连续打卡天数 |
| 体测评分 | 饮水 / 膳食 / 运动 / 体质四维评分 |
| 营养洞察 | 按历史记录生成营养分析（`GET /nutrition_insight`） |
| 运动计划与计时器 | 跟练步骤、开始 / 暂停 / 重置、完成保存 |
| 积分商城 | 商品列表（`GET /shop/products`）+ 积分兑换（`POST /exchange`） |
| 会员中心 | 月 / 季 / 半年 / 年付费方案 + 积分兑换会员（`POST /membership/purchase`、`POST /membership/exchange`） |
| 社区 | 帖子、评论、收藏 |
| 管理后台 | `/admin`：用户 / 订单 / 商品 / 帖子 / 评论 / 舌诊记录管理 |

## 技术架构

```
浏览器（Jinja2 模板 + 静态资源）
  └── Flask 应用（app.py 入口，wsgi.py 生产入口）
        ├── routes/      各业务路由（会员 / 打卡 / 舌诊 / 商城 / 社区 / 后台…）
        ├── models/      数据模型
        ├── templates/   页面
        └── static/      CSS / JS / 图片
              │
              ├── MySQL（pymysql + DBUtils 连接池）—— 业务数据
              ├── DeepSeek（openai SDK）—— AI 营养师对话
              └── 视觉模型 —— 舌象识别
```

- **本地**：waitress（`start_server.bat`，端口 5001）
- **生产**：gunicorn（`gunicorn.conf.py`，bind 127.0.0.1:5001，2–4 worker，timeout 180s，preload_app 避免多 worker 抢 DDL 锁）+ nginx 反代 80/443
- 安全：CSRF 保护 + 安全响应头加固；管理后台账号环境变量化

## 项目结构

```
├── app.py               # Flask 入口与路由注册
├── app_config.py        # 配置中心（全部读环境变量）
├── wsgi.py              # 生产入口（gunicorn / waitress 加载）
├── gunicorn.conf.py     # 生产进程配置
├── start_server.bat     # Windows 本地启动（waitress，端口 5001）
├── requirements.txt     # Python 依赖
├── routes/              # 业务路由（会员 / 打卡 / 舌诊 / 商城 / 社区 / 后台）
├── models/              # 数据模型
├── templates/           # Jinja2 页面
├── static/              # CSS / JS / 图片
├── data/                # 静态数据
├── seed_demo.py         # 演示数据种子
├── seed_products.py     # 商城商品种子
├── deploy/              # 生产部署（nginx / systemd 配置）
└── .env.example         # 环境变量模板
```

## 环境要求

- **Python** ≥ 3.10
- **MySQL** ≥ 5.7（建议 8.x），业务数据存储
- 部署端口：本地 5001；生产由 nginx 反代

## 安装与启动

**本地（Windows）：**

```bat
start_server.bat
```

脚本会自动 `pip install -r requirements.txt`，然后以 waitress 启动（`--port=5001 --threads=4`）。

**本地（Linux / macOS）：**

```bash
python -m pip install -r requirements.txt
waitress-serve --port=5001 --threads=4 wsgi:app
```

**生产（Linux）：**

```bash
gunicorn -c gunicorn.conf.py wsgi:app     # 监听 127.0.0.1:5001
```

nginx 反代到 5001，systemd 托管进程，详见 `deploy/` 目录。首次部署先导入数据库结构，再跑 `python seed_demo.py`（演示数据）与 `python seed_products.py`（商城商品）。

### 配置项（环境变量，见 `.env.example`）

| 变量 | 说明 |
| --- | --- |
| `FLASK_SECRET_KEY` | 会话签名密钥（必填） |
| `MYSQL_HOST` / `MYSQL_PORT` / `MYSQL_USER` / `MYSQL_PASSWORD` / `MYSQL_DATABASE` | MySQL 连接（默认 localhost:3306 / root / diet_platform） |
| `AI_API_KEY` | DeepSeek API Key（未配置则 AI 功能不可用） |
| `AI_BASE_URL` / `AI_MODEL` | DeepSeek 接口地址与模型（默认 deepseek-chat） |
| `AI_TEMPERATURE` / `AI_TIMEOUT` / `AI_MAX_TOKENS` | 对话参数（默认 0.7 / 120s / 2600） |
| `TONGLI_API_KEY` / `IMAGEB_API_KEY` / `FACE_API_KEY` | 舌诊视觉与图片托管服务密钥（按需） |
| `ADMIN_USERNAME` / `ADMIN_PASSWORD` | 管理后台账号（密码必填，否则拒绝启动后台） |

## 使用指南

1. 注册 / 登录后进入首页今日任务卡
2. 三餐打卡：记录吃了什么，系统按体质评分并推荐下一餐
3. 饮水 / 运动打卡，连续天数累计
4. 舌诊：上传舌象照片，生成结构化体质报告与推荐菜谱（VIP 权益）
5. AI 营养师：对话式问答（会员每天 20 次）
6. 积分：打卡与互动攒积分，可在商城兑换商品或会员
7. 管理后台 `/admin`：管理用户、订单、商品、帖子、评论与舌诊记录

## 常见问题

**Q：启动报数据库连接失败？**
A：检查 `.env` 里 `MYSQL_HOST / MYSQL_PORT / MYSQL_USER / MYSQL_PASSWORD / MYSQL_DATABASE` 是否正确，MySQL 是否已启动；确认数据库已建表。

**Q：AI 营养师没有回复？**
A：检查 `AI_API_KEY` 是否配置、DeepSeek 账户是否有余额；后端日志会打印接口错误。

**Q：舌诊很慢或超时？**
A：舌诊走视觉模型，单次可能 20 秒以上；gunicorn `timeout = 180` 已放宽。仍超时则检查视觉服务密钥与网络。

**Q：启动后台登录提示密码错误？**
A：`ADMIN_PASSWORD` 未设置时代码会拒绝启动管理后台（安全设计）。先在 `.env` 配置强密码再启动。

**Q：gunicorn 多 worker 报 CREATE TABLE 锁冲突？**
A：`gunicorn.conf.py` 已设 `preload_app = True`，建表只在 master 执行一次；请勿覆盖该配置。

**Q：本地端口 5001 被占用？**
A：waitress 换成 `--port=5002`，或先结束占用进程。

**Q：积分商城兑换报 CSRF 错误？**
A：登录会话过期，重新登录后再操作。

## 设计思路

- **AI 能力门控**：营养师对话与舌诊按会员权益限流，免费用户可体验、付费用户深度使用
- **打卡闭环**：三餐记录 + 评分 + 连续天数，把"推荐"变成"日常习惯"
- **配置外置**：密钥与数据库凭据全部环境变量化，代码可直接公开

## 技术栈

Flask 3 · MySQL（pymysql + DBUtils）· DeepSeek（openai SDK）· waitress / gunicorn · Jinja2 · Pillow

## 许可证

MIT
