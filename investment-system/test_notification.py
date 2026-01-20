#!/usr/bin/env python3
"""测试通知模块的日期和HIBOR值字段"""

import sys
import os

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from notifier.wechat_notifier import WeChatNotifier


def test_notification_with_date():
    """测试带日期的通知"""

    print("=" * 70)
    print("测试通知模块 - 日期和HIBOR值字段")
    print("=" * 70)

    # 创建通知器（使用SendKey）
    notifier = WeChatNotifier("SCT310307TUvrwVRMtblk5zp3ZxmxHmWLm")

    # 模拟决策数据
    decision = {
        'timestamp': '2026-01-20 09:30:00',
        'current_value': 3.5,
        'ma_value': 3.0,
        'ma_window': 30,
        'signal': 'buy',
        'conclusion': '做多港股 - 当前HIBOR(3.5000%) 高于30日均值(3.0000%) [+0.5000%, +16.67%]',
        'recommendation': '做多港股'
    }

    # 测试1: 格式化消息（带日期）
    print("\n[测试1] 格式化消息（带日期）")
    date = '2026-01-20'
    content = notifier._format_decision_message(decision, date)
    print(content)

    # 测试2: 格式化消息（不带日期，从timestamp提取）
    print("\n[测试2] 格式化消息（从timestamp提取日期）")
    content = notifier._format_decision_message(decision)
    print(content)

    # 测试3: 发送通知（带日期）
    print("\n[测试3] 发送通知（带日期）")
    success = notifier.send_investment_signal(decision, date=date)
    if success:
        print("通知发送成功")
    else:
        print("通知发送失败")

    print("\n" + "=" * 70)
    print("测试完成")
    print("=" * 70)


if __name__ == '__main__':
    test_notification_with_date()
