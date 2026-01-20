#!/usr/bin/env python3
"""测试yaml模块"""

import sys
import io

# 设置UTF-8编码输出（Windows）
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

print("=" * 60)
print("YAML模块测试")
print("=" * 60)

print("\nPython版本:", sys.version)
print("Python路径:", sys.executable)

print("\n1. 测试 import yaml...")
try:
    import yaml
    print("   ✓ 成功导入yaml模块")
    print("   ✓ yaml版本:", yaml.__version__)
    print("   ✓ yaml路径:", yaml.__file__)
except ImportError as e:
    print("   ✗ 导入失败:", e)
    sys.exit(1)

print("\n2. 测试 yaml.safe_load...")
try:
    test_yaml = "key: value\nnumber: 123"
    data = yaml.safe_load(test_yaml)
    print("   ✓ safe_load成功")
    print("   解析结果:", data)
except Exception as e:
    print("   ✗ safe_load失败:", e)
    sys.exit(1)

print("\n3. 测试读取config.yaml...")
try:
    import os
    config_path = os.path.join('config', 'config.yaml')
    if os.path.exists(config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = yaml.safe_load(f)
        print("   ✓ 成功读取config.yaml")
        print("   配置键:", list(config_data.keys()))
    else:
        print("   ✗ config.yaml文件不存在")
except Exception as e:
    print("   ✗ 读取失败:", e)
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
