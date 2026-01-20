import yaml
import os
from typing import Dict, Any, Optional


class Config:
    """配置管理类"""

    _instance = None
    _config: Optional[Dict[str, Any]] = None

    def __new__(cls, config_path: Optional[str] = None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, config_path: Optional[str] = None):
        if self._config is None:
            self._load_config(config_path)

    def _load_config(self, config_path: Optional[str] = None):
        """加载配置文件"""
        if config_path is None:
            # 默认配置文件路径
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                'config',
                'config.yaml'
            )

        with open(config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置项"""
        keys = key.split('.')
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    @property
    def wechat_sendkey(self) -> str:
        return self.get('wechat.serverchan.sendkey', '')

    @property
    def database_path(self) -> str:
        path = self.get('database.path', './data/investment.db')
        # 转换为绝对路径
        if not os.path.isabs(path):
            # 移除相对路径中的 ./ 前缀
            path = path.lstrip('./\\')
            path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                path
            )
        return path

    @property
    def hibor_source(self) -> str:
        return self.get('hibor.source', 'hkma')

    @property
    def ma_window(self) -> int:
        return self.get('strategy.ma_window', 30)

    @property
    def strategy_condition(self) -> str:
        return self.get('strategy.condition', 'greater_than')

    @property
    def scheduler_enabled(self) -> bool:
        return self.get('scheduler.enabled', False)

    @property
    def scheduler_task_name(self) -> str:
        return self.get('scheduler.task_name', 'ScheduledTask')

    @property
    def scheduler_daily_hour(self) -> int:
        return self.get('scheduler.daily.hour', 9)

    @property
    def scheduler_daily_minute(self) -> int:
        return self.get('scheduler.daily.minute', 30)

    @property
    def scheduler_interval_enabled(self) -> bool:
        return self.get('scheduler.interval.enabled', False)

    @property
    def scheduler_interval_minutes(self) -> int:
        return self.get('scheduler.interval.minutes', 5)

    @property
    def scheduler_non_blocking(self) -> bool:
        return self.get('scheduler.non_blocking', True)
