import time
import logging
from typing import Callable, Optional, Dict, Any
from datetime import datetime, timedelta
from threading import Thread, Event
import schedule

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class TaskScheduler:
    """
    通用定时任务调度器

    支持多种定时方式：
    - 每天定时执行
    - 每周定时执行
    - 间隔时间执行
    - 自定义cron表达式（通过schedule库）
    """

    def __init__(self, task_name: str = "ScheduledTask"):
        """
        初始化定时任务调度器

        Args:
            task_name: 任务名称
        """
        self.task_name = task_name
        self.stop_event = Event()
        self.task_thread: Optional[Thread] = None
        self.running = False
        self.registered_tasks: Dict[str, schedule.Job] = {}

    def register_daily_task(
        self,
        task_func: Callable,
        hour: int,
        minute: int,
        task_id: Optional[str] = None
    ) -> schedule.Job:
        """
        注册每天定时任务

        Args:
            task_func: 要执行的函数
            hour: 小时 (0-23)
            minute: 分钟 (0-59)
            task_id: 任务ID（可选）

        Returns:
            schedule.Job对象
        """
        if task_id is None:
            task_id = f"daily_{hour:02d}_{minute:02d}"

        job = schedule.every().day.at(f"{hour:02d}:{minute:02d}").do(
            self._run_task, task_func, task_id
        )

        self.registered_tasks[task_id] = job
        logger.info(f"注册每天定时任务: {task_id} - {hour:02d}:{minute:02d}")

        return job

    def register_interval_task(
        self,
        task_func: Callable,
        minutes: int,
        task_id: Optional[str] = None
    ) -> schedule.Job:
        """
        注册间隔定时任务

        Args:
            task_func: 要执行的函数
            minutes: 间隔分钟数
            task_id: 任务ID（可选）

        Returns:
            schedule.Job对象
        """
        if task_id is None:
            task_id = f"interval_{minutes}m"

        job = schedule.every(minutes).minutes.do(
            self._run_task, task_func, task_id
        )

        self.registered_tasks[task_id] = job
        logger.info(f"注册间隔定时任务: {task_id} - 每{minutes}分钟")

        return job

    def register_weekly_task(
        self,
        task_func: Callable,
        day_of_week: str,
        hour: int,
        minute: int,
        task_id: Optional[str] = None
    ) -> schedule.Job:
        """
        注册每周定时任务

        Args:
            task_func: 要执行的函数
            day_of_week: 星期几 ('monday', 'tuesday', 等)
            hour: 小时 (0-23)
            minute: 分钟 (0-59)
            task_id: 任务ID（可选）

        Returns:
            schedule.Job对象
        """
        if task_id is None:
            task_id = f"weekly_{day_of_week}_{hour:02d}_{minute:02d}"

        job = schedule.every().__getattribute__(day_of_week).at(
            f"{hour:02d}:{minute:02d}"
        ).do(self._run_task, task_func, task_id)

        self.registered_tasks[task_id] = job
        logger.info(
            f"注册每周定时任务: {task_id} - 每周{day_of_week} {hour:02d}:{minute:02d}"
        )

        return job

    def _run_task(self, task_func: Callable, task_id: str):
        """
        执行任务（包装器，添加异常处理）

        Args:
            task_func: 要执行的函数
            task_id: 任务ID
        """
        try:
            logger.info(f"开始执行任务: {task_id}")
            start_time = datetime.now()

            result = task_func()

            elapsed_time = (datetime.now() - start_time).total_seconds()
            logger.info(
                f"任务完成: {task_id}, 耗时: {elapsed_time:.2f}秒"
            )

            return result

        except Exception as e:
            logger.error(f"任务执行失败: {task_id}, 错误: {e}")
            import traceback
            traceback.print_exc()
            raise

    def start(self, non_blocking: bool = False):
        """
        启动定时任务调度器

        Args:
            non_blocking: 是否非阻塞模式（True=在新线程中运行，False=阻塞主线程）
        """
        if self.running:
            logger.warning("调度器已经在运行中")
            return

        if not self.registered_tasks:
            logger.warning("没有注册任何任务")
            return

        self.running = True
        self.stop_event.clear()

        logger.info(f"启动定时任务调度器: {self.task_name}")
        logger.info(f"已注册任务数: {len(self.registered_tasks)}")

        if non_blocking:
            # 非阻塞模式：在新线程中运行
            self.task_thread = Thread(
                target=self._run_scheduler,
                name=f"Scheduler-{self.task_name}",
                daemon=True
            )
            self.task_thread.start()
            logger.info("调度器在后台运行")
        else:
            # 阻塞模式：直接在主线程运行
            self._run_scheduler()

    def _run_scheduler(self):
        """
        运行调度器循环
        """
        while not self.stop_event.is_set():
            schedule.run_pending()
            time.sleep(1)

        logger.info("调度器已停止")

    def stop(self):
        """
        停止定时任务调度器
        """
        if not self.running:
            return

        logger.info("正在停止调度器...")
        self.stop_event.set()

        if self.task_thread and self.task_thread.is_alive():
            self.task_thread.join(timeout=5)

        self.running = False
        logger.info("调度器已停止")

    def clear_tasks(self):
        """
        清除所有已注册的任务
        """
        schedule.clear()
        self.registered_tasks.clear()
        logger.info("已清除所有任务")

    def get_next_run_time(self, task_id: str) -> Optional[datetime]:
        """
        获取指定任务的下次执行时间

        Args:
            task_id: 任务ID

        Returns:
            下次执行时间（datetime对象）或None
        """
        job = self.registered_tasks.get(task_id)
        if job:
            return job.next_run
        return None

    def get_all_next_run_times(self) -> Dict[str, datetime]:
        """
        获取所有任务的下次执行时间

        Returns:
            字典 {task_id: next_run_time}
        """
        return {
            task_id: job.next_run
            for task_id, job in self.registered_tasks.items()
        }

    def list_tasks(self):
        """
        列出所有已注册的任务
        """
        print("\n" + "=" * 60)
        print("已注册的任务")
        print("=" * 60)

        if not self.registered_tasks:
            print("没有已注册的任务")
        else:
            for task_id, job in self.registered_tasks.items():
                next_run = job.next_run
                next_run_str = next_run.strftime("%Y-%m-%d %H:%M:%S") if next_run else "N/A"

                print(f"  任务ID: {task_id}")
                print(f"  下次执行: {next_run_str}")
                print(f"  定时设置: {job}")
                print("-" * 60)

        print("=" * 60)

    def run_once_now(self, task_id: str):
        """
        立即执行指定任务（不等待定时）

        Args:
            task_id: 任务ID
        """
        job = self.registered_tasks.get(task_id)
        if job:
            logger.info(f"立即执行任务: {task_id}")
            job.run()
        else:
            logger.warning(f"任务不存在: {task_id}")


