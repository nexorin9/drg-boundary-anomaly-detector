"""
DRG 规则解析引擎
解析 ADRG 分组规则，支持主诊断+手术操作 → ADRG 映射
"""

import json
import os
from typing import Optional, List, Dict, Tuple


class DRGRulesParser:
    """DRG 规则解析器"""

    def __init__(self, rules_file: Optional[str] = None):
        self.rules = {}
        if rules_file and os.path.exists(rules_file):
            self.load_rules(rules_file)
        else:
            self._init_default_rules()

    def _init_default_rules(self):
        """初始化默认规则（简化版 ADRG 规则）"""
        self.rules = {
            "MDC_FG1": {
                "name": "消化系统疾病及功能障碍",
                "adrg_groups": {
                    "ADRG_G1": {
                        "name": "胃大切手术",
                        "conditions": {
                            "main_diag_prefix": ["K25", "K26", "K27"],
                            "surgery_required": True,
                            "surgery_codes": ["51.2", "45.6", "45.8"]
                        },
                        "description": "主要诊断为消化性溃疡且有胃切除相关手术"
                    },
                    "ADRG_G2": {
                        "name": "消化系统保守治疗",
                        "conditions": {
                            "main_diag_prefix": ["K25", "K26", "K27", "K29", "K30"],
                            "surgery_required": False
                        },
                        "description": "消化系统疾病，无手术操作"
                    },
                    "ADRG_G3": {
                        "name": "阑尾切除手术",
                        "conditions": {
                            "main_diag_prefix": ["K35", "K36", "K37"],
                            "surgery_required": True,
                            "surgery_codes": ["47.1", "47.2"]
                        },
                        "description": "阑尾疾病且有阑尾切除手术"
                    }
                }
            },
            "MDC_FG2": {
                "name": "神经系统疾病及功能障碍",
                "adrg_groups": {
                    "ADRG_N1": {
                        "name": "颅内手术",
                        "conditions": {
                            "main_diag_prefix": ["I60", "I61", "I62", "I63", "I64"],
                            "surgery_required": True,
                            "surgery_codes": ["01.2", "01.4", "01.5"]
                        },
                        "description": "脑血管病且有颅内手术"
                    },
                    "ADRG_N2": {
                        "name": "神经系统保守治疗",
                        "conditions": {
                            "main_diag_prefix": ["I60", "I61", "I63", "I64", "G40", "G41"],
                            "surgery_required": False
                        },
                        "description": "神经系统疾病，无手术操作"
                    }
                }
            },
            "MDC_FG3": {
                "name": "心血管系统疾病及功能障碍",
                "adrg_groups": {
                    "ADRG_C1": {
                        "name": "心脏手术",
                        "conditions": {
                            "main_diag_prefix": ["I21", "I22", "I25"],
                            "surgery_required": True,
                            "surgery_codes": ["36.1", "36.2", "35.2"]
                        },
                        "description": "缺血性心脏病且有心脏手术"
                    },
                    "ADRG_C2": {
                        "name": "心血管介入治疗",
                        "conditions": {
                            "main_diag_prefix": ["I21", "I22", "I25"],
                            "surgery_required": True,
                            "surgery_codes": ["00.6", "36.0", "36.6"]
                        },
                        "description": "缺血性心脏病且有介入治疗"
                    },
                    "ADRG_C3": {
                        "name": "心血管保守治疗",
                        "conditions": {
                            "main_diag_prefix": ["I10", "I11", "I20", "I21", "I25", "I50"],
                            "surgery_required": False
                        },
                        "description": "心血管疾病，无手术操作"
                    }
                }
            },
            "MDC_FG4": {
                "name": "呼吸系统疾病及功能障碍",
                "adrg_groups": {
                    "ADRG_R1": {
                        "name": "肺部手术",
                        "conditions": {
                            "main_diag_prefix": ["J18", "J40", "J41", "J42", "J43", "J44", "J45"],
                            "surgery_required": True,
                            "surgery_codes": ["32.1", "32.4", "32.5"]
                        },
                        "description": "肺部疾病且有肺切除手术"
                    },
                    "ADRG_R2": {
                        "name": "呼吸系统保守治疗",
                        "conditions": {
                            "main_diag_prefix": ["J18", "J40", "J44", "J45", "J46"],
                            "surgery_required": False
                        },
                        "description": "呼吸系统疾病，无手术操作"
                    }
                }
            },
            "MDC_FG5": {
                "name": "泌尿系统疾病及功能障碍",
                "adrg_groups": {
                    "ADRG_U1": {
                        "name": "泌尿系统手术",
                        "conditions": {
                            "main_diag_prefix": ["N10", "N11", "N12", "N20", "N21", "N39"],
                            "surgery_required": True,
                            "surgery_codes": ["55.1", "55.2", "55.4"]
                        },
                        "description": "泌尿系统疾病且有泌尿系统手术"
                    },
                    "ADRG_U2": {
                        "name": "泌尿系统保守治疗",
                        "conditions": {
                            "main_diag_prefix": ["N10", "N11", "N20", "N30", "N39"],
                            "surgery_required": False
                        },
                        "description": "泌尿系统疾病，无手术操作"
                    }
                }
            }
        }

    def load_rules(self, filepath: str):
        """从 JSON 文件加载规则"""
        with open(filepath, "r", encoding="utf-8") as f:
            self.rules = json.load(f)

    def save_rules(self, filepath: str):
        """保存规则到 JSON 文件"""
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.rules, f, ensure_ascii=False, indent=2)

    def match_rule(self, main_diag_code: str, surgery_codes: str) -> Optional[Dict]:
        """
        匹配 DRG 规则

        Args:
            main_diag_code: 主诊断编码
            surgery_codes: 手术编码列表（分号分隔）

        Returns:
            匹配的 ADRG 组信息，若无匹配返回 None
        """
        surgery_list = []
        if surgery_codes and str(surgery_codes).strip():
            surgery_list = str(surgery_codes).split(";")

        for mdc_key, mdc_data in self.rules.items():
            for adrg_key, adrg_info in mdc_data["adrg_groups"].items():
                conditions = adrg_info["conditions"]

                # 检查主诊断是否匹配
                diag_prefix = conditions.get("main_diag_prefix", [])
                diag_match = any(main_diag_code.startswith(p) for p in diag_prefix)

                if not diag_match:
                    continue

                # 检查手术要求
                if conditions.get("surgery_required", False):
                    # 需要手术
                    required_surgeries = conditions.get("surgery_codes", [])
                    has_surgery = any(s in surgery_list for s in required_surgeries)
                    if not has_surgery:
                        continue
                else:
                    # 不需要手术（保守治疗）
                    if surgery_list:  # 有手术但应该保守治疗
                        continue

                # 匹配成功
                return {
                    "mdc": mdc_key,
                    "mdc_name": mdc_data["name"],
                    "adrg": adrg_key,
                    "adrg_name": adrg_info["name"],
                    "description": adrg_info["description"]
                }

        return None

    def get_boundary_conditions(self) -> List[Dict]:
        """
        获取分组边界条件列表

        Returns:
            边界条件列表
        """
        boundaries = []

        for mdc_key, mdc_data in self.rules.items():
            for adrg_key, adrg_info in mdc_data["adrg_groups"].items():
                conditions = adrg_info["conditions"]

                boundary = {
                    "mdc": mdc_key,
                    "adrg": adrg_key,
                    "name": adrg_info["name"],
                    "description": adrg_info["description"],
                    "surgery_required": conditions.get("surgery_required", False),
                    "main_diag_prefixes": conditions.get("main_diag_prefix", []),
                    "surgery_codes": conditions.get("surgery_codes", [])
                }
                boundaries.append(boundary)

        return boundaries

    def get_all_mdc(self) -> List[str]:
        """获取所有 MDC 分类"""
        return list(self.rules.keys())

    def get_adrg_for_mdc(self, mdc: str) -> List[str]:
        """获取指定 MDC 下的所有 ADRG 组"""
        if mdc in self.rules:
            return list(self.rules[mdc]["adrg_groups"].keys())
        return []


if __name__ == "__main__":
    # 测试规则解析
    parser = DRGRulesParser()

    # 测试匹配
    test_cases = [
        ("K25", "51.2", "消化性溃疡 + 胃切除"),
        ("K25", "", "消化性溃疡 + 无手术"),
        ("I21", "36.1", "心梗 + 心脏手术"),
        ("I21", "", "心梗 + 无手术"),
        ("I60", "01.2", "脑出血 + 颅内手术"),
        ("I60", "", "脑出血 + 无手术"),
    ]

    print("DRG 规则匹配测试:")
    print("-" * 60)
    for diag, surgery, desc in test_cases:
        result = parser.match_rule(diag, surgery)
        print(f"{desc}: {result}")

    # 输出边界条件
    print("\n边界条件:")
    boundaries = parser.get_boundary_conditions()
    for b in boundaries:
        print(f"  {b['mdc']}/{b['adrg']}: {b['name']} (手术要求={b['surgery_required']})")

    # 保存默认规则
    os.makedirs("drg-boundary-anomaly-detector/data", exist_ok=True)
    parser.save_rules("drg-boundary-anomaly-detector/data/drg_rules.json")
    print("\n规则已保存到 data/drg_rules.json")