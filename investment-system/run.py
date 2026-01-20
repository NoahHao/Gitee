#!/usr/bin/env python3
"""
投资决策系统 - 一键运行脚本
"""

import sys
import os

# 设置UTF-8编码输出（Windows）
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from config import Config
from collector.hibor_collector import HIBORCollector
from storage.database import Database
from analyzer.decision_engine import DecisionEngine
from notifier.wechat_notifier import WeChatNotifier


def run_system():
    """运行系统"""
    print("=" * 60)
    print("投资决策系统")
    print("=" * 60)

    # 初始化组件
    config = Config()
    collector = HIBORCollector(source=config.hibor_source)
    database = Database(config.database_path)
    decision_engine = DecisionEngine(
        ma_window=config.ma_window,
        condition=config.strategy_condition
    )
    notifier = WeChatNotifier(config.wechat_sendkey)

    # 执行分析
    print("\n1. 获取HIBOR数据...")
    current_data = collector.fetch_hibor_data()
    print(f"   获取到数据: {current_data}")

    print("\n2. 存储数据...")
    database.insert_hibor_data(
        date=current_data['date'],
        overnight_rate=current_data['overnight_rate'],
        one_week_rate=current_data['one_week_rate'],
        one_month_rate=current_data['one_month_rate']
    )

    print("\n3. 计算移动平均值...")
    current_value = current_data['overnight_rate']
    ma_value = database.get_ma(rate_type='overnight_rate', days=config.ma_window)
    print(f"   当前值: {current_value:.4f}%")
    print(f"   {config.ma_window}日均值: {ma_value:.4f}%")

    print("\n4. 生成决策...")
    decision = decision_engine.analyze(current_value, ma_value)
    print(f"   信号: {decision['signal'].upper()}")
    print(f"   建议: {decision['recommendation']}")

    print("\n5. 发送通知...")
    notifier.send_investment_signal(decision)

    print("\n" + "=" * 60)
    print("完成！")
    print("=" * 60)


if __name__ == '__main__':
    run_system()
