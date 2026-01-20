# 投资决策系统

基于香港隔夜拆息(HIBOR)数据进行投资决策的自动化系统，支持微信推送通知。

## 功能特性

- 🔍 自动收集HIBOR数据
- 📊 计算30日移动平均值
- 📈 智能投资决策分析
- 📱 微信消息推送通知
- 💾 本地SQLite数据库存储
- ⚙️ 灵活的配置管理

## 系统架构

```
investment-system/
├── config/              # 配置文件目录
│   └── config.yaml      # 系统配置
├── src/                 # 源代码目录
│   ├── collector/       # 数据收集模块
│   ├── storage/         # 数据存储模块
│   ├── analyzer/        # 分析决策模块
│   ├── notifier/        # 通知模块
│   └── config.py        # 配置管理
├── data/                # 数据存储目录
├── main.py              # 主程序入口
├── requirements.txt     # 依赖包列表
└── README.md            # 说明文档
```

## 安装步骤

### 1. 克隆或下载项目

```bash
cd D:\OpenCode\python\investment-system
```

### 2. 安装依赖包

```bash
pip install -r requirements.txt
```

### 3. 配置系统

编辑 `config/config.yaml` 文件，设置以下参数：

```yaml
# 微信通知配置
wechat:
  serverchan:
    sendkey: "YOUR_SENDKEY"  # 替换为你的Server酱SendKey

# 数据库配置
database:
  path: "./data/investment.db"

# HIBOR数据收集配置
hibor:
  update_hour: 9
  update_minute: 30
  source: "hkma"

# 决策策略配置
strategy:
  ma_window: 30
  condition: "greater_than"
```

### 4. 获取Server酱SendKey

1. 访问 [Server酱官网](https://sct.ftqq.com/)
2. 注册并登录
3. 获取SendKey
4. 将SendKey填入配置文件

## 使用方法

### 初始化历史数据

首次使用时，需要初始化历史数据（用于计算移动平均值）：

```bash
python main.py --init 30
```

这会初始化最近30天的模拟历史数据。

### 执行分析

运行投资分析：

```bash
python main.py
```

系统会：
1. 获取当前HIBOR数据
2. 存储到数据库
3. 计算30日移动平均值
4. 生成投资决策
5. 发送微信通知

### 查看系统状态

```bash
python main.py --status
```

### 测试微信通知

```bash
python main.py --test
```

### 使用自定义配置文件

```bash
python main.py --config /path/to/custom_config.yaml
```

## 投资策略

当前系统实现的投资策略：

**做多信号条件**：当当前HIBOR值 > 30日移动平均值时，生成"做多港股"信号

**持有/观望信号**：当不满足上述条件时，建议保持观望

## 数据源说明

系统支持多种数据源（通过配置切换）：

- `hkma`: 香港金管局（官方数据源）
- `bloomberg`: 彭博数据
- `sample`: 模拟数据（仅用于测试）

**注意**：当前版本默认使用模拟数据进行演示。实际使用时，需要：

1. 从香港金管局官网获取历史HIBOR数据
2. 替换 `hibor_collector.py` 中的数据获取逻辑
3. 或者集成专业的财经数据API（如Bloomberg、Reuters等）

## 定时任务

可以使用系统定时任务自动运行分析：

### Windows (任务计划程序)

1. 打开"任务计划程序"
2. 创建基本任务
3. 设置每日定时运行（例如每天上午9:30）
4. 操作设置为：`python D:\OpenCode\python\investment-system\main.py`

### Linux/Mac (cron)

```bash
# 编辑crontab
crontab -e

# 添加定时任务（每天9:30运行）
30 9 * * * cd /path/to/investment-system && python main.py
```

## 扩展开发

### 添加新的数据源

在 `src/collector/hibor_collector.py` 中添加新的数据源方法：

```python
def _fetch_from_custom_source(self) -> Optional[Dict[str, Any]]:
    # 实现自定义数据获取逻辑
    pass
```

### 自定义投资策略

在 `src/analyzer/decision_engine.py` 中修改决策逻辑，或创建新的决策引擎。

### 添加新的通知方式

在 `src/notifier/` 目录下创建新的通知器类。

## 常见问题

### Q: 为什么收到的是模拟数据？

A: 当前版本使用模拟数据进行演示。请参考"数据源说明"章节，配置真实数据源。

### Q: 微信通知发送失败？

A:
1. 检查 `config.yaml` 中的 `sendkey` 是否正确
2. 确保网络连接正常
3. 运行 `python main.py --test` 测试通知功能

### Q: 如何获取真实的HIBOR数据？

A:
- 访问香港金管局官网：https://www.hkma.gov.hk/
- 使用专业财经数据API
- 定期手动导出CSV数据并导入数据库

## 许可证

MIT License

## 免责声明

本系统仅供学习和参考使用，不构成任何投资建议。投资有风险，决策需谨慎。

---

**开发者**: Sisyphus
**版本**: 1.0.0
**更新日期**: 2026-01-19
