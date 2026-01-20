#!/usr/bin/env python3
"""
投资决策系统 - 最终验证脚本
"""

import sys
import os

# 设置UTF-8编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from config import Config
from collector.hibor_collector import HIBORCollector
from storage.database import Database
from analyzer.decision_engine import DecisionEngine
from notifier.wechat_notifier import WeChatNotifier


def verify_system():
    """验证系统功能"""

    print("=" * 70)
    print("投资决策系统 - 最终验证")
    print("=" * 70)

    # 1. 验证配置
    print("\n[1/5] 验证配置模块...")
    try:
        config = Config()
        assert config.ma_window == 30
        assert config.hibor_source == 'hkma'
        assert config.database_path.endswith('data/investment.db')
        print("       ✓ 配置模块正常")
    except Exception as e:
        print(f"       ✗ 配置模块异常: {e}")
        return False

    # 2. 验证数据收集
    print("\n[2/5] 验证数据收集模块...")
    try:
        collector = HIBORCollector()
        data = collector.fetch_hibor_data()
        assert data is not None
        assert 'overnight_rate' in data
        assert 'date' in data
        print(f"       ✓ 数据收集正常")
    except Exception as e:
        print(f"       ✗ 数据收集异常: {e}")
        return False

    # 3. 验证数据库
    print("\n[3/5] 验证数据库模块...")
    try:
        db = Database(config.database_path)
        # 测试写入
        db.insert_hibor_data(
            date="2026-01-20",
            overnight_rate=2.5,
            one_week_rate=2.6,
            one_month_rate=2.7
        )
        # 测试读取
        latest = db.get_latest_rate()
        assert latest is not None
        # 测试MA计算
        ma = db.get_ma(days=30)
        assert ma is not None
        print("       ✓ 数据库正常")
    except Exception as e:
        print(f"       ✗ 数据库异常: {e}")
        return False

    # 4. 验证分析决策
    print("\n[4/5] 验证分析决策模块...")
    try:
        engine = DecisionEngine(ma_window=30, condition='greater_than')

        # 测试买入信号
        decision = engine.analyze(3.5, 3.0)
        assert decision['signal'] == 'buy'
        assert '做多港股' in decision['recommendation']

        # 测试持有信号
        decision = engine.analyze(2.5, 3.0)
        assert decision['signal'] == 'hold'

        print("       ✓ 分析决策正常")
    except Exception as e:
        print(f"       ✗ 分析决策异常: {e}")
        return False

    # 5. 验证通知模块
    print("\n[5/5] 验证通知模块...")
    try:
        notifier = WeChatNotifier("")
        # 测试消息格式化
        decision = {
            'timestamp': '2026-01-20',
            'current_value': 3.5,
            'ma_value': 3.0,
            'ma_window': 30,
            'signal': 'buy',
            'conclusion': '做多港股',
            'recommendation': '做多港股'
        }
        content = notifier._format_decision_message(decision)
        assert content is not None
        print("       ✓ 通知模块正常")
    except Exception as e:
        print(f"       ✗ 通知模块异常: {e}")
        return False

    print("\n" + "=" * 70)
    print("✓ 所有验证通过！系统运行正常。")
    print("=" * 70)

    return True


if __name__ == '__main__':
    success = verify_system()
    sys.exit(0 if success else 1)
