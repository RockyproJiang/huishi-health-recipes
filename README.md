# 慧食图谱 · Huishi Health Recipes

基于 Flask + MySQL + DeepSeek 的 AI 饮食管理与健康推荐平台：三餐食谱推荐、体质健康分析、AI 营养师问答、舌象识别、打卡积分与会员体系。

## 是什么

一个面向日常饮食健康管理的 Web 平台：用户记录三餐与运动，系统按体质推荐菜谱，AI 营养师答疑，舌象照片可识别并生成结构化体质报告，配合打卡积分形成日常使用闭环。

## 功能

| 模块 | 说明 |
| --- | --- |
| 三餐推荐 | 按体质与偏好推荐早/午/晚餐食谱 |
| AI 营养师 | DeepSeek 驱动的对话问答，VIP 权益门控 |
| 舌象识别 | 上传舌象照片，生成结构化体质报告与推荐菜谱 |
| 今日任务卡 | 三餐 / 饮水 / 运动 / 舌诊四任务 + 连续打卡天数 |
| 体测评分 | 饮水 / 膳食 / 运动 / 体质四维评分 |
| 营养洞察 | 按历史记录生成营养分析 |
| 运动计划与计时器 | 跟练步骤、开始/暂停/重置、完成保存 |
| 积分商城 | 商品列表 + 积分兑换 |
| 会员中心 | 月/季/半年/年付费方案 + 积分兑换会员 |
| 社区 | 帖子、评论、收藏 |
| 管理后台 | `/admin` 用户/订单/商品/帖子/评论/舌诊记录管理 |

## 项目结构

```
├── app.py               # Flask 入口与路由注册
├── app_config.py        # 配置（全部读环境变量，见 .env.example）
├── wsgi.py              # 生产入口
├── gunicorn.conf.py     # 生产进程配置
├── start_server.bat     # Windows 本地启动（waitress）
├── requirements.txt
├── routes/              # 各业务路由（会员/打卡/舌诊/商城/社区…）
├── models/              # 数据模型
├── templates/           # Jinja2 页面
├── static/              # CSS / JS / 图片
├── data/                # 静态数据
├── seed_demo.py         # 演示数据种子
├── seed_products.py     # 商城商品种子
├── deploy/              # 生产部署（nginx / systemd）
└── .env.example         # 环境变量模板（数据库 / AI / 管理后台账号）
```

## 怎么用

```bat
start_server.bat        :: Windows 本地（waitress）
```

Linux 生产：

```bash
gunicorn -c gunicorn.conf.py wsgi:app
```

环境变量见 `.env.example`：MySQL 连接、DeepSeek API Key、舌诊服务、管理后台账号，全部强制走环境变量，不落代码。

## 设计思路

- **AI 能力门控**：营养师对话与舌诊按会员权益限流，免费用户可体验、付费用户深度使用
- **打卡闭环**：三餐记录 + 评分 + 连续天数，把"推荐"变成"日常习惯"
- **配置外置**：密钥与数据库凭据全部环境变量化，代码可直接公开

## 技术栈

Flask · MySQL · DeepSeek · waitress / gunicorn · Jinja2
