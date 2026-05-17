#!/bin/bash
# DRG 边界病例分析运行脚本
# 用法: ./scripts/run_analysis.sh

set -e

echo "=========================================="
echo "DRG 边界病例错分检测分析"
echo "=========================================="

# 设置工作目录
PROJECT_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_ROOT"

echo ""
echo "[1/4] 检查 Python 环境..."
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "错误: 未找到 Python，请先安装 Python 3.9+"
    exit 1
fi

# 设置数据目录
DATA_DIR="${DATA_DIR:-$PROJECT_ROOT/data}"
OUTPUT_DIR="${OUTPUT_DIR:-$PROJECT_ROOT/output}"

echo ""
echo "[2/4] 安装 Python 依赖..."
pip install -r requirements.txt --quiet

echo ""
echo "[3/4] 运行 Python 引擎分析..."
python3 -m src.cli --data "$DATA_DIR" --output "$OUTPUT_DIR" --verbose

echo ""
echo "[4/4] 分析完成！"
echo "结果保存在: $OUTPUT_DIR"
echo ""
echo "如需重新运行，请执行: $0"
echo "=========================================="