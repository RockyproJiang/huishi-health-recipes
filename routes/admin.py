import os
import json
from datetime import datetime
from flask import Blueprint, request, jsonify, session, current_app, send_from_directory
from app_config import ADMIN_USERNAME, ADMIN_PASSWORD
from models.database import get_db

admin_bp = Blueprint('admin', __name__)


def _require_admin():
    if not session.get('is_admin'):
        return jsonify({'error': '请先登录管理后台'}), 401
    return None


def _avatar_url(avatar):
    if not avatar or avatar == 'default.png':
        return ''
    return '/static/uploads/' + avatar


def _serialize_admin_post(row):
    images = []
    if row.get('images'):
        try:
            images = json.loads(row['images'])
        except Exception:
            images = []
    return {
        'id': row['id'],
        'user_id': row['user_id'],
        'username': row.get('username') or '',
        'avatar': _avatar_url(row.get('author_avatar')),
        'title': row.get('title') or '',
        'content': row.get('content') or '',
        'images': images,
        'dish_name': row.get('dish_name') or '',
        'dish_type': row.get('dish_type') or '',
        'effect_text': row.get('effect_text') or '',
        'status': row.get('status') or 'approved',
        'views': row.get('views') or 0,
        'likes': row.get('likes') or 0,
        'comments_count': row.get('comments_count') or 0,
        'sort_order': row.get('sort_order') or 0,
        'created_at': str(row.get('created_at') or ''),
    }


# ---------- Auth ----------
@admin_bp.route('/admin', methods=['GET'])
def admin_page():
    return send_from_directory(os.path.join(current_app.root_path, 'templates'), 'admin.html')


@admin_bp.route('/admin/api/session', methods=['GET'])
def admin_session():
    return jsonify({'logged_in': bool(session.get('is_admin'))})


@admin_bp.route('/admin/api/login', methods=['POST'])
def admin_login():
    data = request.get_json(force=True, silent=True) or {}
    username = (data.get('username') or '').strip()
    password = (data.get('password') or '').strip()
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        session['is_admin'] = True
        session.permanent = True
        return jsonify({'success': True})
    return jsonify({'error': '用户名或密码错误'}), 401


@admin_bp.route('/admin/api/logout', methods=['POST'])
def admin_logout():
    session.pop('is_admin', None)
    return jsonify({'success': True})


# ---------- Overview ----------
@admin_bp.route('/admin/api/stats', methods=['GET'])
def admin_stats():
    guard = _require_admin()
    if guard: return guard
    conn = get_db()
    try:
        with conn.cursor() as cur:
            stats = {}
            for key, sql in {
                'users': "SELECT COUNT(*) c FROM users",
                'posts': "SELECT COUNT(*) c FROM community_posts",
                'pending_posts': "SELECT COUNT(*) c FROM community_posts WHERE status='pending'",
                'comments': "SELECT COUNT(*) c FROM post_comments",
                'orders': "SELECT COUNT(*) c FROM orders",
                'products': "SELECT COUNT(*) c FROM shop_products",
                'exercises': "SELECT COUNT(*) c FROM exercise_log",
                'tongues': "SELECT COUNT(*) c FROM tongue_records",
            }.items():
                cur.execute(sql)
                stats[key] = cur.fetchone()['c']
            cur.execute("SELECT COALESCE(SUM(views),0) v, COALESCE(SUM(likes),0) l FROM community_posts")
            row = cur.fetchone()
            stats['total_views'] = row['v']
            stats['total_likes'] = row['l']
            cur.execute("SELECT username, points FROM users ORDER BY points DESC LIMIT 5")
            stats['top_users'] = cur.fetchall()
            cur.execute("""
                SELECT DATE(created_at) d, COUNT(*) c FROM community_posts
                WHERE created_at >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
                GROUP BY DATE(created_at) ORDER BY d""")
            stats['posts_7d'] = cur.fetchall()
            _ensure_override_table(cur)
            ov = _load_overrides(cur)
            for k, v in ov.items():
                if k in stats:
                    stats[k] = v
            stats['overrides'] = ov
        return jsonify(stats)
    finally:
        conn.close()


