# database.py
import sqlite3
import hashlib

class Database:
    def __init__(self, db_name='tehran_tracking.db'):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.create_tables()
    
    def create_tables(self):
        cursor = self.conn.cursor()
        
        # جدول کاربران
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # جدول موقعیت‌ها
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS locations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                region TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # جدول مناطق خاص
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS special_regions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                region_name TEXT NOT NULL,
                min_lat REAL NOT NULL,
                max_lat REAL NOT NULL,
                min_lon REAL NOT NULL,
                max_lon REAL NOT NULL,
                description TEXT
            )
        ''')
        
        self.conn.commit()
    
    def init_default_data(self):
        cursor = self.conn.cursor()
        
        # ایجاد کاربر پیش‌فرض
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            password_hash = hashlib.sha256("admin123".encode()).hexdigest()
            cursor.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                ("admin", password_hash)
            )
        
        # ایجاد مناطق خاص پیش‌فرض
        cursor.execute("SELECT COUNT(*) FROM special_regions")
        if cursor.fetchone()[0] == 0:
            regions = [
                ("منطقه 14", 35.65, 35.68, 51.38, 51.42, "منطقه ۱۴ شهرداری تهران"),
                ("منطقه 1", 35.74, 35.80, 51.38, 51.45, "منطقه ۱ شهرداری تهران"),
                ("منطقه 6", 35.70, 35.72, 51.38, 51.42, "منطقه ۶ شهرداری تهران"),
            ]
            
            for region in regions:
                cursor.execute(
                    "INSERT INTO special_regions (region_name, min_lat, max_lat, min_lon, max_lon, description) VALUES (?, ?, ?, ?, ?, ?)",
                    region
                )
        
        self.conn.commit()
    
    def authenticate_user(self, username, password):
        cursor = self.conn.cursor()
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        cursor.execute(
            "SELECT id, username FROM users WHERE username = ? AND password_hash = ?",
            (username, password_hash)
        )
        
        user = cursor.fetchone()
        if user:
            return True, {"id": user[0], "username": user[1]}
        return False, "نام کاربری یا رمز عبور اشتباه است"
    
    def register_user(self, username, password):
        try:
            cursor = self.conn.cursor()
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            
            cursor.execute(
                "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                (username, password_hash)
            )
            self.conn.commit()
            return True, "کاربر با موفقیت ثبت شد"
        except sqlite3.IntegrityError:
            return False, "نام کاربری تکراری است"
    
    def get_special_regions(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM special_regions")
        return cursor.fetchall()
    
    def check_region(self, lat, lon):
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT region_name, description FROM special_regions WHERE ? BETWEEN min_lat AND max_lat AND ? BETWEEN min_lon AND max_lon",
            (lat, lon)
        )
        return cursor.fetchone()
    
    def log_location(self, user_id, lat, lon, region=None):
        cursor = self.conn.cursor()
        cursor.execute(
            "INSERT INTO locations (user_id, latitude, longitude, region) VALUES (?, ?, ?, ?)",
            (user_id, lat, lon, region)
        )
        self.conn.commit()
        return cursor.lastrowid
    
    def get_location_history(self, user_id=None):
        cursor = self.conn.cursor()
        if user_id:
            cursor.execute(
                "SELECT l.id, l.latitude, l.longitude, l.region, l.timestamp FROM locations l WHERE l.user_id = ? ORDER BY l.timestamp DESC",
                (user_id,)
            )
        else:
            cursor.execute(
                "SELECT l.id, l.latitude, l.longitude, l.region, l.timestamp FROM locations l ORDER BY l.timestamp DESC LIMIT 100"
            )
        return cursor.fetchall()
    
    def get_location_count(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM locations")
        return cursor.fetchone()[0]
    
    def close(self):
        self.conn.close()