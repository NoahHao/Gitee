@echo off
echo 正在运行数据收集...
python main.py collect 7

echo.
echo 正在分析TOP厂商...
python main.py vendor "华为技术有限公司" 365

echo.
echo 正在分析行业...
python main.py industry "政府" 365

echo.
echo 正在分析趋势...
python main.py trends 90

echo.
echo 运行完成！
pause