# ---------- Users ----------
@admin_bp.route('/admin/api/users', methods=['GET'])
def admin_users():
    guard = _require_admin()
    if guard: return guard
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT u.id, u.username, u.avatar, u.points, u.vip_level, u.created_at,
                       h.height, h.weight, h.age, h.gender, h.plan_tag,
                       (SELECT COUNT(*) FROM community_posts p WHERE p.user_id = u.id) AS post_count,
                       (SELECT COUNT(*) FROM orders o WHERE o.user_id = u.id) AS order_count
                FROM users u
                LEFT JOIN health_profile h ON h.user_id = u.id
                ORDER BY u.id ASC""")
            users = [{
                'id': r['id'], 'username': r['username'], 'avatar': _avatar_url(r['avatar']),
                'points': r['points'], 'vip_level': r['vip_level'] or '普通会员',
                'created_at': str(r['created_at']),
                'height': float(r['height']) if r.get('height') is not None else None,
                'weight': float(r['weight']) if r.get('weight') is not None else None,
                'age': r.get('age'), 'gender': r.get('gender') or '', 'plan_tag': r.get('plan_tag') or '',
                'post_count': r['post_count'], 'order_count': r['order_count'],
            } for r in cur.fetchall()]
        return jsonify({'users': users})
    finally:
        conn.close()


@admin_bp.route('/admin/api/users/<int:user_id>', methods=['POST'])
def admin_edit_user(user_id):
    guard = _require_admin()
    if guard: return guard
    data = request.get_json(force=True, silent=True) or {}
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM users WHERE id = %s", (user_id,))
            if not cur.fetchone():
                return jsonify({'error': '用户不存在'}), 404
            fields, params = [], []
            for col, cast in (('username', str), ('vip_level', str), ('avatar', str)):
                if col in data:
                    fields.append(f"{col} = %s")
                    params.append(str(data[col])[:100] if cast is str else data[col])
            if 'points' in data:
                try:
                    fields.append("points = %s")
                    params.append(int(data['points']))
                except (TypeError, ValueError):
                    return jsonify({'error': '积分必须为整数'}), 400
            if not fields:
                return jsonify({'error': '没有可更新字段'}), 400
            params.append(user_id)
            cur.execute(f"UPDATE users SET {', '.join(fields)} WHERE id = %s", params)
            conn.commit()
        return jsonify({'success': True})
    finally:
        conn.close()


# ---------- Orders ----------
@admin_bp.route('/admin/api/orders', methods=['GET'])
def admin_orders():
    guard = _require_admin()
    if guard: return guard
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT o.*, u.username FROM orders o LEFT JOIN users u ON o.user_id = u.id
                ORDER BY o.created_at DESC LIMIT 200""")
            orders = [{
                'id': r['id'], 'user_id': r['user_id'], 'username': r.get('username') or '',
                'item_name': r['item_name'], 'points_cost': r['points_cost'],
                'created_at': str(r['created_at']),
            } for r in cur.fetchall()]
        return jsonify({'orders': orders})
    finally:
        conn.close()


# ---------- Products ----------
@admin_bp.route('/admin/api/products', methods=['GET'])
def admin_products():
    guard = _require_admin()
    if guard: return guard
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM shop_products ORDER BY sort_order ASC, id ASC")
            products = [{
                'id': r['id'], 'name': r['name'], 'icon': r['icon'], 'description': r['description'],
                'price': float(r['price']), 'points_cost': r['points_cost'], 'category': r['category'],
                'image': r['image'] or '', 'active': bool(r['active']), 'stock': r['stock'],
                'sort_order': r['sort_order'],
            } for r in cur.fetchall()]
        return jsonify({'products': products})
    finally:
        conn.close()


def _product_fields(data):
    fields, params = [], []
    mapping = {
        'name': str, 'icon': str, 'description': str, 'category': str, 'image': str,
        'price': float, 'points_cost': int, 'stock': int, 'sort_order': int, 'active': int,
    }
    for col, cast in mapping.items():
        if col in data:
            try:
                fields.append(f"{col} = %s")
                params.append(cast(data[col]))
            except (TypeError, ValueError):
                raise ValueError(f'字段 {col} 类型错误')
    return fields, params


