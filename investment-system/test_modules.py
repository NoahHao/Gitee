#!/usr/bin/env python3
"""测试所有模块是否正常工作"""

import sys
import os

# 设置UTF-8编码输出
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """测试所有模块导入"""
    print("测试模块导入...")

    try:
        from config import Config
        print("✓ Config导入成功")
    except Exception as e:
        print(f"✗ Config导入失败: {e}")
        return False

    try:
        from collector.hibor_collector import HIBORCollector
        print("✓ HIBORCollector导入成功")
    except Exception as e:
        print(f"✗ HIBORCollector导入失败: {e}")
        return False

    try:
        from storage.database import Database
        print("✓ Database导入成功")
    except Exception as e:
        print(f"✗ Database导入失败: {e}")
        return False

    try:
        from analyzer.decision_engine import DecisionEngine
        print("✓ DecisionEngine导入成功")
    except Exception as e:
        print(f"✗ DecisionEngine导入失败: {e}")
        return False

    try:
        from notifier.wechat_notifier import WeChatNotifier
        print("✓ WeChatNotifier导入成功")
    except Exception as e:
        print(f"✗ WeChatNotifier导入失败: {e}")
        return False

    return True

def test_config():
    """测试配置模块"""
    print("\n测试配置模块...")

    try:
        from config import Config
        config = Config()
        print(f"  数据库路径: {config.database_path}")
        print(f"  HIBOR数据源: {config.hibor_source}")
        print(f"  MA窗口期: {config.ma_window}")
        print(f"  决策条件: {config.strategy_condition}")
        print("✓ 配置模块测试通过")
        return True
    except Exception as e:
        print(f"✗ 配置模块测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_database():
    """测试数据库模块"""
    print("\n测试数据库模块...")

    try:
        from storage.database import Database
        db = Database("./data/test.db")

        # 测试插入数据
        success = db.insert_hibor_data(
            date="2026-01-19",
            overnight_rate=2.5,
            one_week_rate=2.6,
            one_month_rate=2.7
        )

        if not success:
            print("✗ 数据插入失败")
            return False

        # 测试读取数据
        latest = db.get_latest_rate()
        if latest is None:
            print("✗ 数据读取失败")
            return False

        print(f"  最新利率: {latest:.4f}%")

        # 测试MA计算
        ma = db.get_ma(days=5)
        if ma is None:
            print("✗ MA计算失败")
            return False

        print(f"  MA值: {ma:.4f}%")
        print("✓ 数据库模块测试通过")

        # 清理测试数据库
        import os
        if os.path.exists("./data/test.db"):
            os.remove("./data/test.db")

        return True
    except Exception as e:
        print(f"✗ 数据库模块测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_collector():
    """测试数据收集模块"""
    print("\n测试数据收集模块...")

    try:
        from collector.hibor_collector import HIBORCollector
        collector = HIBORCollector(source='hkma')

        data = collector.fetch_hibor_data()

        if data is None:
            print("✗ 数据获取失败")
            return False

        print(f"  获取到数据: {data}")
        print("✓ 数据收集模块测试通过")
        return True
    except Exception as e:
        print(f"✗ 数据收集模块测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_analyzer():
    """测试分析决策模块"""
    print("\n测试分析决策模块...")

    try:
        from analyzer.decision_engine import DecisionEngine
        engine = DecisionEngine(ma_window=30)

        # 测试分析
        decision = engine.analyze(current_value=3.5, ma_value=3.0)

        print(f"  当前值: {decision['current_value']:.4f}%")
        print(f"  MA值: {decision['ma_value']:.4f}%")
        print(f"  信号: {decision['signal']}")
        print(f"  结论: {decision['conclusion']}")
        print("✓ 分析决策模块测试通过")
        return True
    except Exception as e:
        print(f"✗ 分析决策模块测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_notifier():
    """测试通知模块"""
    print("\n测试通知模块...")

    try:
        from notifier.wechat_notifier import WeChatNotifier
        notifier = WeChatNotifier("")

        # 测试消息格式化
        decision = {
            'timestamp': '2026-01-19 12:00:00',
            'current_value': 3.5,
            'ma_value': 3.0,
            'ma_window': 30,
            'signal': 'buy',
            'conclusion': '做多港股',
            'recommendation': '做多港股'
        }

        content = notifier._format_decision_message(decision)
        print(f"  消息格式化成功")

        # 测试无SendKey时的行为
        success = notifier.send_message("测试", "测试内容")
        if not success:
            print("  正确处理无SendKey的情况")

        print("✓ 通知模块测试通过")
        return True
    except Exception as e:
        print(f"✗ 通知模块测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("=" * 60)
    print("投资决策系统 - 模块测试")
    print("=" * 60)

    all_passed = True

    if not test_imports():
        all_passed = False

    if not test_config():
        all_passed = False

    if not test_database():
        all_passed = False

    if not test_collector():
        all_passed = False

    if not test_analyzer():
        all_passed = False

    if not test_notifier():
        all_passed = False

    print("\n" + "=" * 60)
    if all_passed:
        print("所有测试通过！✓")
    else:
        print("部分测试失败！✗")
    print("=" * 60)

    return 0 if all_passed else 1

if __name__ == '__main__':
    sys.exit(main())
