"""
投资决策系统
基于HIBOR数据进行投资决策
"""

__version__ = '1.0.0'
__author__ = 'Sisyphus'

from .config import Config
from .collector.hibor_collector import HIBORCollector
from .storage.database import Database
from .analyzer.decision_engine import DecisionEngine
from .notifier.wechat_notifier import WeChatNotifier

__all__ = [
    'Config',
    'HIBORCollector',
    'Database',
    'DecisionEngine',
    'WeChatNotifier'
]
