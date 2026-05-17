"""
测试主分析引擎
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
import json
from engine import DRGAnalysisEngine


def test_engine_initialization():
    """测试引擎初始化"""
    engine = DRGAnalysisEngine(data_dir='./data')
    assert engine is not None
    assert engine.data_dir == './data'


def test_run_full_analysis():
    """测试完整分析流程"""
    engine = DRGAnalysisEngine(data_dir='./data')

    results = engine.run_full_analysis(
        generate_data=True,
        num_records=100,
        misclassification_rate=0.15,
        use_decision_tree=True
    )

    # 检查结果结构
    assert 'analysis_info' in results
    assert 'boundary_cases' in results
    assert 'department_risks' in results
    assert 'doctor_risks' in results
    assert 'correction_suggestions' in results

    # 检查分析信息
    info = results['analysis_info']
    assert info['total_records'] == 100
    assert 'boundary_cases' in info
    assert 'boundary_rate' in info


def test_export_results():
    """测试结果导出"""
    engine = DRGAnalysisEngine(data_dir='./data')

    # 运行分析
    engine.run_full_analysis(generate_data=True, num_records=50, misclassification_rate=0.1)

    # 导出结果
    output_path = './data/test_export.json'
    result_path = engine.export_results(output_path)

    assert os.path.exists(result_path)

    # 验证导出内容
    with open(result_path, 'r', encoding='utf-8') as f:
        exported = json.load(f)

    assert 'boundary_results' in exported
    assert 'department_risks' in exported


def test_load_results():
    """测试结果加载"""
    engine = DRGAnalysisEngine(data_dir='./data')

    # 确保有结果文件
    if not os.path.exists('./data/test_export.json'):
        engine.run_full_analysis(generate_data=True, num_records=30)
        engine.export_results('./data/test_export.json')

    # 加载结果
    results = engine.load_results('./data/test_export.json')

    assert 'boundary_results' in results or 'department_risks' in results


if __name__ == '__main__':
    pytest.main([__file__, '-v'])