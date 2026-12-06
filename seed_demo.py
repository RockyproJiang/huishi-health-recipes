# -*- coding: utf-8 -*-
"""
社区演示数据种子脚本 v2（新图片 + 味道/难度/小插曲字段 + 真实评论）
用法: python seed_demo.py  （幂等：会重建演示用户发布的帖子和评论）
"""
import os
import sys
import json
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from werkzeug.security import generate_password_hash
from models.database import get_db

DEMO_USERS = [
    ("shiguang",   "shiguang123", "食光漫步 · 美食博主",   "黄金会员"),
    ("yangsheng",  "yangsheng123", "养生小厨娘 · 营养师",   "黄金会员"),
    ("laowang",    "laowang123",  "健身老王 · 私教",       "白银会员"),
    ("zhongyi",    "zhongyi123",  "中医小课堂 · 医师",     "白银会员"),
    ("jianfei",    "jianfei123",  "减脂日记 · 在校学生",   "普通会员"),
]

IMG = "/static/uploads/community/"
POSTS = [
    dict(user="shiguang", title="一周不重样的养生早餐合集",
         content="坚持每天早上给自己做一份元气早餐，这一周换了 7 种搭配：\n周一山药红枣粥配水煮蛋，周二燕麦牛奶碗，周三小米南瓜粥配凉拌木耳……\n最关键的是全部 20 分钟内搞定，上班族也能坚持！早餐吃好了，一上午都精神。",
         images=["c11.jpg", "c12.jpg", "c13.jpg"], dish="山药红枣粥", dtype="breakfast",
         effect="健脾养胃 · 补气养血", taste="清淡 / 软糯", difficulty="新手友好",
         story="最开始只想随便煮个粥，后来发现摆盘拍照特别治愈，就变成每天早上的仪式感了，室友都被我带动的开始吃早餐了。"),
    dict(user="yangsheng", title="秋冬必喝的四神汤，祛湿健脾",
         content="最近总觉得身体沉重没精神，多半是湿气重。分享我妈教我的四神汤：茯苓、莲子、山药、芡实各 15g，配排骨炖 1.5 小时。\n连喝一周，整个人轻快了太多，舌苔也干净了。脾胃虚弱的朋友一定要试试！",
         images=["c2.jpg", "c4.jpg"], dish="四神汤", dtype="soup",
         effect="祛湿健脾 · 安神助眠", taste="清淡", difficulty="有点挑战",
         story="第一锅水加多了炖成了「四神水」，被我奶奶吐槽了半天，第二锅才找到感觉，火候真的是关键。"),
    dict(user="laowang", title="跑步 3 个月，从 5km 到 21km",
         content="三个月前跑 2 公里就喘，昨晚完成了人生第一个半马！分享一下新手心得：\n1. 配速比想象中重要，630 配速舒服跑完比 530 崩掉强\n2. 跑前动态拉伸，跑后泡沫轴放松\n3. 每周跑量增幅不超过 10%\n坚持记录，身体会给你答案。",
         images=["c8.jpg", "c7.jpg"], dish="", dtype="", effect="", taste="", difficulty="",
         story="第一次尝试 15 公里的时候在 12 公里处直接撞墙，走回来的路上一直在怀疑人生，没想到昨晚能跑完全程。"),
    dict(user="zhongyi", title="舌诊小课堂：你的舌头会说话",
         content="很多粉丝问我舌象怎么看，今天讲最基础的：\n舌红苔黄 → 多为热证，少吃辛辣油炸；\n舌淡苔白 → 多为虚寒，忌生冷，可喝姜枣茶；\n舌边齿痕 → 脾虚湿重，山药薏米粥安排上。\nApp 里的 AI 舌诊也能初步分析，记得配合面诊哦。",
         images=["c14.jpg"], dish="姜枣茶", dtype="tea",
         effect="温中散寒 · 补血养颜", taste="微苦回甘", difficulty="新手友好",
         story=""),
    dict(user="jianfei", title="大学食堂减脂餐怎么吃？",
         content="一个月瘦了 6 斤，没饿肚子！我的食堂公式：\n🥦 一拳头蔬菜 + 一掌心蛋白质 + 一拳头主食\n主食换成杂粮饭/玉米/红薯，饮料全部换无糖茶。\n晚上 8 点后不进食，配合每晚跳绳 2000 个，亲测有效！",
         images=["c1.jpg", "c16.jpg", "c15.jpg"], dish="杂粮饭", dtype="lunch",
         effect="低GI · 高纤维", taste="清淡", difficulty="新手友好",
         story="室友看我天天称重，说我都魔怔了，结果一个月后他跟着我一起吃，现在他比我瘦得还快。"),
    dict(user="yangsheng", title="失眠星人的睡前小米粥",
         content="小米 50g + 桂圆 8 颗 + 莲子 10 颗，睡前 2 小时喝一小碗。\n小米养胃安神，桂圆补益心脾，坚持两周，入睡明显快了。别放太多糖哦！",
         images=["c3.jpg"], dish="桂圆莲子小米粥", dtype="porridge",
         effect="养心安神 · 改善失眠", taste="清甜 / 软糯", difficulty="新手友好",
         story="试过加红枣，颜色是好看，但喝完反而有点燥，桂圆真的就够了。"),
    dict(user="laowang", title="瑜伽初体验：原来拉伸这么爽",
         content="被女朋友拉去上瑜伽课，本来只想躺着，结果一节课下来大汗淋漓！\n下犬式做成了弔死鬼式，教练说慢慢来。长期撸铁的人真的需要拉伸，肩背松快太多了。以后每周固定两次。",
         images=["c9.jpg", "c10.jpg"], dish="", dtype="", effect="", taste="", difficulty="",
         story="全教室就我一个男生，一开始特别尴尬，第二节课就无所谓了，练完真的舒服。"),
    dict(user="shiguang", title="立冬进补：当归生姜羊肉汤",
         content="立冬这天按老习俗炖了当归生姜羊肉汤。\n羊肉 500g 焯水，当归 10g、生姜 30g，小火炖 2 小时，出锅前撒枸杞盐调味。\n喝完浑身暖暖的，手脚冰凉的姐妹冬天一定要安排！",
         images=["c2.jpg", "c6.jpg", "c5.jpg"], dish="当归生姜羊肉汤", dtype="soup",
         effect="温阳散寒 · 补血调经", taste="鲜香", difficulty="有点挑战",
         story="当归放多了会苦，第一次翻车后学乖了：10g 是极限，再多汤就没法喝了。"),
    dict(user="zhongyi", title="上班族护肝茶这样泡才对",
         content="久坐熬夜党看过来：枸杞 10 粒 + 菊花 3 朵 + 决明子 5g，80 度水冲泡。\n枸杞养肝明目，菊花清肝火，决明子润肠。下午 3 点来一杯，比咖啡温和多了。",
         images=["c13.jpg", "c14.jpg"], dish="枸杞菊花茶", dtype="tea",
         effect="清肝明目 · 润肠通便", taste="微苦回甘", difficulty="新手友好",
         story=""),
    dict(user="jianfei", title="低卡又饱腹的燕麦杯教程",
         content="隔夜燕麦杯真的是懒人福音：\n底铺燕麦 40g → 倒无糖酸奶 → 水果丁 → 再一层燕麦 → 冷藏一夜。\n早上拿出来撒点坚果，5 分钟吃完出门，热量才 300 大卡左右！",
         images=["c12.jpg", "c1.jpg"], dish="燕麦杯", dtype="breakfast",
         effect="饱腹低卡 · 高纤助排", taste="酸甜", difficulty="新手友好",
         story="第一次做水加多了成燕麦糊，冷藏后倒是意外像布丁，也算是发现新吃法了。"),
]

