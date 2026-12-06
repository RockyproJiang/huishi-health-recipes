import os
import json
from datetime import datetime
from flask import Blueprint, request, jsonify, session, current_app
from models.database import get_db, login_required

community_bp = Blueprint('community', __name__)

ALLOWED_IMG_EXT = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


def _allowed_img(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_IMG_EXT


def _avatar_url(avatar):
    """Return a usable avatar path or empty string (frontend shows fallback)."""
    if not avatar or avatar == 'default.png':
        return ''
    return '/static/uploads/' + avatar


def _author_join(cur):
    """Standard SELECT prefix joining post author info."""
    cur.execute("""
        SELECT p.*, u.username, u.avatar AS author_avatar, u.vip_level AS author_vip
        FROM community_posts p
        LEFT JOIN users u ON p.user_id = u.id
    """)


def _serialize_post(row, my_user_id=None, liked_set=None):
    images = []
    if row.get('images'):
        try:
            images = json.loads(row['images'])
        except Exception:
            images = []
    return {
        'id': row['id'],
        'user_id': row['user_id'],
        'username': row.get('username') or '美食家',
        'avatar': _avatar_url(row.get('author_avatar')),
        'author_vip': row.get('author_vip') or '普通会员',
        'title': row.get('title') or '',
        'content': row.get('content') or '',
        'images': images,
        'dish_name': row.get('dish_name') or '',
        'dish_type': row.get('dish_type') or '',
        'effect_text': row.get('effect_text') or '',
        'taste': row.get('taste') or '',
        'difficulty': row.get('difficulty') or '',
        'story': row.get('story') or '',
        'dislikes': row.get('dislikes') or 0,
        'status': row.get('status') or 'approved',
        'views': row.get('views') or 0,
        'likes': row.get('likes') or 0,
        'comments_count': row.get('comments_count') or 0,
        'sort_order': row.get('sort_order') or 0,
        'created_at': str(row.get('created_at') or ''),
        'liked': (liked_set is not None and row['id'] in liked_set),
        'is_mine': (my_user_id is not None and row['user_id'] == my_user_id),
    }


def _liked_post_ids(cur, user_id):
    if not user_id:
        return set()
    cur.execute("SELECT post_id FROM post_likes WHERE user_id = %s", (user_id,))
    return {r['post_id'] for r in cur.fetchall()}


@community_bp.route('/community/upload_image', methods=['POST'])
@login_required
def upload_post_image():
    """Upload one community post image, return its static URL."""
    file = request.files.get('image')
    if not file or not file.filename:
        return jsonify({'error': '未选择图片'}), 400
    if not _allowed_img(file.filename):
        return jsonify({'error': '仅支持 png/jpg/jpeg/gif/webp'}), 400
    user_id = session['user_id']
    upload_dir = os.path.join(current_app.root_path, 'static', 'uploads', 'community')
    os.makedirs(upload_dir, exist_ok=True)
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"post_{user_id}_{int(datetime.now().timestamp())}_{os.urandom(3).hex()}.{ext}"
    file.save(os.path.join(upload_dir, filename))
    return jsonify({'url': '/static/uploads/community/' + filename})


@community_bp.route('/community/posts', methods=['GET'])
def list_posts():
    """tab: recommend(default) | follow | mine | liked; q: search keyword."""
    my_user_id = session.get('user_id')
    tab = request.args.get('tab', 'recommend')
    q = (request.args.get('q') or '').strip()
    conn = get_db()
    try:
        with conn.cursor() as cur:
            sql = """
                SELECT p.*, u.username, u.avatar AS author_avatar, u.vip_level AS author_vip
                FROM community_posts p
                LEFT JOIN users u ON p.user_id = u.id
                WHERE p.status = 'approved'
            """
            params = []
            if tab == 'follow':
                if not my_user_id:
                    return jsonify({'posts': []})
                sql += " AND p.user_id IN (SELECT followee_id FROM user_follows WHERE follower_id = %s)"
                params.append(my_user_id)
            elif tab == 'mine':
                if not my_user_id:
                    return jsonify({'posts': []})
                sql += " AND p.user_id = %s"
                params.append(my_user_id)
            elif tab == 'liked':
                if not my_user_id:
                    return jsonify({'posts': []})
                sql += " AND p.id IN (SELECT post_id FROM post_likes WHERE user_id = %s)"
                params.append(my_user_id)
            if q:
                sql += " AND (p.title LIKE %s OR p.content LIKE %s OR p.dish_name LIKE %s OR u.username LIKE %s)"
                like = f"%{q}%"
                params.extend([like, like, like, like])
            # admin-defined sort order first, then hot then new
            sql += " ORDER BY p.sort_order DESC, (p.likes * 3 + p.views) DESC, p.created_at DESC LIMIT 60"
            cur.execute(sql, params)
            rows = cur.fetchall()
            liked = _liked_post_ids(cur, my_user_id)
            posts = [_serialize_post(r, my_user_id, liked) for r in rows]
            return jsonify({'posts': posts})
    finally:
        conn.close()


@community_bp.route('/community/posts', methods=['POST'])
@login_required
def create_post():
    data = request.get_json(force=True, silent=True) or {}
    title = (data.get('title') or '').strip()[:120]
    content = (data.get('content') or '').strip()
    images = data.get('images') or []
    if not isinstance(images, list):
        images = []
    images = [str(i) for i in images if str(i).startswith('/static/uploads/community/')][:9]
    dish_name = (data.get('dish_name') or '').strip()[:100]
    dish_type = (data.get('dish_type') or '').strip()[:30]
    effect_text = (data.get('effect_text') or '').strip()[:255]
    taste = (data.get('taste') or '').strip()[:60]
    difficulty = (data.get('difficulty') or '').strip()[:30]
    story = (data.get('story') or '').strip()[:2000]
    if not title and not content and not images:
        return jsonify({'error': '内容不能为空'}), 400

    user_id = session['user_id']
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO community_posts
                   (user_id, title, content, images, dish_name, dish_type, effect_text, taste, difficulty, story, status, created_at)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'approved',%s)""",
                (user_id, title, content, json.dumps(images, ensure_ascii=False),
                 dish_name, dish_type, effect_text, taste, difficulty, story, now)
            )
            conn.commit()
            pid = cur.lastrowid
        return jsonify({'success': True, 'post_id': pid})
    finally:
        conn.close()


@community_bp.route('/community/posts/<int:post_id>', methods=['GET'])
def get_post(post_id):
    my_user_id = session.get('user_id')
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT p.*, u.username, u.avatar AS author_avatar, u.vip_level AS author_vip
                   FROM community_posts p LEFT JOIN users u ON p.user_id = u.id
                   WHERE p.id = %s""", (post_id,))
            row = cur.fetchone()
            if not row:
                return jsonify({'error': '帖子不存在'}), 404
            # count views only for detail visits
            cur.execute("UPDATE community_posts SET views = views + 1 WHERE id = %s", (post_id,))
            conn.commit()
            row['views'] = (row['views'] or 0) + 1
            liked = _liked_post_ids(cur, my_user_id)
            cur.execute(
                """SELECT c.*, u.username, u.avatar AS author_avatar
                   FROM post_comments c LEFT JOIN users u ON c.user_id = u.id
                   WHERE c.post_id = %s ORDER BY c.created_at ASC""",
                (post_id,))
            comments = [{
                'id': c['id'],
                'user_id': c['user_id'],
                'username': c.get('username') or '美食家',
                'avatar': _avatar_url(c.get('author_avatar')),
                'content': c['content'],
                'created_at': str(c['created_at']),
            } for c in cur.fetchall()]
            # is the author followed by me?
            following = False
            if my_user_id and row['user_id'] != my_user_id:
                cur.execute("SELECT 1 FROM user_follows WHERE follower_id=%s AND followee_id=%s",
                            (my_user_id, row['user_id']))
                following = cur.fetchone() is not None
            post = _serialize_post(row, my_user_id, liked)
            post['following'] = following
            my_dislike = False
            if my_user_id:
                cur.execute('SELECT 1 FROM post_likes WHERE user_id=%s AND post_id=%s AND like_type=2', (my_user_id, post_id))
                my_dislike = cur.fetchone() is not None
            post['my_dislike'] = my_dislike
            return jsonify({'post': post, 'comments': comments})
    finally:
        conn.close()


