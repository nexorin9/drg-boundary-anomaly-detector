"""
测试风险评分器
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
import pandas as pd
from risk_scorer import RiskScorer


def test_risk_scorer_init():
    """测试风险评分器初始化"""
    scorer = RiskScorer()
    assert scorer is not None


def test_calculate_department_risk():
    """测试科室风险计算"""
    scorer = RiskScorer()

    # 创建测试数据
    boundary_results = pd.DataFrame({
        'patient_id': ['P001', 'P002', 'P003', 'P004', 'P005'],
        'department': ['消化内科', '消化内科', '神经内科', '神经内科', '骨科'],
        'error_type': ['none', 'surgery_unexpected', 'none', 'no_rule_match', 'no_rule_match'],
        'misclassification_prob': [0.1, 0.8, 0.2, 0.9, 0.85]
    })

    dept_risks = scorer.calculate_department_risk(boundary_results)

    assert len(dept_risks) > 0
    assert 'department' in dept_risks.columns
    assert 'misclassification_rate' in dept_risks.columns


def test_calculate_doctor_risk():
    """测试医生风险计算"""
    scorer = RiskScorer()

    # 创建测试数据
    boundary_results = pd.DataFrame({
        'patient_id': ['P001', 'P002', 'P003', 'P004'],
        'department': ['消化内科', '消化内科', '神经内科', '神经内科'],
        'doctor': ['张医生', '张医生', '李医生', '王医生'],
        'error_type': ['none', 'surgery_unexpected', 'none', 'no_rule_match'],
        'misclassification_prob': [0.1, 0.8, 0.2, 0.9]
    })

    doctor_risks = scorer.calculate_doctor_risk(boundary_results)

    assert len(doctor_risks) > 0
    assert 'doctor' in doctor_risks.columns


def test_generate_correction_suggestion():
    """测试整改建议生成"""
    scorer = RiskScorer()

    # 创建测试数据
    boundary_results = pd.DataFrame({
        'patient_id': ['P001', 'P002'],
        'department': ['消化内科', '消化内科'],
        'error_type': ['surgery_unexpected', 'no_rule_match'],
        'misclassification_prob': [0.8, 0.9]
    })

    suggestions = scorer.generate_correction_suggestion(boundary_results)

    assert isinstance(suggestions, pd.DataFrame)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])