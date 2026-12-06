# -*- coding: utf-8 -*-
"""重建 shop_products：3 个核心自有产品 + 10 个衍生产品（以核心产品为原料）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from models.database import get_db

PRODUCTS = [
    # ---- 三大核心产品 ----
    dict(name="晓青龙 紫苏子干姜本草饮", icon="🌿", price=79, points_cost=79,
         category="核心产品", image="/static/images/products/本草饮.png", sort_order=1,
         description="专注呼吸健康，维护气道舒适 · 30ml/支"),
    dict(name="徽珍 十菌汤膳", icon="🍄", price=98, points_cost=98,
         category="核心产品", image="/static/images/products/十菌汤膳.png", sort_order=2,
         description="十种山珍菌菇，自然烘干无硫熏 · 135g/盒"),
    dict(name="致方堂 有机刺梨原汁", icon="🍊", price=130, points_cost=130,
         category="核心产品", image="/static/images/products/刺梨原汁.png", sort_order=3,
         description="100%有机刺梨鲜榨，天然维C宝库 · 30ml×7袋"),
    # ---- 十菌系列（原料：十菌汤膳）----
    dict(name="十菌土鸡汤", icon="🍲", price=45, points_cost=45, category="十菌系列", image="/static/images/养生产品/十菌土鸡汤.png", sort_order=4, description="以徽珍十菌汤膳为原料 · 320kcal/份"),
    dict(name="十菌排骨汤", icon="🥘", price=42, points_cost=42, category="十菌系列", image="/static/images/养生产品/十菌排骨汤.png", sort_order=5, description="以徽珍十菌汤膳为原料 · 360kcal/份"),
    dict(name="十菌豆腐煲", icon="🫕", price=32, points_cost=32, category="十菌系列", image="/static/images/养生产品/十菌豆腐煲.png", sort_order=6, description="以徽珍十菌汤膳为原料 · 260kcal/份"),
    dict(name="十菌素什锦", icon="🥗", price=28, points_cost=28, category="十菌系列", image="/static/images/养生产品/十菌素什锦.png", sort_order=7, description="以徽珍十菌汤膳为原料 · 220kcal/份"),
    dict(name="十菌拌面", icon="🍜", price=25, points_cost=25, category="十菌系列", image="/static/images/养生产品/十菌拌面.png", sort_order=8, description="以徽珍十菌汤膳为原料 · 430kcal/份"),
    # ---- 刺梨系列（原料：刺梨原汁）----
    dict(name="刺梨蜂蜜饮", icon="🍯", price=15, points_cost=15, category="刺梨系列", image="/static/images/养生产品/刺梨蜂蜜饮.png", sort_order=9, description="以致方堂刺梨原汁为原料 · 90kcal/杯"),
    dict(name="刺梨柠檬气泡水", icon="🥤", price=18, points_cost=18, category="刺梨系列", image="/static/images/养生产品/刺梨柠檬气泡水.png", sort_order=10, description="以致方堂刺梨原汁为原料 · 70kcal/杯"),
    dict(name="刺梨酸奶杯", icon="🍦", price=20, points_cost=20, category="刺梨系列", image="/static/images/养生产品/刺梨酸奶杯.png", sort_order=11, description="以致方堂刺梨原汁为原料 · 160kcal/杯"),
    dict(name="刺梨燕麦粥", icon="🥣", price=16, points_cost=16, category="刺梨系列", image="/static/images/养生产品/刺梨燕麦粥.png", sort_order=12, description="以致方堂刺梨原汁为原料 · 210kcal/碗"),
    dict(name="刺梨水果沙拉", icon="🍓", price=22, points_cost=22, category="刺梨系列", image="/static/images/养生产品/刺梨水果沙拉.png", sort_order=13, description="以致方堂刺梨原汁为原料 · 130kcal/份"),
]


def main():
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM shop_products")
            for p in PRODUCTS:
                cur.execute(
                    """INSERT INTO shop_products
                       (name, icon, description, price, points_cost, category, image, active, stock, sort_order)
                       VALUES (%(name)s, %(icon)s, %(description)s, %(price)s, %(points_cost)s,
                               %(category)s, %(image)s, 1, 99, %(sort_order)s)""",
                    p,
                )
            conn.commit()
            cur.execute("SELECT COUNT(*) AS n FROM shop_products")
            print("shop_products 重建完成，共", cur.fetchone()["n"], "个产品")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