@community_bp.route('/community/posts/<int:post_id>', methods=['DELETE'])
@login_required
def delete_post(post_id):
    user_id = session['user_id']
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT user_id FROM community_posts WHERE id = %s", (post_id,))
            row = cur.fetchone()
            if not row:
                return jsonify({'error': '帖子不存在'}), 404
            if row['user_id'] != user_id:
                return jsonify({'error': '只能删除自己的帖子'}), 403
            cur.execute("DELETE FROM community_posts WHERE id = %s", (post_id,))
            conn.commit()
        return jsonify({'success': True})
    finally:
        conn.close()


@community_bp.route('/community/posts/<int:post_id>/like', methods=['POST'])
@login_required
def toggle_like(post_id):
    user_id = session['user_id']
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM community_posts WHERE id = %s", (post_id,))
            if not cur.fetchone():
                return jsonify({'error': '帖子不存在'}), 404
            cur.execute("SELECT id FROM post_likes WHERE user_id=%s AND post_id=%s", (user_id, post_id))
            existing = cur.fetchone()
            if existing:
                cur.execute("DELETE FROM post_likes WHERE id = %s", (existing['id'],))
                cur.execute("UPDATE community_posts SET likes = GREATEST(likes - 1, 0) WHERE id = %s", (post_id,))
                conn.commit()
                cur.execute("SELECT likes FROM community_posts WHERE id=%s", (post_id,))
                return jsonify({'success': True, 'liked': False, 'likes': cur.fetchone()['likes']})
            cur.execute("INSERT INTO post_likes (user_id, post_id) VALUES (%s, %s)", (user_id, post_id))
            cur.execute("UPDATE community_posts SET likes = likes + 1 WHERE id = %s", (post_id,))
            conn.commit()
            cur.execute("SELECT likes FROM community_posts WHERE id=%s", (post_id,))
            return jsonify({'success': True, 'liked': True, 'likes': cur.fetchone()['likes']})
    finally:
        conn.close()


