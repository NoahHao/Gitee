#!/usr/bin/env python3
"""
测试定时任务功能（短时间运行）
"""

import sys
import os
import time

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from config import Config
from scheduler import TaskScheduler
from main import InvestmentSystem


def test_scheduler():
    """测试调度器"""

    print("=" * 70)
    print("定时任务功能测试")
    print("=" * 70)

    # 加载配置
    config = Config()

    # 创建投资系统实例
    investment_system = InvestmentSystem()

    # 定义要执行的任务
    def test_task():
        """测试任务"""
        print("\n" + "=" * 70)
        print("执行测试任务")
        print("=" * 70)

        try:
            result = investment_system.run_analysis()
            print("\n测试任务完成！")
            return result
        except Exception as e:
            print(f"任务执行失败: {e}")
            import traceback
            traceback.print_exc()
            raise

    # 创建调度器
    scheduler = TaskScheduler("TestScheduler")

    # 注册每1分钟执行一次的任务（测试用）
    scheduler.register_interval_task(
        task_func=test_task,
        minutes=1,
        task_id="interval_test"
    )

    # 列出任务
    scheduler.list_tasks()

    # 显示下次执行时间
    next_run = scheduler.get_next_run_time("interval_test")
    if next_run:
        print(f"\n下次执行时间: {next_run.strftime('%Y-%m-%d %H:%M:%S')}")

    # 启动调度器（非阻塞模式）
    print("\n启动调度器（非阻塞模式）...")
    scheduler.start(non_blocking=True)

    # 运行2分钟，观察执行情况
    print("\n将运行2分钟，观察任务执行情况...")
    print("按 Ctrl+C 可提前停止")

    try:
        start_time = time.time()
        while time.time() - start_time < 120:  # 运行2分钟
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n\n收到停止信号...")
    finally:
        scheduler.stop()
        print("调度器已停止")

    print("\n" + "=" * 70)
    print("测试完成")
    print("=" * 70)


if __name__ == '__main__':
    test_scheduler()
