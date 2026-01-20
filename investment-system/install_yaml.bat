@echo off
REM YAML模块修复脚本

echo ============================================================
echo YAML模块修复工具
echo ============================================================
echo.

echo [1/4] 检查Python环境...
python --version
if errorlevel 1 (
    echo 错误: Python未安装或不在PATH中
    pause
    exit /b 1
)

echo.
echo [2/4] 卸载现有的PyYAML（如果有）...
pip uninstall -y PyYAML 2>nul

echo.
echo [3/4] 安装PyYAML...
pip install PyYAML
if errorlevel 1 (
    echo.
    echo 安装失败！尝试使用镜像源...
    pip install -i https://pypi.tuna.tsinghua.edu.cn/simple PyYAML
    if errorlevel 1 (
        echo.
        echo 安装仍然失败！
        echo 请手动执行: pip install PyYAML
        pause
        exit /b 1
    )
)

echo.
echo [4/4] 验证安装...
python -c "import yaml; print('yaml版本:', yaml.__version__); print('yaml路径:', yaml.__file__)"
if errorlevel 1 (
    echo.
    echo 验证失败！yaml模块无法导入
    pause
    exit /b 1
)

echo.
echo ============================================================
echo YAML模块安装成功！
echo ============================================================
echo.
echo 现在可以运行以下命令测试系统:
echo   python main.py
echo   python run.py
echo   python test_yaml.py
echo.
pause
