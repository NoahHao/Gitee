@echo off
echo ====================================
echo AI订单分析系统 - 快速启动
echo ====================================
echo.

REM 检查Python环境
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python环境，请先安装Python 3.8+
    pause
    exit /b 1
)

echo [1/4] 检查依赖...
pip show requests >nul 2>&1
if errorlevel 1 (
    echo 正在安装依赖...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo [错误] 依赖安装失败
        pause
        exit /b 1
    )
) else (
    echo 依赖已安装
)

echo.
echo [2/4] 检查配置...
if not exist .env (
    echo 复制配置文件...
    copy .env.example .env >nul
    echo 请编辑 .env 文件配置参数
    echo.
) else (
    echo 配置文件已存在
)

echo.
echo [3/4] 初始化数据库...
python main.py init
if errorlevel 1 (
    echo [错误] 数据库初始化失败
    pause
    exit /b 1
)

echo.
echo [4/4] 收集数据...
python main.py collect 7
if errorlevel 1 (
    echo [警告] 数据收集可能失败，这是正常的（使用模拟数据）
)

echo.
echo ====================================
echo 安装完成！
echo ====================================
echo.
echo 可用命令：
echo   python main.py collect        - 收集数据
echo   python main.py vendor [名称]  - 分析厂商
echo   python main.py industry [名称] - 分析行业
echo   python main.py trends         - 分析趋势
echo   python main.py scheduler      - 启动调度器
echo.
pause
