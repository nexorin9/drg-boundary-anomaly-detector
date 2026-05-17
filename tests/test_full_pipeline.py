"""
测试完整分析流程：数据加载→规则解析→边界检测→决策树→风险评分
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
import pandas as pd
import json
import tempfile
from engine import DRGAnalysisEngine
from data_loader import simulate_medical_record, MedicalRecordLoader
from drg_rules_parser import DRGRulesParser
from decision_tree_detector import BoundaryCaseDetector, train_decision_tree, predict_misclassification
from risk_scorer import RiskScorer


def test_full_pipeline():
    """测试完整分析流程"""
    engine = DRGAnalysisEngine(data_dir='./data')

    # 运行完整分析
    results = engine.run_full_analysis(
        generate_data=True,
        num_records=100,
        misclassification_rate=0.15,
        use_decision_tree=True
    )

    # 验证结果包含所有模块输出
    assert 'analysis_info' in results
    assert 'boundary_cases' in results
    assert 'department_risks' in results
    assert 'doctor_risks' in results
    assert 'correction_suggestions' in results

    # 验证边界病例列表
    boundary_cases = results['boundary_cases']
    assert isinstance(boundary_cases, list)

    # 验证边界病例包含必要字段
    if len(boundary_cases) > 0:
        first_case = boundary_cases[0]
        assert 'patient_id' in first_case
        assert 'error_type' in first_case

    # 验证科室/医生排名
    dept_risks = results['department_risks']
    assert isinstance(dept_risks, list)

    doctor_risks = results['doctor_risks']
    assert isinstance(doctor_risks, list)

    # 验证整改建议
    corrections = results['correction_suggestions']
    assert isinstance(corrections, list)


def test_pipeline_modules_independence():
    """测试各模块独立性（数据加载、规则解析、边界检测、决策树、风险评分）"""
    # 1. 数据加载
    loader = MedicalRecordLoader(data_dir='./data')
    records, settlements = simulate_medical_record(50, 0.1)
    aligned = loader.align_records(records, settlements)
    features = loader.generate_features(aligned)

    assert len(features) > 0
    assert 'age_group' in features.columns

    # 2. 规则解析
    parser = DRGRulesParser()
    boundary_conditions = parser.get_boundary_conditions()
    assert boundary_conditions is not None

    # 3. 边界检测
    detector = BoundaryCaseDetector(parser)
    boundary_results = detector.detect_boundary_by_rules(features, parser)

    assert 'error_type' in boundary_results.columns
    assert 'misclassification_prob' in boundary_results.columns

    # 4. 决策树训练（如果有足够的有边界和无边界病例）
    error_mask = boundary_results['error_type'] != 'none'
    if error_mask.sum() > 0 and (~error_mask).sum() > 0:
        feature_cols = ['age', 'gender_code', 'main_diag_category_code',
                       'surgery_count', 'complication_count', 'hospitalization_days']
        X = features[feature_cols].copy()
        y = error_mask.astype(int)

        model, importance = train_decision_tree(X, y, max_depth=5, output_dir='./data')
        assert model is not None

        predictions, probabilities = predict_misclassification(model, X)
        assert len(predictions) == len(X)

    # 5. 风险评分
    scorer = RiskScorer()
    dept_risks = scorer.calculate_department_risk(boundary_results)
    doctor_risks = scorer.calculate_doctor_risk(boundary_results)
    corrections = scorer.generate_correction_suggestion(boundary_results)

    # 验证输出结构（即使为空也要有正确的列）
    assert isinstance(dept_risks, pd.DataFrame)
    assert isinstance(doctor_risks, pd.DataFrame)
    assert isinstance(corrections, pd.DataFrame)


def test_json_and_cli_output_formats():
    """验证输出格式：JSON + CLI 彩色表格"""
    engine = DRGAnalysisEngine(data_dir='./data')

    # 运行分析
    results = engine.run_full_analysis(
        generate_data=True,
        num_records=50,
        misclassification_rate=0.1,
        use_decision_tree=True
    )

    # 验证 JSON 输出
    output_path = './data/test_pipeline_export.json'
    engine.export_results(output_path)

    assert os.path.exists(output_path)

    with open(output_path, 'r', encoding='utf-8') as f:
        exported = json.load(f)

    assert 'boundary_results' in exported
    assert 'department_risks' in exported
    assert 'doctor_risks' in exported
    assert 'correction_suggestions' in exported

    # 验证 CLI 报告输出
    engine.print_report()  # 应该无异常执行


def test_analysis_results_structure():
    """验证分析结果的结构完整性"""
    engine = DRGAnalysisEngine(data_dir='./data')

    results = engine.run_full_analysis(
        generate_data=True,
        num_records=50,
        misclassification_rate=0.15,
        use_decision_tree=True
    )

    # 验证 analysis_info
    info = results['analysis_info']
    assert 'start_time' in info
    assert 'end_time' in info
    assert 'duration_seconds' in info
    assert 'total_records' in info
    assert 'boundary_cases' in info
    assert 'boundary_rate' in info

    # 验证决策树结果
    if 'decision_tree' in info:
        dt_info = info['decision_tree']
        if dt_info.get('model_trained'):
            assert 'feature_importance' in dt_info
            assert 'accuracy' in dt_info


if __name__ == '__main__':
    pytest.main([__file__, '-v'])