COMMENTS = [
    (0, "yangsheng", "摆盘也太治愈了！求燕麦碗的详细做法~", "2025-11-10 08:22:00"),
    (0, "jianfei", "收藏了，明天开始照着吃！", "2025-11-10 09:05:00"),
    (0, "laowang", "早餐吃好真的重要，练前练后状态差很多", "2025-11-10 12:40:00"),
    (0, "zhongyi", "山药红枣粥适合脾胃虚的，搭配很合理", "2025-11-10 14:18:00"),
    (1, "shiguang", "刚炖上，满屋子都是香味！", "2025-11-10 19:12:00"),
    (1, "zhongyi", "四神汤是经典方，点赞科普", "2025-11-10 20:33:00"),
    (1, "jianfei", "湿气重的真的可以试试，我喝了两周有效", "2025-11-11 10:02:00"),
    (1, "laowang", "排骨版本是不是更香？下次试试", "2025-11-11 11:26:00"),
    (2, "shiguang", "半马大神！求带练 😆", "2025-11-11 08:00:00"),
    (2, "laowang", "配速 630 深有同感，稳住才能跑得远", "2025-11-11 08:15:00"),
    (2, "jianfei", "每周增幅 10% 这个原则太对了，我之前瞎跑伤过膝盖", "2025-11-11 13:44:00"),
    (3, "yangsheng", "讲得好清楚，已对照自查", "2025-11-11 15:30:00"),
    (3, "shiguang", "齿痕舌本人了，这就去煮山药薏米粥", "2025-11-11 16:02:00"),
    (4, "laowang", "食堂减脂还能瘦 6 斤，厉害了", "2025-11-12 09:10:00"),
    (4, "yangsheng", "拳头记忆法很实用，转给我妹", "2025-11-12 10:22:00"),
    (4, "shiguang", "晚上 8 点后不进食太难了，先收藏", "2025-11-12 12:31:00"),
    (5, "jianfei", "失眠患者马克！今晚就煮", "2025-11-12 21:00:00"),
    (5, "zhongyi", "小米粥养胃，加桂圆更佳，好方子", "2025-11-12 21:47:00"),
    (6, "shiguang", "下犬式做成弔死鬼式哈哈哈哈", "2025-11-12 22:05:00"),
    (6, "yangsheng", "撸铁的人真的要拉伸，说得对", "2025-11-12 22:30:00"),
    (7, "yangsheng", "立冬进补正当时，学着炖一锅", "2025-11-13 08:12:00"),
    (7, "zhongyi", "当归 10g 是安全的量，补充一下", "2025-11-13 09:03:00"),
    (8, "shiguang", "下午三点正是困的时候，试试", "2025-11-13 10:15:00"),
    (8, "jianfei", "决明子对便秘真的有用！", "2025-11-13 11:20:00"),
    (9, "yangsheng", "燕麦杯+酸奶是绝配，我也常做", "2025-11-13 12:00:00"),
    (9, "laowang", "300 大卡当早餐会不会太少？", "2025-11-13 12:35:00"),
]