@community_bp.route('/community/posts/<int:post_id>/dislike', methods=['POST'])
@login_required
def toggle_dislike(post_id):
    user_id = session['user_id']
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM community_posts WHERE id = %s", (post_id,))
            if not cur.fetchone():
                return jsonify({'error': '帖子不存在'}), 404
            cur.execute("SELECT id, like_type FROM post_likes WHERE user_id=%s AND post_id=%s", (user_id, post_id))
            existing = cur.fetchone()
            if existing and existing['like_type'] == 2:
                cur.execute("DELETE FROM post_likes WHERE id = %s", (existing['id'],))
                cur.execute("UPDATE community_posts SET dislikes = GREATEST(dislikes - 1, 0) WHERE id = %s", (post_id,))
                conn.commit()
                cur.execute("SELECT dislikes FROM community_posts WHERE id=%s", (post_id,))
                return jsonify({'success': True, 'disliked': False, 'dislikes': cur.fetchone()['dislikes']})
            if existing:
                # 之前点过赞：转为点踩
                cur.execute("UPDATE post_likes SET like_type = 2 WHERE id = %s", (existing['id'],))
                cur.execute("UPDATE community_posts SET likes = GREATEST(likes - 1, 0), dislikes = dislikes + 1 WHERE id = %s", (post_id,))
            else:
                cur.execute("INSERT INTO post_likes (user_id, post_id, like_type) VALUES (%s, %s, 2)", (user_id, post_id))
                cur.execute("UPDATE community_posts SET dislikes = dislikes + 1 WHERE id = %s", (post_id,))
            conn.commit()
            cur.execute("SELECT likes, dislikes FROM community_posts WHERE id=%s", (post_id,))
            r = cur.fetchone()
            return jsonify({'success': True, 'disliked': True, 'dislikes': r['dislikes'], 'likes': r['likes']})
    finally:
        conn.close()


@community_bp.route('/community/posts/<int:post_id>/comments', methods=['POST'])
@login_required
def add_comment(post_id):
    data = request.get_json(force=True, silent=True) or {}
    content = (data.get('content') or '').strip()[:500]
    if not content:
        return jsonify({'error': '评论内容不能为空'}), 400
    user_id = session['user_id']
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM community_posts WHERE id = %s", (post_id,))
            if not cur.fetchone():
                return jsonify({'error': '帖子不存在'}), 404
            cur.execute(
                "INSERT INTO post_comments (post_id, user_id, content, created_at) VALUES (%s,%s,%s,%s)",
                (post_id, user_id, content, now))
            cur.execute("UPDATE community_posts SET comments_count = comments_count + 1 WHERE id = %s", (post_id,))
            conn.commit()
            cid = cur.lastrowid
            cur.execute("SELECT username, avatar FROM users WHERE id = %s", (user_id,))
            u = cur.fetchone()
            cur.execute("SELECT comments_count FROM community_posts WHERE id=%s", (post_id,))
            count = cur.fetchone()['comments_count']
        return jsonify({'success': True, 'comment': {
            'id': cid, 'user_id': user_id,
            'username': u['username'] if u else '美食家',
            'avatar': _avatar_url(u['avatar'] if u else ''),
            'content': content, 'created_at': now,
        }, 'comments_count': count})
    finally:
        conn.close()


