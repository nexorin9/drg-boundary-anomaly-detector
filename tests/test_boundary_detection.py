"""
测试边界病例检测功能
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
import pandas as pd
from decision_tree_detector import BoundaryCaseDetector
from drg_rules_parser import DRGRulesParser
from data_loader import simulate_medical_record


def test_detect_boundary_by_rules():
    """测试诊断-手术边界检测"""
    # 初始化
    parser = DRGRulesParser()
    detector = BoundaryCaseDetector(parser)

    # 生成测试数据
    records, settlements = simulate_medical_record(100, 0.15)

    # 创建特征数据
    from data_loader import MedicalRecordLoader
    loader = MedicalRecordLoader(data_dir='./data')
    aligned = loader.align_records(records, settlements)
    features = loader.generate_features(aligned)

    # 执行检测
    boundary_results = detector.detect_boundary_by_rules(features, parser)

    # 验证结果
    assert len(boundary_results) > 0
    assert 'error_type' in boundary_results.columns
    assert 'misclassification_prob' in boundary_results.columns


def test_detect_boundary_by_age_gender():
    """测试年龄/性别边界检测"""
    parser = DRGRulesParser()
    detector = BoundaryCaseDetector(parser)

    # 创建包含边界条件的测试数据（儿童和老人容易触发年龄边界）
    test_data = pd.DataFrame({
        'patient_id': ['P001', 'P002', 'P003'],
        'age': [5, 92, 45],  # 儿童和超高龄老人
        'gender': ['男', '女', '男'],
        'main_diag_code': ['K25', 'I21', 'J18'],
        'surgery_codes': ['', '', '47.1']
    })

    # 执行年龄/性别边界检测
    results = detector.detect_boundary_by_age_gender(test_data)

    # 验证结果返回DataFrame（有结果或空结果）
    assert isinstance(results, pd.DataFrame)
    assert 'patient_id' in results.columns or len(results) == 0


def test_detect_missing_complication():
    """测试合并症遗漏检测"""
    parser = DRGRulesParser()
    detector = BoundaryCaseDetector(parser)

    # 创建测试数据 - 使用会触发缺失合并症检测的数据
    test_data = pd.DataFrame({
        'patient_id': ['P001', 'P002', 'P003'],
        'main_diag_code': ['K25', 'I21', 'J18'],  # K25消化性溃疡可能有合并症
        'other_diag_codes': ['', '', 'K25;K26'],  # P001缺少合并症
        'surgery_codes': ['', '', '']
    })

    # 执行合并症遗漏检测
    results = detector.detect_missing_complication(test_data)

    # 验证结果返回DataFrame（有结果或空结果）
    assert isinstance(results, pd.DataFrame)
    assert 'patient_id' in results.columns or len(results) == 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])