FOLLOWS = [
    ("shiguang", "yangsheng"), ("shiguang", "zhongyi"),
    ("yangsheng", "shiguang"), ("yangsheng", "zhongyi"),
    ("laowang", "shiguang"), ("laowang", "yangsheng"),
    ("jianfei", "shiguang"), ("jianfei", "yangsheng"), ("jianfei", "laowang"),
    ("zhongyi", "yangsheng"),
]


def main():
    conn = get_db()
    try:
        with conn.cursor() as cur:
            # ---- 1. 虚拟用户 ----
            uid = {}
            for username, password, _desc, vip in DEMO_USERS:
                cur.execute("SELECT id FROM users WHERE username=%s", (username,))
                row = cur.fetchone()
                if row:
                    uid[username] = row["id"]
                    continue
                cur.execute(
                    "INSERT INTO users (username, password_hash, vip_level, points) VALUES (%s,%s,%s,%s)",
                    (username, generate_password_hash(password), vip, 120),
                )
                conn.commit()
                new_id = cur.lastrowid
                cur.execute("INSERT INTO health_profile (user_id) VALUES (%s)", (new_id,))
                conn.commit()
                uid[username] = new_id
                print(f"  + 用户 {username} (id={new_id})")

            # ---- 2. 清掉旧演示帖子重建 ----
            cur.execute("DELETE FROM community_posts WHERE user_id IN (%s)" % ",".join(str(i) for i in uid.values()))
            conn.commit()

            now = datetime.now()
            pid_by_idx = {}
            for idx, p in enumerate(POSTS):
                images = json.dumps([IMG + i for i in p["images"]])
                views = 200 + idx * 137 + (idx * 37) % 90
                likes_n = 12 + idx * 9
                dislikes_n = idx % 3
                created = (now - timedelta(days=idx + 1, hours=idx * 3)).strftime("%Y-%m-%d %H:%M:%S")
                cur.execute(
                    """INSERT INTO community_posts
                       (user_id, title, content, images, dish_name, dish_type, effect_text, taste, difficulty, story,
                        status, views, likes, dislikes, comments_count, sort_order, created_at)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'approved',%s,%s,%s,0,%s,%s)""",
                    (uid[p["user"]], p["title"], p["content"], images, p["dish"], p["dtype"],
                     p["effect"], p["taste"], p["difficulty"], p["story"],
                     views, likes_n, dislikes_n, 1 + idx % 3, created),
                )
                conn.commit()
                pid_by_idx[idx] = cur.lastrowid
                print(f"  + 帖子 [{p['user']}] {p['title']}")

            # ---- 3. 评论（含真实时间与楼层） ----
            for post_idx, author, text, ts in COMMENTS:
                pid = pid_by_idx.get(post_idx)
                if not pid:
                    continue
                cur.execute(
                    "INSERT INTO post_comments (post_id, user_id, content, created_at) VALUES (%s,%s,%s,%s)",
                    (pid, uid[author], text, ts),
                )
                conn.commit()

            cur.execute("""
                UPDATE community_posts p
                SET p.comments_count = (SELECT COUNT(*) FROM post_comments c WHERE c.post_id = p.id)
            """)
            conn.commit()
            print("  + %d 条评论完成" % len(COMMENTS))

            # ---- 4. 点赞 ----
            like_pairs = [
                (i, u) for i in range(len(POSTS))
                for u in ("shiguang", "yangsheng", "laowang", "zhongyi", "jianfei")
                if POSTS[i]["user"] != u and (i + hash(u)) % 3 != 0
            ]
            for post_idx, username in like_pairs:
                pid = pid_by_idx.get(post_idx)
                if not pid:
                    continue
                cur.execute(
                    "INSERT IGNORE INTO post_likes (user_id, post_id, like_type) VALUES (%s,%s,1)",
                    (uid[username], pid),
                )
                conn.commit()
            print("  + 点赞记录完成")

            # ---- 5. 关注 ----
            for follower, followee in FOLLOWS:
                cur.execute(
                    "INSERT IGNORE INTO user_follows (follower_id, followee_id) VALUES (%s,%s)",
                    (uid[follower], uid[followee]),
                )
                conn.commit()
            print("  + 关注关系完成")
    finally:
        conn.close()

    print("\n===== 演示账号 =====")
    for username, password, desc, _vip in DEMO_USERS:
        print(f"  {username:<12} 密码: {password:<14} {desc}")
    print("====================")


if __name__ == "__main__":
    main()