@community_bp.route('/community/users/<int:target_id>/follow', methods=['POST'])
@login_required
def toggle_follow(target_id):
    user_id = session['user_id']
    if target_id == user_id:
        return jsonify({'error': '不能关注自己'}), 400
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM users WHERE id = %s", (target_id,))
            if not cur.fetchone():
                return jsonify({'error': '用户不存在'}), 404
            cur.execute("SELECT id FROM user_follows WHERE follower_id=%s AND followee_id=%s", (user_id, target_id))
            existing = cur.fetchone()
            if existing:
                cur.execute("DELETE FROM user_follows WHERE id = %s", (existing['id'],))
                conn.commit()
                return jsonify({'success': True, 'following': False})
            cur.execute("INSERT INTO user_follows (follower_id, followee_id) VALUES (%s, %s)", (user_id, target_id))
            conn.commit()
            return jsonify({'success': True, 'following': True})
    finally:
        conn.close()


@community_bp.route('/community/my_social', methods=['GET'])
@login_required
def my_social():
    """Stats + lists for 我的页面 social area."""
    user_id = session['user_id']
    conn = get_db()
    try:
        with conn.cursor() as cur:
            out = {}
            cur.execute("SELECT COUNT(*) AS c FROM user_follows WHERE follower_id=%s", (user_id,))
            out['following_count'] = cur.fetchone()['c']
            cur.execute("SELECT COUNT(*) AS c FROM user_follows WHERE followee_id=%s", (user_id,))
            out['follower_count'] = cur.fetchone()['c']
            cur.execute("SELECT COUNT(*) AS c FROM post_likes WHERE user_id=%s", (user_id,))
            out['liked_count'] = cur.fetchone()['c']
            cur.execute("SELECT COUNT(*) AS c FROM community_posts WHERE user_id=%s", (user_id,))
            out['post_count'] = cur.fetchone()['c']

            # my liked posts
            cur.execute("""
                SELECT p.*, u.username, u.avatar AS author_avatar, u.vip_level AS author_vip
                FROM community_posts p LEFT JOIN users u ON p.user_id = u.id
                WHERE p.status='approved' AND p.id IN (SELECT post_id FROM post_likes WHERE user_id=%s)
                ORDER BY p.created_at DESC LIMIT 30""", (user_id,))
            out['liked_posts'] = [_serialize_post(r, user_id, None) for r in cur.fetchall()]

            # my published posts
            cur.execute("""
                SELECT p.*, u.username, u.avatar AS author_avatar, u.vip_level AS author_vip
                FROM community_posts p LEFT JOIN users u ON p.user_id = u.id
                WHERE p.user_id=%s ORDER BY p.created_at DESC LIMIT 30""", (user_id,))
            out['my_posts'] = [_serialize_post(r, user_id, None) for r in cur.fetchall()]

            # following / follower user lists
            cur.execute("""
                SELECT u.id, u.username, u.avatar, u.vip_level, f.created_at AS followed_at
                FROM user_follows f JOIN users u ON f.followee_id = u.id
                WHERE f.follower_id=%s ORDER BY f.created_at DESC LIMIT 50""", (user_id,))
            out['following_users'] = [{
                'id': r['id'], 'username': r['username'], 'vip_level': r['vip_level'] or '普通会员',
                'avatar': _avatar_url(r['avatar'])} for r in cur.fetchall()]
            cur.execute("""
                SELECT u.id, u.username, u.avatar, u.vip_level, f.created_at AS followed_at
                FROM user_follows f JOIN users u ON f.follower_id = u.id
                WHERE f.followee_id=%s ORDER BY f.created_at DESC LIMIT 50""", (user_id,))
            out['follower_users'] = [{
                'id': r['id'], 'username': r['username'], 'vip_level': r['vip_level'] or '普通会员',
                'avatar': _avatar_url(r['avatar'])} for r in cur.fetchall()]
        return jsonify(out)
    finally:
        conn.close()
