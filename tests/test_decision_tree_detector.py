"""
测试决策树检测器
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
import pandas as pd
import numpy as np
from decision_tree_detector import BoundaryCaseDetector, train_decision_tree, predict_misclassification


def test_boundary_case_detector():
    """测试边界病例检测器初始化"""
    from drg_rules_parser import DRGRulesParser

    parser = DRGRulesParser()
    detector = BoundaryCaseDetector(parser)
    assert detector is not None


def test_decision_tree_training():
    """测试决策树训练"""
    # 创建测试数据
    np.random.seed(42)
    X = pd.DataFrame({
        'age': np.random.randint(1, 90, 100),
        'gender_code': np.random.randint(0, 2, 100),
        'main_diag_category_code': np.random.randint(0, 5, 100),
        'surgery_count': np.random.randint(0, 3, 100),
        'complication_count': np.random.randint(0, 5, 100),
        'hospitalization_days': np.random.randint(1, 30, 100)
    })
    y = (X['age'] > 60).astype(int)  # 简单标签

    model, importance = train_decision_tree(X, y, max_depth=5, output_dir='./data')

    assert model is not None
    assert importance is not None
    assert len(importance) == 6


def test_predict_misclassification():
    """测试错分预测"""
    np.random.seed(42)
    X = pd.DataFrame({
        'age': np.random.randint(1, 90, 50),
        'gender_code': np.random.randint(0, 2, 50),
        'main_diag_category_code': np.random.randint(0, 5, 50),
        'surgery_count': np.random.randint(0, 3, 50),
        'complication_count': np.random.randint(0, 5, 50),
        'hospitalization_days': np.random.randint(1, 30, 50)
    })
    y = (X['age'] > 60).astype(int)

    model, _ = train_decision_tree(X, y, max_depth=5, output_dir='./data')
    predictions, probabilities = predict_misclassification(model, X)

    assert len(predictions) == 50
    assert len(probabilities) == 50


if __name__ == '__main__':
    pytest.main([__file__, '-v'])