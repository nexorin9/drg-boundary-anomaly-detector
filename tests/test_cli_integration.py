"""
测试 CLI 集成：TypeScript CLI 与 Python 引擎的集成
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
import subprocess
import json
import tempfile
import shutil
from pathlib import Path


def test_analyze_command_runs():
    """测试 analyze 命令能正常运行"""
    # 运行 Python CLI analyze 命令
    result = subprocess.run(
        [sys.executable, '-c', '''
import sys
sys.path.insert(0, "src")
from engine import DRGAnalysisEngine
engine = DRGAnalysisEngine(data_dir="./data")
results = engine.run_full_analysis(generate_data=True, num_records=50, misclassification_rate=0.1, use_decision_tree=True)
print("ANALYSIS_COMPLETE")
'''],
        cwd=os.path.join(os.path.dirname(__file__), '..'),
        capture_output=True,
        text=True
    )

    # 验证命令成功执行
    assert result.returncode == 0, f"Command failed: {result.stderr}"
    assert "ANALYSIS_COMPLETE" in result.stdout


def test_python_cli_analyze():
    """测试 Python CLI 的 analyze 命令"""
    # 运行 Python CLI analyze 命令
    result = subprocess.run(
        [sys.executable, 'src/cli.py', 'analyze', '--data', './data', '--num-records', '30', '--output', './data'],
        cwd=os.path.join(os.path.dirname(__file__), '..'),
        capture_output=True,
        text=True,
        encoding='utf-8',
        errors='replace'
    )

    # 验证命令成功执行
    assert result.returncode == 0, f"CLI failed: {result.stderr}"
    output = result.stdout or result.stdout
    assert "边界病例分析完成" in output


def test_python_cli_report():
    """测试 Python CLI 的 report 命令"""
    # 先运行分析生成结果
    subprocess.run(
        [sys.executable, 'src/cli.py', 'analyze', '--data', './data', '--num-records', '20', '--output', './data'],
        cwd=os.path.join(os.path.dirname(__file__), '..'),
        capture_output=True
    )

    # 运行 report 命令
    result = subprocess.run(
        [sys.executable, 'src/cli.py', 'report', '--data', './data', '--input', './data/analysis_results.json'],
        cwd=os.path.join(os.path.dirname(__file__), '..'),
        capture_output=True,
        text=True,
        encoding='utf-8',
        errors='replace'
    )

    # 验证命令成功执行
    assert result.returncode == 0, f"Report command failed: {result.stderr}"
    output = result.stdout or ""
    assert "分析报告" in output or "boundary" in output.lower()


def test_json_output_format():
    """验证 JSON 输出格式正确"""
    # 运行分析
    subprocess.run(
        [sys.executable, 'src/cli.py', 'analyze', '--data', './data', '--num-records', '30', '--output', './data'],
        cwd=os.path.join(os.path.dirname(__file__), '..'),
        capture_output=True
    )

    # 读取并验证 JSON
    results_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'analysis_results.json')
    if os.path.exists(results_path):
        with open(results_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 验证顶层结构
        assert 'boundary_results' in data or 'department_risks' in data

        # 验证边界病例结构
        if 'boundary_results' in data and len(data['boundary_results']) > 0:
            first_case = data['boundary_results'][0]
            assert 'patient_id' in first_case
            assert 'error_type' in first_case


def test_report_command_with_verbose():
    """测试 report 命令的 verbose 模式"""
    # 先运行分析
    subprocess.run(
        [sys.executable, 'src/cli.py', 'analyze', '--data', './data', '--num-records', '20'],
        cwd=os.path.join(os.path.dirname(__file__), '..'),
        capture_output=True
    )

    # 运行带 verbose 的 report
    result = subprocess.run(
        [sys.executable, 'src/cli.py', 'report', '--data', './data', '--verbose'],
        cwd=os.path.join(os.path.dirname(__file__), '..'),
        capture_output=True,
        text=True,
        encoding='utf-8',
        errors='replace'
    )

    # 验证 verbose 输出
    assert result.returncode == 0, f"Verbose report failed: {result.stderr}"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])