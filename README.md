# 慧食图谱 app15（合并版）

本工程由两条并行分支合并而成：

- **分支 B（app14_branchB_refactored）**：重构版——管理后台、积分商城（shop_products 表）、菜品元数据、舌诊系统提示词、图片托管（imgbb/freeimage）、CSRF 与安全响应头加固、运动计划（sport-plan.js）
- **分支 A（appv12_branchA_fullfeatured）**：全功能版——会员中心（付费/积分兑换）、今日多维打卡（连续天数）、体测评分、舌诊结构化报告、营养洞察、跟练计时器、生产部署（gunicorn/nginx/systemd）

app15 = 以分支 B 为基础，完整并入分支 A 的全部功能。

## 功能清单

| 模块 | 来源 | 说明 |
| --- | --- | --- |
| 管理后台 /admin | B | 用户/订单/商品/帖子/评论/舌诊记录管理 |
| 积分商城 | B | shop_products 商品列表 + 统一兑换（兼容旧商品） |
| 会员中心 | A | 月/季/半年/年付费方案 + 积分兑换会员 |
| 今日任务卡 | A | 三餐/饮水/运动/舌诊四任务 + 连续打卡天数 |
| 体测评分 | A | 饮水/膳食/运动/体质四维评分 |
| 舌诊报告页 | A | 结构化体质报告 + 推荐菜谱 |
| 营养洞察 | A | /nutrition_insight API |
| 运动计时器 | A | 开始/暂停/重置/完成保存 + 跟练步骤 |
| 运动计划 | B | sport-plan.js 运动与计划页 |
| AI 营养师对话 | A+B | VIP 权益门控（会员每天 20 次对话 / 2 次舌诊） |
| 社区/收藏/三餐 | 共有 | 两分支一致的模块 |

## 主要 API

- 会员：`POST /membership/purchase`、`POST /membership/exchange`
- 打卡汇总：`GET /checkin_today`、`GET /get_body_scores`
- 舌诊：`POST /tongue/diagnose`、`GET /tongue/report/<id>`
- 营养洞察：`GET /nutrition_insight`
- 商城（B）：`GET /shop/products`、`POST /exchange`

## 运行

```bat
start_server.bat        :: Windows 本地（waitress）
```

Linux 生产：`gunicorn -c gunicorn.conf.py wsgi:app`（见 deploy/ 目录）。

环境变量见 `.env.example`（数据库、AI、舌诊、管理后台账号）。
