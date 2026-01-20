# 定时任务功能说明

## 功能概述

已成功添加定时任务模块，支持以下功能：

1. **通用定时任务调度器** (`src/scheduler.py`)
   - 可复用到其他项目
   - 支持每天定时执行
   - 支持间隔执行
   - 支持每周定时执行
   - 支持自定义任务ID
   - 支持非阻塞/阻塞模式

2. **增强的通知模块**
   - 新增日期字段
   - 显示当天日期 + HIBOR值
   - 完整的投资决策报告

3. **完整的集成**
   - 配置文件支持自定义时间
   - 一键启动定时任务
   - 自动发送微信通知

## 文件结构

```
investment-system/
├── src/
│   ├── scheduler.py              # 通用定时任务调度器（新增）
│   ├── config.py                 # 配置管理（已更新）
│   └── notifier/
│       └── wechat_notifier.py    # 通知模块（已更新）
├── config/
│   └── config.yaml               # 配置文件（已更新）
├── scheduled_main.py             # 定时任务启动脚本（新增）
├── test_notification.py          # 通知测试脚本（新增）
└── test_scheduler.py             # 调度器测试脚本（新增）
```

## 使用方法

### 方式1: 手动执行分析

```bash
cd investment-system

# 执行一次性分析
python main.py
```

### 方式2: 启动定时任务（推荐）

```bash
cd investment-system

# 启动定时任务（默认每天9:30执行）
python scheduled_main.py
```

### 方式3: 后台运行定时任务

#### Windows (任务计划程序)

1. 打开"任务计划程序"
2. 创建基本任务
3. 设置每日9:30运行
4. 操作设置为：
   ```
   python D:\OpenCode\python\investment-system\scheduled_main.py
   ```

#### Linux/Mac (systemd服务)

创建服务文件 `/etc/systemd/system/investment-system.service`:

```ini
[Unit]
Description=Investment Analysis System
After=network.target

[Service]
Type=simple
User=your-username
WorkingDirectory=/path/to/investment-system
ExecStart=/usr/bin/python3 /path/to/investment-system/scheduled_main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：
```bash
sudo systemctl daemon-reload
sudo systemctl enable investment-system
sudo systemctl start investment-system
sudo systemctl status investment-system
```

## 配置说明

### config.yaml 定时任务配置

```yaml
# 定时任务配置
scheduler:
  # 是否启用定时任务
  enabled: true

  # 任务名称
  task_name: "InvestmentAnalysis"

  # 每天执行时间（24小时制）
  daily:
    hour: 9
    minute: 30

  # 间隔执行时间（分钟）- 可选，用于测试
  interval:
    enabled: false
    minutes: 1

  # 非阻塞模式（true=后台运行，false=阻塞主线程）
  non_blocking: true
```

### 配置说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `enabled` | 是否启用定时任务 | false |
| `task_name` | 任务名称 | "ScheduledTask" |
| `daily.hour` | 每天执行的小时 (0-23) | 9 |
| `daily.minute` | 每天执行的分钟 (0-59) | 30 |
| `interval.enabled` | 是否启用间隔执行（测试用） | false |
| `interval.minutes` | 间隔执行分钟数 | 5 |
| `non_blocking` | 是否非阻塞模式 | true |

## 通知消息格式

更新后的通知消息包含日期和HIBOR值：

```
## 投资决策报告

**日期**: 2026-01-20
**时间**: 2026-01-20 09:30:00
**当前HIBOR**: 3.5000%
30日均线**: 3.0000%

**信号**: BUY
**结论**: 做多港股 - 当前HIBOR(3.5000%) 高于30日均值(3.0000%) [+0.5000%, +16.67%]
**建议**: 做多港股

---
系统自动生成，仅供参考
```

## 定时任务模块使用指南

### 基本使用

```python
from scheduler import TaskScheduler

# 创建调度器
scheduler = TaskScheduler("MyTask")

# 定义任务函数
def my_task():
    print("执行任务")
    # 你的任务逻辑

# 注册每天9:30执行的任务
scheduler.register_daily_task(my_task, hour=9, minute=30)

# 启动调度器
scheduler.start(non_blocking=True)

# 运行其他代码...
```

### 高级用法

```python
from scheduler import TaskScheduler, create_daily_scheduler

# 便捷函数：快速创建每日任务
scheduler = create_daily_scheduler(
    task_func=my_task,
    hour=9,
    minute=30,
    task_name="DailyTask"
)

# 注册多个任务
scheduler.register_daily_task(task1, hour=9, minute=30)
scheduler.register_weekly_task(task2, 'monday', hour=10, minute=0)
scheduler.register_interval_task(task3, minutes=60)

# 列出所有任务
scheduler.list_tasks()

# 查看下次执行时间
next_run = scheduler.get_next_run_time("daily_task")
print(f"下次执行: {next_run}")

# 立即执行任务
scheduler.run_once_now("daily_task")

# 停止调度器
scheduler.stop()
```

## 在其他项目中复用

### 复用步骤

1. **复制scheduler.py**到目标项目

```bash
cp investment-system/src/scheduler.py /path/to/your/project/
```

2. **安装依赖**

```bash
pip install schedule
```

3. **在代码中使用**

```python
from scheduler import TaskScheduler

def your_custom_task():
    """你的任务函数"""
    print("执行自定义任务")
    # 你的业务逻辑

# 创建调度器
scheduler = TaskScheduler("YourProject")

# 注册任务
scheduler.register_daily_task(your_custom_task, hour=9, minute=30)

# 启动
scheduler.start(non_blocking=True)
```

## 测试

### 测试通知模块

```bash
cd investment-system
python test_notification.py
```

### 测试调度器

```bash
cd investment-system
python test_scheduler.py
```

### 测试定时任务（短时间运行）

修改配置文件启用间隔模式：

```yaml
scheduler:
  interval:
    enabled: true
    minutes: 1
```

然后运行：

```bash
python test_scheduler.py
```

## 注意事项

1. **时区问题**: 定时任务使用系统本地时间，确保系统时区正确
2. **网络连接**: 确保服务器有稳定的网络连接（用于获取数据和发送通知）
3. **日志监控**: 建议记录调度器日志，便于排查问题
4. **资源占用**: 非阻塞模式会创建新线程，注意系统资源
5. **权限问题**: Linux/Mac后台运行时，确保有合适的文件读写权限

## 常见问题

### Q: 如何修改执行时间？

A: 修改 `config.yaml` 中的 `scheduler.daily.hour` 和 `scheduler.daily.minute`

### Q: 如何立即执行一次任务？

A: 使用 `scheduler.run_once_now(task_id)`

### Q: 如何查看任务执行历史？

A: 查看日志输出，或者在任务函数中添加日志记录

### Q: 定时任务没有执行怎么办？

A:
1. 检查配置文件中 `scheduler.enabled` 是否为 `true`
2. 检查系统时间是否正确
3. 查看日志输出，检查是否有错误
4. 确保服务器在运行状态

### Q: 如何在多个项目中使用定时模块？

A:
1. 将 `src/scheduler.py` 复制到目标项目
2. 安装依赖：`pip install schedule`
3. 参考本文档中的使用示例编写代码

## 总结

✅ 定时任务模块已创建
✅ 通知模块已增强（添加日期和HIBOR值）
✅ 完整集成到投资系统
✅ 可复用到其他项目
✅ 测试通过，功能正常

**开始使用**:
```bash
cd investment-system
python scheduled_main.py
```

享受自动化的投资分析！📈
