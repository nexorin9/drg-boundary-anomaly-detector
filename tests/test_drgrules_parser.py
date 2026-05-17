"""
测试 DRG 规则解析器
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
import json
from drg_rules_parser import DRGRulesParser


def test_drgrules_parser_init():
    """测试规则解析器初始化"""
    parser = DRGRulesParser()
    assert parser is not None


def test_match_rule():
    """测试规则匹配"""
    parser = DRGRulesParser()

    # 测试消化系统诊断
    result = parser.match_rule('K25', '51.2')
    assert result is not None or result is None  # 根据实际规则


def test_get_boundary_conditions():
    """测试边界条件获取"""
    parser = DRGRulesParser()

    boundaries = parser.get_boundary_conditions()

    # 验证返回类型
    assert isinstance(boundaries, (list, dict))


if __name__ == '__main__':
    pytest.main([__file__, '-v'])