def create_daily_scheduler(
    task_func: Callable,
    hour: int,
    minute: int,
    task_name: str = "DailyTask"
) -> TaskScheduler:
    """
    快速创建每天定时任务调度器（便捷函数）

    Args:
        task_func: 要执行的函数
        hour: 小时 (0-23)
        minute: 分钟 (0-59)
        task_name: 任务名称

    Returns:
        TaskScheduler实例
    """
    scheduler = TaskScheduler(task_name)
    scheduler.register_daily_task(task_func, hour, minute)
    return scheduler


# 示例使用
if __name__ == '__main__':
    def example_task():
        """示例任务"""
        print(f"执行示例任务: {datetime.now()}")
        return "Task completed"

    # 创建调度器
    scheduler = TaskScheduler("ExampleScheduler")

    # 注册每天9:30执行的任务
    scheduler.register_daily_task(example_task, hour=9, minute=30)

    # 注册每5分钟执行一次的任务
    scheduler.register_interval_task(example_task, minutes=5)

    # 列出任务
    scheduler.list_tasks()

    # 启动调度器（非阻塞模式）
    print("\n启动调度器（按Ctrl+C停止）...")
    scheduler.start(non_blocking=True)

    try:
        # 保持主线程运行
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n停止调度器...")
        scheduler.stop()
