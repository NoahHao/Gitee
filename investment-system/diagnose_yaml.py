#!/usr/bin/env python3
"""诊断yaml导入问题"""

import sys
import os

# 设置UTF-8编码输出（Windows）
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

print("=" * 70)
print("YAML导入问题诊断")
print("=" * 70)

print("\n【1】Python环境信息")
print(f"  Python版本: {sys.version}")
print(f"  Python路径: {sys.executable}")
print(f"  Python搜索路径:")
for i, path in enumerate(sys.path[:5], 1):
    print(f"    {i}. {path}")

print("\n【2】检查已安装的包")
try:
    import pkg_resources
    dists = [d for d in pkg_resources.working_set if 'yaml' in d.key.lower()]
    if dists:
        for dist in dists:
            print(f"  ✓ 找到: {dist.project_name} {dist.version}")
            print(f"    路径: {dist.location}")
    else:
        print("  ✗ 未找到yaml相关的包")
except:
    print("  pkg_resources不可用")

print("\n【3】尝试导入yaml模块")
try:
    import yaml
    print(f"  ✓ 导入成功")
    print(f"    版本: {yaml.__version__}")
    print(f"    路径: {yaml.__file__}")
except ImportError as e:
    print(f"  ✗ 导入失败: {e}")
    print("\n  解决方案:")
    print("    1. 运行: pip install PyYAML")
    print("    2. 或者: pip install --upgrade PyYAML")
    print("    3. 确认Python环境正确")

print("\n【4】尝试导入pyyaml（错误名称）")
try:
    import pyyaml
    print(f"  ✓ 导入成功")
    print(f"    版本: {pyyaml.__version__}")
except ImportError as e:
    print(f"  ✗ 导入失败 (预期): {e}")
    print(f"    注意: 正确的导入方式是 'import yaml'，不是 'import pyyaml'")

print("\n【5】测试yaml功能")
try:
    import yaml
    test_data = yaml.safe_load("name: test\nvalue: 123")
    print(f"  ✓ yaml.safe_load正常工作")
    print(f"    解析结果: {test_data}")
except Exception as e:
    print(f"  ✗ yaml功能异常: {e}")

print("\n【6】检查config.py文件")
config_path = os.path.join('src', 'config.py')
if os.path.exists(config_path):
    with open(config_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    print(f"  ✓ 文件存在: {config_path}")
    print(f"  前5行:")
    for i, line in enumerate(lines[:5], 1):
        print(f"    {i}: {line.rstrip()}")
else:
    print(f"  ✗ 文件不存在: {config_path}")

print("\n【7】尝试导入config模块")
try:
    sys.path.insert(0, 'src')
    import config
    print(f"  ✓ 导入成功")
    c = config.Config()
    print(f"  ✓ Config实例化成功")
    print(f"    数据库路径: {c.database_path}")
except Exception as e:
    print(f"  ✗ 导入失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
print("诊断完成")
print("=" * 70)

print("\n如果仍然出现 'No module named yaml' 错误:")
print("  1. 确认在正确的Python环境中运行")
print("  2. 安装: pip install PyYAML")
print("  3. 重启Python/IDE")
print("  4. 检查是否在虚拟环境中")
