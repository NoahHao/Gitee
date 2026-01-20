"""
配置管理模块
"""
import os
from typing import List
from pathlib import Path
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 项目根目录
BASE_DIR = Path(__file__).parent.parent.parent

# 数据目录
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 日志目录
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# 导出目录
EXPORT_DIR = DATA_DIR / "exports"
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

# 数据库配置
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR}/ai_orders.db")

# 日志配置
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# 更新调度配置
UPDATE_SCHEDULE = os.getenv("UPDATE_SCHEDULE", "0 6 * * 1")  # 默认每周一早上6点

# 企业微信通知配置
WECHAT_WEBHOOK_URL = os.getenv("WECHAT_WEBHOOK_URL", "")
WECHAT_ENABLED = os.getenv("WECHAT_ENABLED", "false").lower() == "true"

# 邮件通知配置
EMAIL_ENABLED = os.getenv("EMAIL_ENABLED", "false").lower() == "true"
EMAIL_CONFIG = {
    "host": os.getenv("EMAIL_SMTP_HOST", ""),
    "port": int(os.getenv("EMAIL_SMTP_PORT", "587")),
    "sender": os.getenv("EMAIL_SENDER", ""),
    "password": os.getenv("EMAIL_PASSWORD", ""),
    "receivers": os.getenv("EMAIL_RECEIVERS", "").split(",") if os.getenv("EMAIL_RECEIVERS") else []
}

# 数据收集配置
KEYWORDS = [k.strip() for k in os.getenv("KEYWORDS", "人工智能,AI").split(",")]
DATA_SOURCES = [s.strip() for s in os.getenv("DATA_SOURCES", "ccgp,guangdong,zhejiang").split(",")]

# 爬虫配置
USER_AGENT = os.getenv("USER_AGENT", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
REQUEST_DELAY = int(os.getenv("REQUEST_DELAY", "2"))
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))

# 分析配置
INDUSTRY_CATEGORIES = {
    "政府": ["政府", "政务", "公安", "检察院", "法院", "司法"],
    "教育": ["学校", "大学", "学院", "教育", "培训"],
    "医疗": ["医院", "医疗", "卫生", "疾控"],
    "金融": ["银行", "保险", "证券", "金融"],
    "企业": ["公司", "企业", "集团"],
    "交通": ["交通", "运输", "机场", "铁路"],
    "其他": []
}

# 报告配置
REPORT_TEMPLATE_DIR = BASE_DIR / "templates"
REPORT_TEMPLATE_DIR.mkdir(parents=True, exist_ok=True)