@admin_bp.route('/admin/api/products', methods=['POST'])
def admin_create_product():
    guard = _require_admin()
    if guard: return guard
    data = request.get_json(force=True, silent=True) or {}
    if not (data.get('name') or '').strip():
        return jsonify({'error': '商品名称必填'}), 400
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO shop_products (name, icon, description, price, points_cost, category, image, active, stock, sort_order)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                (str(data.get('name'))[:100], str(data.get('icon') or '🎁')[:20],
                 str(data.get('description') or '')[:255],
                 float(data.get('price') or 0), int(data.get('points_cost') or 0),
                 str(data.get('category') or '养生产品')[:30], str(data.get('image') or '')[:255],
                 1 if data.get('active', 1) else 0, int(data.get('stock') or 99),
                 int(data.get('sort_order') or 0)))
            conn.commit()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 400
    finally:
        conn.close()


@admin_bp.route('/admin/api/products/<int:pid>', methods=['POST'])
def admin_edit_product(pid):
    guard = _require_admin()
    if guard: return guard
    data = request.get_json(force=True, silent=True) or {}
    try:
        fields, params = _product_fields(data)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    if not fields:
        return jsonify({'error': '没有可更新字段'}), 400
    conn = get_db()
    try:
        with conn.cursor() as cur:
            params.append(pid)
            cur.execute(f"UPDATE shop_products SET {', '.join(fields)} WHERE id = %s", params)
            conn.commit()
        return jsonify({'success': True})
    finally:
        conn.close()


@admin_bp.route('/admin/api/products/<int:pid>', methods=['DELETE'])
def admin_delete_product(pid):
    guard = _require_admin()
    if guard: return guard
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM shop_products WHERE id = %s", (pid,))
            conn.commit()
        return jsonify({'success': True})
    finally:
        conn.close()


# ---------- Community posts ----------
@admin_bp.route('/admin/api/posts', methods=['GET'])
def admin_posts():
    guard = _require_admin()
    if guard: return guard
    status = request.args.get('status', '')
    conn = get_db()
    try:
        with conn.cursor() as cur:
            sql = """SELECT p.*, u.username, u.avatar AS author_avatar
                     FROM community_posts p LEFT JOIN users u ON p.user_id = u.id"""
            params = []
            if status and status != 'all':
                sql += " WHERE p.status = %s"
                params.append(status)
            sql += " ORDER BY p.created_at DESC LIMIT 300"
            cur.execute(sql, params)
            posts = [_serialize_admin_post(r) for r in cur.fetchall()]
        return jsonify({'posts': posts})
    finally:
        conn.close()


