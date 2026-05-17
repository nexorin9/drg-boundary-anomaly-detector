@echo off
rem DRG 边界病例分析运行脚本 (Windows)
rem 用法: run_analysis.bat

echo ==========================================
echo DRG 边界病例错分检测分析
echo ==========================================

rem 设置工作目录
set PROJECT_ROOT=%~dp0..
cd /d "%PROJECT_ROOT%"

echo.
echo [1/4] 检查 Python 环境...
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到 Python，请先安装 Python 3.9+
    exit /b 1
)

rem 设置数据目录
set DATA_DIR=%PROJECT_ROOT%\data
set OUTPUT_DIR=%PROJECT_ROOT%\output

echo.
echo [2/4] 安装 Python 依赖...
pip install -r requirements.txt --quiet

echo.
echo [3/4] 运行 Python 引擎分析...
python -m src.cli --data "%DATA_DIR%" --output "%OUTPUT_DIR%" --verbose

echo.
echo [4/4] 分析完成！
echo 结果保存在: %OUTPUT_DIR%
echo.
echo ==========================================
echo 如需重新运行，请执行: %0
echo ==========================================