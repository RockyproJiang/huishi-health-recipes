import os
import sys
import uuid
from flask import Flask, send_from_directory, jsonify, request, session, g
from flask_cors import CORS

# Force UTF-8 output to prevent terminal garbled text on Windows
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if sys.stderr.encoding != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

from app_config import SECRET_KEY, TONGUE_APPCODE, IMGBB_API_KEY, FREEIMAGE_API_KEY
from models.database import init_db, get_db
from routes import register_blueprints

def create_app():
    # static_folder=None：由下面的 serve_static 接管，以支持旧 .png/.jpg
    # 路径自动回退到压缩后的同名 .webp 文件
    app = Flask(__name__, static_folder=None)

    # ---- CORS with explicit origins ----
    cors_origins = os.environ.get('CORS_ORIGINS', 'http://localhost:5001')
    app.config['CORS_ORIGINS'] = [o.strip() for o in cors_origins.split(',') if o.strip()]
    CORS(app, origins=app.config['CORS_ORIGINS'], supports_credentials=True)

    # ---- Secret key ----
    app.secret_key = SECRET_KEY

    # ---- Session security ----
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['PERMANENT_SESSION_LIFETIME'] = 60 * 60 * 24  # 24 hours
    # Enable in production: app.config['SESSION_COOKIE_SECURE'] = True

    # ---- Remove server fingerprint ----
    @app.after_request
    def _secure_headers(response):
        response.headers.pop('X-Powered-By', None)
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        return response

    # ---- Global JSON error handler ----
    @app.errorhandler(400)
    def bad_request(e):
        return jsonify({'error': 'Bad request', 'detail': str(e)}), 400

    @app.errorhandler(401)
    def unauthorized(e):
        return jsonify({'error': 'Unauthorized'}), 401

    @app.errorhandler(403)
    def forbidden(e):
        return jsonify({'error': 'Forbidden'}), 403

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({'error': 'Not found'}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({'error': 'Method not allowed'}), 405

    @app.errorhandler(413)
    def too_large(e):
        return jsonify({'error': 'File too large'}), 413

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({'error': 'Internal server error'}), 500

    # ---- CSRF protection (simple token-based) ----
    @app.before_request
    def _csrf_protect():
        if request.method not in ('GET', 'HEAD', 'OPTIONS'):
            csrf_token = request.headers.get('X-CSRF-Token')
            if not csrf_token:
                token = session.get('csrf_token')
                if not token:
                    token = uuid.uuid4().hex
                    session['csrf_token'] = token
                g.csrf_token = token
            else:
                stored = session.get('csrf_token')
                if not stored or csrf_token != stored:
                    return jsonify({'error': 'CSRF token invalid'}), 403

    @app.route('/csrf_token')
    def csrf_token():
        token = session.get('csrf_token')
        if not token:
            token = uuid.uuid4().hex
            session['csrf_token'] = token
        return jsonify({'csrf_token': token})

    # ---- Init DB and routes ----
    init_db()
    register_blueprints(app)

    # ---- Routes ----
    @app.route('/')
    def index():
        # 用绝对路径：gunicorn / systemd 下当前工作目录不一定是项目根目录
        return send_from_directory(os.path.join(app.root_path, 'templates'), 'index.html')

    @app.route('/static/<path:filename>')
    def serve_static(filename):
        static_root = os.path.join(app.root_path, 'static')
        abs_path = os.path.join(static_root, filename)
        # 图片已统一压缩为 WebP，模板里写死的 .png/.jpg 路径自动回退到同名 .webp
        if not os.path.exists(abs_path):
            stem, ext = os.path.splitext(abs_path)
            if ext.lower() in ('.png', '.jpg', '.jpeg'):
                for cand_ext in ('.webp', '.WEBP'):
                    if os.path.exists(stem + cand_ext):
                        abs_path = stem + cand_ext
                        filename = os.path.splitext(filename)[0] + cand_ext
                        break
        response = send_from_directory(static_root, filename, max_age=604800)
        response.headers['Cache-Control'] = 'public, max-age=604800'
        return response

    @app.route('/db_check')
    def db_check():
        result = {'mysql': 'ok', 'database': '', 'tables': []}
        try:
            conn = get_db()
            with conn.cursor() as cur:
                cur.execute('SHOW TABLES')
                rows = cur.fetchall()
                result['tables'] = [list(row.values())[0] for row in rows]
                result['database'] = conn.db.decode() if isinstance(conn.db, bytes) else str(conn.db)
            conn.close()
        except Exception as e:
            result['mysql'] = str(e)
        return jsonify(result)

    return app

if __name__ == '__main__':
    app = create_app()
    port = int(os.environ.get('APP_PORT', 5001))
    debug = os.environ.get('APP_DEBUG', 'true').lower() == 'true'
    app.run(debug=debug, host='0.0.0.0', port=port)
