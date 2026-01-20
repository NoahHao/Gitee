# 定时任务功能 - 快速开始

## 已完成的功能

✅ **通用定时任务模块** (`src/scheduler.py`)
   - 可复用到其他项目
   - 支持每天、每周、间隔定时执行
   - 非阻塞/阻塞模式

✅ **增强的通知模块**
   - 新增日期字段
   - 显示当天日期 + HIBOR值
   - 微信消息推送

✅ **完整的配置支持**
   - `config.yaml` 支持自定义时间
   - 一键启动定时任务

✅ **测试通过**
   - 通知模块测试成功
   - 调度器功能正常

## 快速开始

### 1. 启动定时任务

```bash
cd investment-system

# 方式1: 启动定时任务（每天9:30执行）
python scheduled_main.py
```

### 2. 配置执行时间

编辑 `config/config.yaml`:

```yaml
scheduler:
  enabled: true
  task_name: "InvestmentAnalysis"
  daily:
    hour: 9    # 修改为你需要的小时
    minute: 30  # 修改为你需要的分钟
```

### 3. 查看通知消息

微信会收到如下消息：

```
## 投资决策报告

**日期**: 2026-01-20
**时间**: 2026-01-20 09:30:00
**当前HIBOR**: 3.5000%
30日均线**: 3.0000%

**信号**: BUY
**结论**: 做多港股
**建议**: 做多港股

---
系统自动生成，仅供参考
```

## 在其他项目中使用

### 步骤

1. 复制 `src/scheduler.py` 到你的项目
2. 安装依赖: `pip install schedule`
3. 使用示例:

```python
from scheduler import TaskScheduler

# 定义你的任务
def my_task():
    print("执行任务")
    # 你的业务逻辑

# 创建调度器
scheduler = TaskScheduler("MyProject")

# 注册每天9:30执行
scheduler.register_daily_task(my_task, hour=9, minute=30)

# 启动（后台运行）
scheduler.start(non_blocking=True)
```

## 测试

```bash
# 测试通知模块
python test_notification.py

# 测试调度器
python test_scheduler.py
```

## 详细文档

完整使用指南: `SCHEDULER_GUIDE.md`

---

**开始使用**: `python scheduled_main.py` 🚀
