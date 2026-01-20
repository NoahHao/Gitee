# yaml模块修复说明

## 问题
```
No module named 'yaml'
```

## 解决方案

### 快速修复
```bash
# 重新安装PyYAML
pip uninstall -y PyYAML
pip install PyYAML

# 验证
python -c "import yaml; print('yaml版本:', yaml.__version__)"
```

### 如果仍然失败，使用镜像源
```bash
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple PyYAML
```

## config.py 正确用法

```python
# ✅ 正确
import yaml

# ❌ 错误
import pyyaml
```

## 验证修复

```bash
cd investment-system
python verify.py
python run.py
```

## 状态

✅ PyYAML 6.0.3 已安装
✅ yaml模块正常工作
✅ 系统运行正常