@admin_bp.route('/admin/api/posts/<int:post_id>', methods=['POST'])
def admin_edit_post(post_id):
    """Fully editable post data: content, counters, avatar, publish time, order, status."""
    guard = _require_admin()
    if guard: return guard
    data = request.get_json(force=True, silent=True) or {}
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, user_id FROM community_posts WHERE id = %s", (post_id,))
            row = cur.fetchone()
            if not row:
                return jsonify({'error': '帖子不存在'}), 404
            fields, params = [], []
            post_cols = {
                'title': str, 'content': str, 'dish_name': str, 'dish_type': str,
                'effect_text': str, 'status': str,
            }
            for col, cast in post_cols.items():
                if col in data:
                    fields.append(f"{col} = %s")
                    params.append(str(data[col]))
            if 'images' in data:
                imgs = data['images']
                if not isinstance(imgs, list):
                    imgs = [str(imgs)] if imgs else []
                fields.append("images = %s")
                params.append(json.dumps(imgs, ensure_ascii=False))
            for col in ('views', 'likes', 'comments_count', 'sort_order'):
                if col in data:
                    try:
                        fields.append(f"{col} = %s")
                        params.append(max(0, int(data[col])))
                    except (TypeError, ValueError):
                        return jsonify({'error': f'{col} 必须为整数'}), 400
            if 'created_at' in data and str(data['created_at']).strip():
                try:
                    dt = datetime.strptime(str(data['created_at']).strip(), '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    try:
                        dt = datetime.strptime(str(data['created_at']).strip(), '%Y-%m-%d')
                    except ValueError:
                        return jsonify({'error': '发布时间格式应为 2026-01-01 12:00:00'}), 400
                fields.append("created_at = %s")
                params.append(dt.strftime('%Y-%m-%d %H:%M:%S'))
            # author avatar editing (writes through to the user record, NOT the post table)
            if 'author_avatar' in data:
                av = str(data['author_avatar']).strip()
                if av.startswith('/static/uploads/'):
                    av = av.split('/static/uploads/')[1]
                cur.execute("UPDATE users SET avatar = %s WHERE id = %s", (av, row['user_id']))
            # comments_count edits must stay consistent-ish: allow direct override (admin has full control)
            if not fields:
                return jsonify({'error': '没有可更新字段'}), 400
            params.append(post_id)
            cur.execute(f"UPDATE community_posts SET {', '.join(fields)} WHERE id = %s", params)
            conn.commit()
        return jsonify({'success': True})
    finally:
        conn.close()


@admin_bp.route('/admin/api/posts/<int:post_id>', methods=['DELETE'])
def admin_delete_post(post_id):
    guard = _require_admin()
    if guard: return guard
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM community_posts WHERE id = %s", (post_id,))
            conn.commit()
        return jsonify({'success': True})
    finally:
        conn.close()


# ---------- Comments ----------
@admin_bp.route('/admin/api/comments', methods=['GET'])
def admin_comments():
    guard = _require_admin()
    if guard: return guard
    post_id = request.args.get('post_id')
    conn = get_db()
    try:
        with conn.cursor() as cur:
            sql = """SELECT c.*, u.username, u.avatar AS author_avatar
                     FROM post_comments c LEFT JOIN users u ON c.user_id = u.id"""
            params = []
            if post_id:
                sql += " WHERE c.post_id = %s"
                params.append(post_id)
            sql += " ORDER BY c.created_at DESC LIMIT 300"
            cur.execute(sql, params)
            comments = [{
                'id': r['id'], 'post_id': r['post_id'], 'user_id': r['user_id'],
                'username': r.get('username') or '', 'avatar': _avatar_url(r.get('author_avatar')),
                'content': r['content'], 'created_at': str(r['created_at']),
            } for r in cur.fetchall()]
        return jsonify({'comments': comments})
    finally:
        conn.close()


@admin_bp.route('/admin/api/comments', methods=['POST'])
def admin_add_comment():
    guard = _require_admin()
    if guard:
        return guard
    data = request.get_json(force=True, silent=True) or {}
    post_id = int(data.get('post_id') or 0)
    user_id = int(data.get('user_id') or 0)
    content = (data.get('content') or '').strip()[:500]
    if not post_id or not user_id or not content:
        return jsonify({'error': '参数不完整'}), 400
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO post_comments (post_id, user_id, content) VALUES (%s,%s,%s)", (post_id, user_id, content))
            cur.execute("UPDATE community_posts SET comments_count = (SELECT COUNT(*) FROM post_comments WHERE post_id=%s) WHERE id=%s", (post_id, post_id))
            conn.commit()
            return jsonify({'success': True})
    finally:
        conn.close()


@admin_bp.route('/admin/api/comments/<int:cid>', methods=['POST'])
def admin_edit_comment(cid):
    guard = _require_admin()
    if guard: return guard
    data = request.get_json(force=True, silent=True) or {}
    conn = get_db()
    try:
        with conn.cursor() as cur:
            if 'content' in data:
                cur.execute("UPDATE post_comments SET content = %s WHERE id = %s", (str(data['content'])[:500], cid))
            if 'created_at' in data and str(data['created_at']).strip():
                cur.execute("UPDATE post_comments SET created_at = %s WHERE id = %s",
                            (str(data['created_at']).strip(), cid))
            conn.commit()
        return jsonify({'success': True})
    finally:
        conn.close()


@admin_bp.route('/admin/api/comments/<int:cid>', methods=['DELETE'])
def admin_delete_comment(cid):
    guard = _require_admin()
    if guard: return guard
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT post_id FROM post_comments WHERE id = %s", (cid,))
            row = cur.fetchone()
            cur.execute("DELETE FROM post_comments WHERE id = %s", (cid,))
            if row:
                cur.execute("UPDATE community_posts SET comments_count = GREATEST(comments_count - 1, 0) WHERE id = %s",
                            (row['post_id'],))
            conn.commit()
        return jsonify({'success': True})
    finally:
        conn.close()


# ---------- All user data (舌诊记录 / 运动记录) ----------
@admin_bp.route('/admin/api/tongue_records', methods=['GET'])
def admin_tongue_records():
    guard = _require_admin()
    if guard: return guard
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT t.*, u.username FROM tongue_records t LEFT JOIN users u ON t.user_id = u.id
                ORDER BY t.created_at DESC LIMIT 200""")
            records = [{
                'id': r['id'], 'user_id': r['user_id'], 'username': r.get('username') or '',
                'image_path': '/static/' + str(r['image_path']) if r.get('image_path') else '',
                'constitution_type': r.get('constitution_type') or '',
                'created_at': str(r['created_at']),
            } for r in cur.fetchall()]
        return jsonify({'records': records})
    finally:
        conn.close()


@admin_bp.route('/admin/api/tongue_records/<int:rid>', methods=['DELETE'])
def admin_delete_tongue_record(rid):
    guard = _require_admin()
    if guard:
        return guard
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT image_path FROM tongue_records WHERE id=%s", (rid,))
            row = cur.fetchone()
            if not row:
                return jsonify({'error': '记录不存在'}), 404
            cur.execute("DELETE FROM tongue_records WHERE id=%s", (rid,))
        conn.commit()
        img = row.get('image_path')
        if img:
            try:
                p = os.path.join(current_app.root_path, 'static', str(img))
                if os.path.isfile(p):
                    os.remove(p)
            except Exception:
                pass
        return jsonify({'success': True})
    finally:
        conn.close()


# ---------- 数据总览手动覆盖 ----------
_STAT_KEYS = {'users', 'posts', 'pending_posts', 'comments', 'orders',
              'products', 'exercises', 'tongues', 'total_views', 'total_likes'}


def _ensure_override_table(cur):
    cur.execute("CREATE TABLE IF NOT EXISTS admin_stat_overrides ("
                "stat_key VARCHAR(32) PRIMARY KEY, value BIGINT NOT NULL DEFAULT 0)")


def _load_overrides(cur):
    cur.execute("SELECT stat_key, value FROM admin_stat_overrides")
    return {r['stat_key']: int(r['value']) for r in cur.fetchall()}


@admin_bp.route('/admin/api/stats/<key>', methods=['POST'])
def admin_set_stat(key):
    guard = _require_admin()
    if guard:
        return guard
    if key not in _STAT_KEYS:
        return jsonify({'error': '不支持的数据项'}), 400
    value = request.json.get('value')
    try:
        value = int(value)
    except (TypeError, ValueError):
        return jsonify({'error': '请输入整数'}), 400
    if value < 0:
        return jsonify({'error': '数值不能为负'}), 400
    conn = get_db()
    try:
        with conn.cursor() as cur:
            _ensure_override_table(cur)
            cur.execute("INSERT INTO admin_stat_overrides (stat_key, value) VALUES (%s, %s) "
                        "ON DUPLICATE KEY UPDATE value=VALUES(value)", (key, value))
        conn.commit()
        return jsonify({'success': True, 'key': key, 'value': value})
    finally:
        conn.close()


@admin_bp.route('/admin/api/stats/<key>', methods=['DELETE'])
def admin_reset_stat(key):
    guard = _require_admin()
    if guard:
        return guard
    if key not in _STAT_KEYS:
        return jsonify({'error': '不支持的数据项'}), 400
    conn = get_db()
    try:
        with conn.cursor() as cur:
            _ensure_override_table(cur)
            cur.execute("DELETE FROM admin_stat_overrides WHERE stat_key=%s", (key,))
        conn.commit()
        return jsonify({'success': True, 'key': key})
    finally:
        conn.close()


@admin_bp.route('/admin/api/exercises', methods=['GET'])
def admin_exercises():
    guard = _require_admin()
    if guard: return guard
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT e.*, u.username FROM exercise_log e LEFT JOIN users u ON e.user_id = u.id
                ORDER BY e.date DESC LIMIT 200""")
            records = [{
                'id': r['id'], 'user_id': r['user_id'], 'username': r.get('username') or '',
                'type': r['type'], 'name': r['name'],
                'duration_seconds': r['duration_seconds'], 'calories': float(r['calories'] or 0),
                'date': str(r['date']),
            } for r in cur.fetchall()]
        return jsonify({'records': records})
    finally:
        conn.close()
