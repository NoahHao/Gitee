#!/usr/bin/env python3
"""
投资决策系统 - 定时任务启动脚本
每天定时执行投资分析并推送通知
"""

import sys
import os
import time

# 设置UTF-8编码输出（Windows）
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from config import Config
from scheduler import TaskScheduler
from main import InvestmentSystem


def main():
    """主函数"""
    print("=" * 70)
    print("投资决策系统 - 定时任务模式")
    print("=" * 70)

    # 加载配置
    config = Config()
    print(f"\n定时任务配置:")
    print(f"  启用状态: {'是' if config.scheduler_enabled else '否'}")
    print(f"  执行时间: 每天 {config.scheduler_daily_hour:02d}:{config.scheduler_daily_minute:02d}")

    if not config.scheduler_enabled:
        print("\n定时任务未启用，请在config.yaml中设置scheduler.enabled=true")
        return 0

    # 创建投资系统实例
    investment_system = InvestmentSystem()

    # 定义要执行的任务
    def analysis_task():
        """投资分析任务"""
        print("\n" + "=" * 70)
        print("执行定时投资分析任务")
        print("=" * 70)

        try:
            result = investment_system.run_analysis()
            return result
        except Exception as e:
            print(f"任务执行失败: {e}")
            import traceback
            traceback.print_exc()
            raise

    # 创建调度器
    scheduler = TaskScheduler(config.scheduler_task_name)

    # 注册每天定时任务
    scheduler.register_daily_task(
        task_func=analysis_task,
        hour=config.scheduler_daily_hour,
        minute=config.scheduler_daily_minute,
        task_id="daily_analysis"
    )

    # 如果启用了间隔任务（用于测试）
    if config.scheduler_interval_enabled:
        scheduler.register_interval_task(
            task_func=analysis_task,
            minutes=config.scheduler_interval_minutes,
            task_id="interval_analysis"
        )
        print(f"  测试模式: 每{config.scheduler_interval_minutes}分钟执行一次")

    # 列出所有任务
    scheduler.list_tasks()

    # 显示下次执行时间
    next_run = scheduler.get_next_run_time("daily_analysis")
    if next_run:
        print(f"\n下次执行时间: {next_run.strftime('%Y-%m-%d %H:%M:%S')}")

    # 启动调度器
    print("\n启动调度器...")
    print("按 Ctrl+C 停止调度器")
    print("=" * 70)

    try:
        scheduler.start(non_blocking=config.scheduler_non_blocking)

        if config.scheduler_non_blocking:
            # 非阻塞模式：等待用户停止
            print("\n调度器在后台运行中...")
            print("您可以执行其他任务，调度器会自动在指定时间执行")
            print("\n按 Ctrl+C 停止调度器")

            while True:
                time.sleep(1)
        else:
            # 阻塞模式：调度器会阻塞主线程
            print("\n调度器正在运行...（阻塞模式）")

    except KeyboardInterrupt:
        print("\n\n收到停止信号...")
        scheduler.stop()
        print("调度器已停止")

    print("\n" + "=" * 70)
    print("程序退出")
    print("=" * 70)

    return 0


if __name__ == '__main__':
    sys.exit(main())
