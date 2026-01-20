#!/usr/bin/env python3
"""
投资决策系统 - 主程序
基于HIBOR数据进行投资决策，并通过微信推送通知
"""

import sys
import os
from typing import Optional
from datetime import datetime

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from config import Config
from collector.hibor_collector import HIBORCollector
from storage.database import Database
from analyzer.decision_engine import DecisionEngine
from notifier.wechat_notifier import WeChatNotifier


class InvestmentSystem:
    """投资决策系统主类"""

    def __init__(self, config_path: Optional[str] = None):
        """初始化系统"""
        self.config = Config(config_path)
        self.collector = HIBORCollector(source=self.config.hibor_source)
        self.database = Database(self.config.database_path)
        self.decision_engine = DecisionEngine(
            ma_window=self.config.ma_window,
            condition=self.config.strategy_condition
        )
        self.notifier = WeChatNotifier(self.config.wechat_sendkey)

    def initialize_data(self, days: int = 30):
        """
        初始化历史数据

        Args:
            days: 要初始化的天数
        """
        print(f"正在初始化最近{days}天的历史数据...")

        historical_data = self.collector.fetch_historical_data(days)

        for data in historical_data:
            self.database.insert_hibor_data(
                date=data['date'],
                overnight_rate=data['overnight_rate'],
                one_week_rate=data['one_week_rate'],
                one_month_rate=data['one_month_rate']
            )

        print(f"成功初始化 {len(historical_data)} 条历史数据")

    def run_analysis(self):
        """执行分析流程"""
        print("=" * 60)
        print("投资决策系统 - 开始分析")
        print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)

        # 1. 获取当前HIBOR数据
        print("\n[1/4] 获取当前HIBOR数据...")
        current_data = self.collector.fetch_hibor_data()

        if not current_data:
            print("错误: 无法获取HIBOR数据")
            return

        print(f"当前HIBOR数据: {current_data}")

        # 2. 存储数据到数据库
        print("\n[2/4] 存储数据到数据库...")
        success = self.database.insert_hibor_data(
            date=current_data['date'],
            overnight_rate=current_data['overnight_rate'],
            one_week_rate=current_data['one_week_rate'],
            one_month_rate=current_data['one_month_rate']
        )

        if success:
            print("数据存储成功")
        else:
            print("数据存储失败")

        # 3. 计算移动平均值
        print("\n[3/4] 计算移动平均值...")
        current_value = current_data['overnight_rate']
        ma_value = self.database.get_ma(
            rate_type='overnight_rate',
            days=self.config.ma_window
        )

        if ma_value is None:
            print(f"错误: 无法计算{self.config.ma_window}日移动平均值")
            print("提示: 可能历史数据不足，请先运行初始化")
            return

        print(f"当前HIBOR值: {current_value:.4f}%")
        print(f"{self.config.ma_window}日均值: {ma_value:.4f}%")

        # 4. 分析决策
        print("\n[4/4] 分析决策...")
        decision = self.decision_engine.analyze(current_value, ma_value)

        print(f"信号: {decision['signal'].upper()}")
        print(f"结论: {decision['conclusion']}")
        print(f"建议: {decision['recommendation']}")

        # 5. 发送微信通知
        print("\n发送微信通知...")
        notify_success = self.notifier.send_investment_signal(decision, date=current_data['date'])

        if notify_success:
            print("微信通知发送成功")
        else:
            print("微信通知发送失败")

        print("\n" + "=" * 60)
        print("分析完成")
        print("=" * 60)

        return decision

    def show_status(self):
        """显示系统状态"""
        print("\n" + "=" * 60)
        print("系统状态")
        print("=" * 60)

        data_count = self.database.get_data_count()
        print(f"数据库记录数: {data_count}")

        if data_count > 0:
            latest_rate = self.database.get_latest_rate('overnight_rate')
            ma_rate = self.database.get_ma('overnight_rate', self.config.ma_window)

            if latest_rate:
                print(f"最新HIBOR值: {latest_rate:.4f}%")

            if ma_rate:
                print(f"{self.config.ma_window}日均值: {ma_rate:.4f}%")

        print(f"配置的SendKey: {'已设置' if self.config.wechat_sendkey else '未设置'}")
        print("=" * 60)

    def test_notification(self):
        """测试微信通知功能"""
        print("\n测试微信通知功能...")
        success = self.notifier.test_connection()

        if success:
            print("测试成功")
        else:
            print("测试失败")


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='投资决策系统')
    parser.add_argument('--init', type=int, metavar='DAYS',
                        help='初始化历史数据（指定天数）')
    parser.add_argument('--status', action='store_true',
                        help='显示系统状态')
    parser.add_argument('--test', action='store_true',
                        help='测试微信通知')
    parser.add_argument('--config', type=str,
                        help='指定配置文件路径')

    args = parser.parse_args()

    try:
        # 初始化系统
        system = InvestmentSystem(config_path=args.config)

        # 执行相应命令
        if args.init:
            system.initialize_data(args.init)
        elif args.status:
            system.show_status()
        elif args.test:
            system.test_notification()
        else:
            # 默认：执行分析
            system.run_analysis()

    except Exception as e:
        print(f"系统运行出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
