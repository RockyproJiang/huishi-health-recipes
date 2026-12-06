import pymysql
import pymysql.cursors
from app_config import DB_CONFIG, DB_NAME
from functools import wraps
from flask import session, jsonify
from dbutils.pooled_db import PooledDB

# ---- Connection pool ----
_pool = None

def _get_pool():
    global _pool
    if _pool is None:
        _pool = PooledDB(
            creator=pymysql,
            maxconnections=20,
            mincached=2,
            maxcached=10,
            blocking=True,
            maxusage=None,
            setsession=[],
            ping=0,
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port'],
            user=DB_CONFIG['user'],
            passwd=DB_CONFIG['passwd'],
            charset=DB_CONFIG['charset'],
            db=DB_NAME,
            cursorclass=pymysql.cursors.DictCursor,
        )
    return _pool

def get_db():
    return _get_pool().connection()

# ---- Schema initialization ----
def init_db():
    try:
        # Connect without DB name first to create database
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute(
            f'CREATE DATABASE IF NOT EXISTS {DB_NAME} '
            'CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci'
        )
        conn.select_db(DB_NAME)

        # ================================================================
        # Each CREATE TABLE appears EXACTLY ONCE below.
        # ================================================================

        # 1. users
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(50) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                avatar VARCHAR(255) DEFAULT 'default.png',
                points INT DEFAULT 0,
                vip_level VARCHAR(20) DEFAULT '普通会员',
                membership_expires_at DATE DEFAULT NULL,
                membership_plan VARCHAR(30) DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 2. health_profile
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS health_profile (
                user_id INT PRIMARY KEY,
                height DECIMAL(5,2) DEFAULT NULL,
                weight DECIMAL(5,2) DEFAULT NULL,
                age INT DEFAULT NULL,
                gender VARCHAR(10) DEFAULT '',
                plan_tag VARCHAR(50) DEFAULT '',
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 3. medical_history
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS medical_history (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                disease VARCHAR(50) NOT NULL,
                detail VARCHAR(255) DEFAULT '',
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 4. user_preferences
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_preferences (
                user_id INT PRIMARY KEY,
                taste_preference VARCHAR(100) DEFAULT '',
                food_restrictions TEXT,
                food_allergies TEXT,
                other_notes TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 5. health_goals
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS health_goals (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                goal VARCHAR(100) NOT NULL,
                status VARCHAR(20) DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 6. lifestyle_info
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS lifestyle_info (
                user_id INT PRIMARY KEY,
                sleep_schedule VARCHAR(100) DEFAULT '',
                exercise_frequency VARCHAR(100) DEFAULT '',
                alcohol_consumption VARCHAR(100) DEFAULT '',
                smoking VARCHAR(50) DEFAULT '',
                occupation VARCHAR(100) DEFAULT '',
                stress_level VARCHAR(50) DEFAULT '',
                daily_water_target INT DEFAULT 0,
                other_habits TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 7. tongue_records
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tongue_records (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                image_path VARCHAR(500) DEFAULT '',
                source VARCHAR(20) DEFAULT 'camera',
                analysis_result TEXT,
                constitution_type VARCHAR(100) DEFAULT '',
                constitution_details TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 8. user_metadata
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_metadata (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                meta_key VARCHAR(100) NOT NULL,
                meta_value TEXT,
                source VARCHAR(50) DEFAULT 'ai',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                UNIQUE KEY unique_meta (user_id, meta_key),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 9. daily_meals
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_meals (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                date DATE NOT NULL,
                meal_type VARCHAR(20) NOT NULL,
                food_name VARCHAR(100) DEFAULT '',
                calories INT DEFAULT 0,
                price DECIMAL(5,2) DEFAULT 0,
                protein DECIMAL(5,1) DEFAULT 0,
                carbs DECIMAL(5,1) DEFAULT 0,
                INDEX idx_user_date (user_id, date),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 10. checkin_log
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS checkin_log (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                date DATE NOT NULL,
                type VARCHAR(20) NOT NULL,
                detail VARCHAR(100) DEFAULT '',
                points_added INT DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_user_date_type (user_id, date, type),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 11. points_log
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS points_log (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                change_amount INT DEFAULT 0,
                reason VARCHAR(100) DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 12. orders
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                item_name VARCHAR(100) NOT NULL,
                points_cost INT DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 13. exercise_log
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS exercise_log (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                type VARCHAR(20) DEFAULT '',
                name VARCHAR(100) DEFAULT '',
                duration_seconds INT DEFAULT 0,
                calories DECIMAL(8,2) DEFAULT 0,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 14. conversations
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                title VARCHAR(100) DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 15. conversation_history
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversation_history (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                conversation_id INT DEFAULT NULL,
                role VARCHAR(10) NOT NULL,
                content TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_user_conv (user_id, conversation_id),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 16. favorites
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS favorites (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                item_type VARCHAR(20) NOT NULL,
                item_name VARCHAR(100) NOT NULL,
                item_data TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE KEY unique_fav (user_id, item_type, item_name),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 17. community_posts (社区帖子)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS community_posts (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                title VARCHAR(120) DEFAULT '',
                content TEXT,
                images TEXT,
                dish_name VARCHAR(100) DEFAULT '',
                dish_type VARCHAR(30) DEFAULT '',
                effect_text VARCHAR(255) DEFAULT '',
                status VARCHAR(20) DEFAULT 'approved',
                views INT DEFAULT 0,
                likes INT DEFAULT 0,
                comments_count INT DEFAULT 0,
                sort_order INT DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_post_status (status, sort_order),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 18. post_comments (帖子评论)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS post_comments (
                id INT AUTO_INCREMENT PRIMARY KEY,
                post_id INT NOT NULL,
                user_id INT NOT NULL,
                content VARCHAR(500) NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                INDEX idx_comment_post (post_id),
                FOREIGN KEY (post_id) REFERENCES community_posts(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 19. post_likes (帖子点赞)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS post_likes (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                post_id INT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE KEY uniq_like (user_id, post_id),
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (post_id) REFERENCES community_posts(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 20. user_follows (用户关注)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_follows (
                id INT AUTO_INCREMENT PRIMARY KEY,
                follower_id INT NOT NULL,
                followee_id INT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE KEY uniq_follow (follower_id, followee_id),
                FOREIGN KEY (follower_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (followee_id) REFERENCES users(id) ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # 21. shop_products (自有商品)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS shop_products (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                icon VARCHAR(20) DEFAULT '🎁',
                description VARCHAR(255) DEFAULT '',
                price DECIMAL(8,2) DEFAULT 0,
                points_cost INT DEFAULT 0,
                category VARCHAR(30) DEFAULT '养生产品',
                image VARCHAR(255) DEFAULT '',
                active TINYINT DEFAULT 1,
                stock INT DEFAULT 99,
                sort_order INT DEFAULT 0
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        ''')

        # ---- Seed default shop products (自有养生产品渠道) ----
        cursor.execute('SELECT COUNT(*) FROM shop_products')
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                'INSERT INTO shop_products (name, icon, description, price, points_cost, category, sort_order) VALUES (%s,%s,%s,%s,%s,%s,%s)',
                [
                    ('月卡会员', '🏅', '解锁AI营养师无限次咨询，专属饮食方案每日更新', 29.9, 10, '会员', 1),
                    ('半年会员', '👑', '半年尊享权益：AI舌诊不限次、营养师1对1方案', 149.0, 50, '会员', 2),
                    ('健身房次卡', '🏋️', '合作健身房单次体验券，全国通用', 49.0, 20, '运动', 3),
                    ('健身房月卡', '🎫', '合作健身房整月畅练卡，含体测与团课', 199.0, 100, '运动', 4),
                ]
            )

        # ---- Migrate: community post extra fields ----
        try:
            cursor.execute("ALTER TABLE community_posts ADD COLUMN taste VARCHAR(60) DEFAULT ''")
        except Exception:
            pass
        try:
            cursor.execute("ALTER TABLE community_posts ADD COLUMN difficulty VARCHAR(30) DEFAULT ''")
        except Exception:
            pass
        try:
            cursor.execute("ALTER TABLE community_posts ADD COLUMN story TEXT")
        except Exception:
            pass
        try:
            cursor.execute("ALTER TABLE community_posts ADD COLUMN dislikes INT DEFAULT 0")
        except Exception:
            pass
        try:
            cursor.execute("ALTER TABLE post_likes ADD COLUMN like_type TINYINT DEFAULT 1")
        except Exception:
            pass

        # ---- Migrate: add vip_level column to users if missing ----
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN vip_level VARCHAR(20) DEFAULT '普通会员'")
        except Exception:
            pass  # column already exists

        # ---- Migrate: add membership columns to users if missing (existing DBs) ----
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN membership_expires_at DATE")
        except pymysql.err.OperationalError:
            pass  # column already exists
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN membership_plan VARCHAR(30) DEFAULT ''")
        except pymysql.err.OperationalError:
            pass  # column already exists

        conn.commit()
        cursor.close()
        conn.close()
        print('Database init OK')
    except Exception as e:
        print('Database init FAILED:', e)
        raise


# ---- Auth decorator ----
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Please login first'}), 401
        return f(*args, **kwargs)
    return decorated
