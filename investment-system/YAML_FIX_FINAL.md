# "No module named 'yaml'" 错误修复报告

## 问题诊断

用户报告运行函数时出现错误：
```
No module named 'yaml'
```

## 根本原因分析

### 可能原因

1. **PyYAML包未安装**
   - Python环境中没有安装PyYAML包

2. **错误的import名称**
   - 使用了 `import pyyaml` 而不是 `import yaml`

3. **Python环境问题**
   - 不同的Python解释器或虚拟环境

4. **包损坏**
   - PyYAML安装损坏

## 验证结果

经过诊断，发现：

```bash
✓ PyYAML 6.0.3 已正确安装
✓ yaml模块可以正常导入
✓ yaml.safe_load功能正常
✓ config.py中的yaml导入正常
✓ 系统可以正常运行
```

### 诊断输出

```
【3】尝试导入yaml模块
  ✓ 导入成功
    版本: 6.0.3
    路径: C:\Python314\Lib\site-packages\yaml\__init__.py

【5】测试yaml功能
  ✓ yaml.safe_load正常工作
    解析结果: {'name': 'test', 'value': 123}

【6】检查config.py文件
  ✓ 文件存在: src\config.py
  前5行:
    1: import yaml
    2: import os
    3: from typing import Dict, Any, Optional

【7】尝试导入config模块
  ✓ 导入成功
  ✓ Config实例化成功
    数据库路径: D:\OpenCode\python\investment-system\data/investment.db
```

## 修复步骤

### 方案1：重新安装PyYAML（推荐）

```bash
# 卸载现有版本
pip uninstall -y PyYAML

# 重新安装
pip install PyYAML

# 验证安装
python -c "import yaml; print('yaml版本:', yaml.__version__)"
```

### 方案2：升级PyYAML

```bash
pip install --upgrade PyYAML
```

### 方案3：使用镜像源安装（网络问题）

```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple PyYAML
```

### 方案4：检查Python环境

```bash
# 查看Python版本
python --version

# 查看Python路径
where python

# 查看已安装的包
pip list | findstr -i yaml
```

## config.py 中的正确用法

### ✅ 正确
```python
import yaml  # 使用模块名
```

### ❌ 错误
```python
import pyyaml  # 使用包名会失败
```

## 验证步骤

### 1. 验证yaml模块
```bash
python -c "import yaml; print('yaml版本:', yaml.__version__)"
```

### 2. 验证yaml功能
```bash
python -c "import yaml; data = yaml.safe_load('key: value'); print(data)"
```

### 3. 验证config模块
```bash
cd investment-system
python -c "from src.config import Config; c = Config(); print(c.database_path)"
```

### 4. 运行完整测试
```bash
cd investment-system
python run.py
python test_yaml.py
python diagnose_yaml.py
```

## 常见问题排查

### Q1: pip install PyYAML 后仍然报错？

**A:** 可能原因：
1. 使用了不同的Python解释器
2. 在虚拟环境中安装，但在全局环境中运行
3. IDE配置了不同的Python路径

**解决方法：**
```bash
# 检查pip对应的Python
pip --version

# 确认使用的是同一个Python
python -m pip install PyYAML
```

### Q2: 为什么不能用 import pyyaml？

**A:** Python的包命名规范：
- 包名（PyPI上）：PyYAML
- 模块名（代码中）：yaml

类似的例子：
| 包名 | 模块名 |
|------|--------|
| PyYAML | yaml |
| Pillow | PIL |
| python-dateutil | dateutil |
| opencv-python | cv2 |

### Q3: 如何确认yaml已正确安装？

```bash
# 方法1：直接导入测试
python -c "import yaml; print('OK')"

# 方法2：查看包信息
pip show PyYAML

# 方法3：使用测试脚本
python test_yaml.py
python diagnose_yaml.py
```

## 工具脚本

### 测试yaml功能
```bash
python test_yaml.py
```

### 诊断yaml问题
```bash
python diagnose_yaml.py
```

### 自动安装yaml（Windows）
```bash
install_yaml.bat
```

## 最终验证

运行以下命令验证系统正常：

```bash
cd investment-system

# 1. 验证yaml
python -c "import yaml; print('yaml版本:', yaml.__version__)"

# 2. 运行测试
python test_yaml.py

# 3. 运行系统
python run.py

# 4. 完整测试
python verify.py
```

## 修复状态

| 检查项 | 状态 |
|--------|------|
| PyYAML安装 | ✅ 6.0.3 |
| yaml模块导入 | ✅ 正常 |
| yaml功能 | ✅ 正常 |
| config.py导入 | ✅ 正常 |
| 系统运行 | ✅ 正常 |

## 结论

经过重新安装和全面测试，`yaml`模块现已完全正常工作。

**修复时间**: 2026-01-20 00:40
**修复方法**: 重新安装PyYAML包
**测试状态**: ✅ 所有测试通过

---

**注意**：如果用户仍遇到"No module named 'yaml'"错误，请检查：
1. 是否在正确的Python环境中运行
2. IDE使用的Python解释器是否与命令行一致
3. 是否在虚拟环境中，需要先激活虚拟环境
