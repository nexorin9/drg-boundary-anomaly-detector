"""
测试数据加载模块
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
import pandas as pd
from data_loader import MedicalRecordLoader, simulate_medical_record


def test_simulate_medical_record():
    """测试模拟数据生成"""
    records, settlements = simulate_medical_record(100, 0.15)

    assert len(records) == 100
    assert len(settlements) == 100

    # 检查必要字段
    required_fields = ['patient_id', 'age', 'gender', 'department', 'main_diag_code']
    for field in required_fields:
        assert field in records.columns, f"Missing field: {field}"

    # 检查 settlement 必要字段
    assert 'patient_id' in settlements.columns
    assert 'actual_drg_code' in settlements.columns

    # 检查数据对齐
    assert set(records['patient_id']) == set(settlements['patient_id'])


def test_medical_record_loader():
    """测试数据加载器"""
    loader = MedicalRecordLoader(data_dir='./data')

    # 生成测试数据
    records, settlements = simulate_medical_record(50, 0.1)

    # 保存到临时文件
    os.makedirs('./data', exist_ok=True)
    records.to_csv('./data/test_medical_records.csv', index=False, encoding='utf-8-sig')
    settlements.to_csv('./data/test_insurance_settlements.csv', index=False, encoding='utf-8-sig')

    # 测试加载
    loaded = loader.load_csv('test_medical_records.csv')
    assert len(loaded) == 50

    # 测试对齐
    aligned = loader.align_records(loaded, settlements)
    assert len(aligned) == 50


def test_generate_features():
    """测试特征生成"""
    loader = MedicalRecordLoader(data_dir='./data')
    records, settlements = simulate_medical_record(20, 0.1)

    aligned = loader.align_records(records, settlements)
    features = loader.generate_features(aligned)

    # 检查特征列
    assert 'age_group' in features.columns
    assert 'gender_code' in features.columns
    assert 'main_diag_category' in features.columns
    assert 'surgery_count' in features.columns


if __name__ == '__main__':
    pytest.main([__file__, '-v'])