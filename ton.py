# -*- coding: utf-8 -*-
"""
舌诊 API 调用脚本

流程：
1. 上传图片到临时图床获取公开 URL
2. V2 面舌检测（scene=1 问答推断）
3. 如果返回 inquiry_questions → 调 V1 问诊获取报告
4. 如果返回 answer_type=2 → 直接输出报告
"""

import os, json, sys, base64, requests, io

# ── 强制 UTF-8 输出 ───────────────────────────────────
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from app_config import TONGUE_APPCODE as _appcode, IMGBB_API_KEY as _imgbb_key, FREEIMAGE_API_KEY as _freeimage_key
APPCODE = _appcode if _appcode else '"c1096aba708a443786334a75ee02216b"'

V2_HOST = "https://ali-market-tongue-detect-v2.macrocura.com"
V2_PATH = "/diagnose/face-tongue/result/"

V1_HOST = "https://ali-market-tongue-detect.macrocura.com"
V1_PATH = "/diagnose/tongue/inquiry/report/"

IMAGE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "733509249.jpg")

AUTH = {"Authorization": f"APPCODE {APPCODE}"}
JSON_HDR = {**AUTH, "Content-Type": "application/json; charset=UTF-8"}


def upload_to_host(image_path: str) -> str | None:
    with open(image_path, "rb") as f:
        raw = f.read()
    services = [
        ("0x0.st", lambda: _upload_0x0(raw)),
        ("imgbb", lambda: _upload_imgbb(raw)),
        ("freeimage.host", lambda: _upload_freeimage(raw)),
    ]
    for name, fn in services:
        print(f"  尝试 {name} ...")
        try:
            url = fn()
            if url:
                print(f"  成功: {url}")
                return url
        except Exception as e:
            print(f"  失败: {e}")
    return None


def _upload_0x0(raw):
    r = requests.post("https://0x0.st", files={"file": ("tongue.jpg", raw)}, timeout=30)
    if r.status_code == 200:
        u = r.text.strip()
        return u if u.startswith("http") else None
    return None


def _upload_imgbb(raw):
    b64 = base64.b64encode(raw).decode()
    r = requests.post("https://api.imgbb.com/1/upload", data={"key": "b746f0fea2aade8be9fc6711025725a4", "image": b64}, timeout=30)
    if r.status_code == 200:
        return r.json().get("data", {}).get("url")
    return None


def _upload_freeimage(raw):
    r = requests.post("https://freeimage.host/api/1/upload", data={"key": "6d207e02198a847aa98d0a2a901485a5"}, files={"source": ("tongue.jpg", raw)}, timeout=30)
    if r.status_code == 200:
        d = r.json()
        return d.get("image", {}).get("url") or d.get("image", {}).get("display_url")
    return None


def call_v2_detect(tf_image_url: str) -> dict:
    body = {"scene": 1, "tf_image": tf_image_url}
    url = V2_HOST + V2_PATH
    print(f"\n[V2] POST {url}")
    resp = requests.post(url, json=body, headers=JSON_HDR, timeout=60)
    resp.raise_for_status()
    return resp.json()


def call_v1_inquiry(session_id: str, basic_answers: list, addition_answers: list = None) -> dict:
    body = {
        "session_id": session_id,
        "basic_answers": basic_answers,
        "addition_answers": addition_answers or [{"id": 1000000, "answer": "1"}],
    }
    url = V1_HOST + V1_PATH
    print(f"\n[V1] POST {url}")
    resp = requests.post(url, json=body, headers=JSON_HDR, timeout=30)
    resp.raise_for_status()
    return resp.json()


def print_report(data: dict):
    if data.get("answer_type") == 2:
        r = data.get("report", {})
        print("\n" + "=" * 50)
        print(f"体质名称: {r.get('syndrome_name', '未知')}")
        print(f"体质说明: {r.get('syndrome_explain', '无')}")
        print(f"风险提示: {r.get('risk_warning', '无')}")
        print(f"诊断说明: {r.get('diagnose_explain', '无')}")
        items = r.get('diagnose_key_words', [])
        if items:
            print(f"诊断关键词: {', '.join(items)}")
        for s in r.get("symptom_names", []):
            print(f"  - [{s.get('type', '')}] {s.get('name', '')}: {s.get('desc', '')}")
        foods = r.get("suggest_food", "")
        if foods:
            print(f"\n饮食建议:\n{foods}")
        commodities = r.get("commodity", [])
        if commodities:
            print(f"\n推荐商品:")
            for c in commodities:
                print(f"  - {c.get('commodity_name', '')}")
        print("=" * 50)
    elif data.get("answer_type") == 1:
        qs = data.get("addition_questions", [])
        print(f"\n还需回答 {len(qs)} 个补充问题 (session_id={data.get('session_id')})")
    else:
        print(f"\nanswer_type={data.get('answer_type')}")


# ── 主流程 ────────────────────────────────────────────
if __name__ == "__main__":
    if not os.path.exists(IMAGE_PATH):
        print(f"错误: 图片文件不存在: {IMAGE_PATH}")
        sys.exit(1)

    print(f"舌象图片: {IMAGE_PATH}")

    # Step 1: 上传图床
    print("\n>>> 上传图片到图床...")
    public_url = upload_to_host(IMAGE_PATH)
    if not public_url:
        public_url = input("\n自动上传失败，请手动输入图片的公开 URL: ").strip()
        if not public_url:
            print("未提供 URL，退出。")
            sys.exit(1)

    # Step 2: V2 检测
    try:
        v2 = call_v2_detect(public_url)
    except Exception as e:
        print(f"V2 请求失败: {e}")
        sys.exit(1)

    print("[V2] 响应:", json.dumps(v2, ensure_ascii=False, indent=2))

    if not v2.get("success"):
        print(f"V2 失败: code={v2.get('code')} msg={v2.get('msg')}")
        sys.exit(1)

    data = v2.get("data", {})

    # 情况1: 直接返回报告
    if data.get("answer_type") == 2:
        print_report(data)
        sys.exit(0)

    # 情况2: V2 返回了 inquiry_questions
    inquiry_qs = data.get("inquiry_questions")
    session_id = data.get("session_id")

    if inquiry_qs and session_id:
        print(f"\nV2 返回了 {len(inquiry_qs)} 个问诊问题:")
        for q in inquiry_qs:
            print(f"  {q.get('name')} (value={q.get('value')})")

        # 用 inquiry_questions 的 value UUID 作为 V1 的 basic_answers
        # 这里 id 用 idx+1 作为占位；实际可能需要从问题目录查询真实 id
        basic_answers = []
        for idx, q in enumerate(inquiry_qs):
            basic_answers.append({
                "id": idx + 1,
                "answer": q.get("value", ""),
            })

        print(f"\n自动构造 basic_answers ({len(basic_answers)} 条)")

        try:
            v1 = call_v1_inquiry(session_id, basic_answers)
        except Exception as e:
            print(f"V1 请求失败: {e}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"响应: {e.response.text[:500]}")
            sys.exit(1)

        print("[V1] 响应:", json.dumps(v1, ensure_ascii=False, indent=2))

        if v1.get("success"):
            v1_data = v1.get("data", {})
            if v1_data.get("answer_type") == 1:
                # V1 返回了更多问题，需要继续回答
                print("\nV1 返回了补充问题，需要继续问答流程。")
                print_report(v1_data)
            else:
                print_report(v1_data)
        else:
            print(f"V1 失败: code={v1.get('code')} msg={v1.get('msg')}")
    else:
        print(f"\nV2 返回结构未知，data keys: {list(data.keys())}")
