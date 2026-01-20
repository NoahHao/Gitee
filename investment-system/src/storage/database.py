import sqlite3
from typing import List, Optional, Tuple
from datetime import datetime
import os


class Database:
    """数据库管理类"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_database()

    def _init_database(self):
        """初始化数据库表"""
        # 确保目录存在
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 创建HIBOR数据表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS hibor_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL UNIQUE,
                overnight_rate REAL,
                one_week_rate REAL,
                one_month_rate REAL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 创建索引
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_date ON hibor_data(date)
        ''')

        conn.commit()
        conn.close()

    def insert_hibor_data(self, date: str, overnight_rate: float,
                          one_week_rate: Optional[float] = None,
                          one_month_rate: Optional[float] = None) -> bool:
        """插入HIBOR数据"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT OR REPLACE INTO hibor_data
                (date, overnight_rate, one_week_rate, one_month_rate)
                VALUES (?, ?, ?, ?)
            ''', (date, overnight_rate, one_week_rate, one_month_rate))

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"插入数据失败: {e}")
            return False

    def get_latest_rate(self, rate_type: str = 'overnight_rate') -> Optional[float]:
        """获取最新的汇率"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(f'''
            SELECT {rate_type} FROM hibor_data
            WHERE {rate_type} IS NOT NULL
            ORDER BY date DESC
            LIMIT 1
        ''')

        result = cursor.fetchone()
        conn.close()

        if result and result[0] is not None:
            return float(result[0])
        return None

    def get_ma(self, rate_type: str = 'overnight_rate',
               days: int = 30) -> Optional[float]:
        """计算移动平均值"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(f'''
            SELECT AVG({rate_type}) FROM (
                SELECT {rate_type} FROM hibor_data
                WHERE {rate_type} IS NOT NULL
                ORDER BY date DESC
                LIMIT ?
            )
        ''', (days,))

        result = cursor.fetchone()
        conn.close()

        if result and result[0] is not None:
            return float(result[0])
        return None

    def get_recent_data(self, days: int = 30) -> List[Tuple]:
        """获取最近N天的数据"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT date, overnight_rate, one_week_rate, one_month_rate
            FROM hibor_data
            ORDER BY date DESC
            LIMIT ?
        ''', (days,))

        result = cursor.fetchall()
        conn.close()
        return result

    def get_data_count(self) -> int:
        """获取数据条数"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('SELECT COUNT(*) FROM hibor_data')
        result = cursor.fetchone()
        conn.close()

        return result[0] if result else 0
