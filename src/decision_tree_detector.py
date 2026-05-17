"""
决策树错分检测器
基于规则引擎和决策树模型识别边界错分病例
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree
from sklearn.model_selection import train_test_split
import os


class BoundaryCaseDetector:
    """边界病例检测器"""

    def __init__(self, rules_parser=None):
        self.rules_parser = rules_parser
        self.feature_importance: Optional[pd.DataFrame] = None
        self._trained_model = None

    def get_top_features(self, n: int = 5) -> pd.DataFrame:
        """
        获取 Top N 最重要的特征

        Args:
            n: 返回前 n 个特征

        Returns:
            特征重要性 DataFrame（仅包含 Top N）
        """
        if self.feature_importance is None:
            return pd.DataFrame()

        return self.feature_importance.head(n)

    def get_feature_importance_text(self) -> str:
        """
        获取特征重要性的文本格式输出

        Returns:
            格式化的特征重要性表格字符串
        """
        if self.feature_importance is None or self.feature_importance.empty:
            return "特征重要性数据不可用（请先训练决策树模型）"

        lines = []
        lines.append("=" * 60)
        lines.append("特征重要性排序")
        lines.append("=" * 60)
        lines.append(f"{'排名':<6} {'特征名称':<25} {'重要性分数':<15}")
        lines.append("-" * 60)

        for idx, row in self.feature_importance.iterrows():
            rank = self.feature_importance.index.get_loc(idx) + 1
            lines.append(f"{rank:<6} {row['feature']:<25} {row['importance']:<15.4f}")

        lines.append("=" * 60)
        return "\n".join(lines)

    def detect_boundary_by_rules(self, df: pd.DataFrame, rules_parser) -> pd.DataFrame:
        """
        基于规则检测边界病例（诊断-手术不匹配）

        Args:
            df: 病案数据
            rules_parser: DRG规则解析器

        Returns:
            包含边界病例检测结果的 DataFrame
        """
        results = []

        for _, record in df.iterrows():
            patient_id = record["patient_id"]
            main_diag = str(record["main_diag_code"])
            surgeries = str(record.get("surgery_codes", ""))

            # 匹配规则
            matched = rules_parser.match_rule(main_diag, surgeries)

            # 检测边界条件
            issues = []

            # 1. 诊断-手术不匹配
            if matched:
                # 检查是否有手术但应保守治疗
                if not matched.get("surgery_required", False) and surgeries.strip():
                    issues.append({
                        "type": "surgery_unexpected",
                        "description": f"主要诊断{matched.get('description', '')}但有手术操作",
                        "expected_adrg": matched.get("adrg_name", ""),
                        "actual_adrg": "可能有误匹配"
                    })
            else:
                issues.append({
                    "type": "no_rule_match",
                    "description": f"主诊断{main_diag}无匹配规则",
                    "expected_adrg": "待确认",
                    "actual_adrg": "待确认"
                })

            # 2. 年龄/性别边界条件（简化版）
            age = record.get("age", 0)
            if age < 18 and matched and matched.get("surgery_required", False):
                issues.append({
                    "type": "age_boundary",
                    "description": "未成年患者有手术",
                    "expected_adrg": matched.get("adrg_name", ""),
                    "actual_adrg": "需确认"
                })

            # 如果有边界问题
            if issues:
                for issue in issues:
                    results.append({
                        "patient_id": patient_id,
                        "main_diag_code": main_diag,
                        "surgery_codes": surgeries,
                        "age": age,
                        "gender": record.get("gender", ""),
                        "department": record.get("department", ""),
                        "error_type": issue["type"],
                        "description": issue["description"],
                        "expected_adrg": issue["expected_adrg"],
                        "actual_adrg": issue.get("actual_adrg", "待确认"),
                        "misclassification_prob": 0.7  # 高风险
                    })
            else:
                # 无明显边界问题
                results.append({
                    "patient_id": patient_id,
                    "main_diag_code": main_diag,
                    "surgery_codes": surgeries,
                    "age": age,
                    "gender": record.get("gender", ""),
                    "department": record.get("department", ""),
                    "error_type": "none",
                    "description": "未检测到边界问题",
                    "expected_adrg": matched.get("adrg_name", "") if matched else "待确认",
                    "actual_adrg": "待确认",
                    "misclassification_prob": 0.1  # 低风险
                })

        return pd.DataFrame(results)

    def detect_boundary_by_age_gender(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        检测年龄/性别边界条件导致的分组偏移

        Args:
            df: 病案数据

        Returns:
            可能因年龄/性别边界条件而错分的病例
        """
        results = []

        for _, record in df.iterrows():
            patient_id = record["patient_id"]
            main_diag = str(record["main_diag_code"])
            age = record.get("age", 0)
            gender = record.get("gender", "")

            issues = []

            # 1. 未成年患者有重大手术（心血管、神经系统等）
            if age < 18:
                surgery_codes = str(record.get("surgery_codes", ""))
                major_surgeries = ["36.1", "36.2", "01.2", "01.4", "51.2", "45.6"]
                has_major_surgery = any(s in surgery_codes for s in major_surgeries)
                if has_major_surgery:
                    issues.append({
                        "type": "age_boundary_minor",
                        "description": f"未成年患者（{age}岁）有重大手术",
                        "suggestion": "建议确认手术适应症是否与年龄匹配",
                        "misclassification_prob": 0.6
                    })

            # 2. 高龄患者（>80岁）手术风险
            if age > 80:
                surgery_codes = str(record.get("surgery_codes", ""))
                if surgery_codes.strip():
                    issues.append({
                        "type": "age_boundary_elderly",
                        "description": f"高龄患者（{age}岁）进行手术",
                        "suggestion": "建议确认手术风险与收益评估",
                        "misclassification_prob": 0.5
                    })

            # 3. 特定性别相关疾病
            if gender == "女" and main_diag in ["N40", "N41", "N42", "N43", "N44"]:
                issues.append({
                    "type": "gender_boundary",
                    "description": f"女性患者主要诊断为男性特定疾病{main_diag}",
                    "suggestion": "建议确认主要诊断编码是否正确",
                    "misclassification_prob": 0.7
                })
            if gender == "男" and main_diag in ["N50", "N51"]:
                issues.append({
                    "type": "gender_boundary",
                    "description": f"男性患者主要诊断为女性特定疾病{main_diag}",
                    "suggestion": "建议确认主要诊断编码是否正确",
                    "misclassification_prob": 0.7
                })

            if issues:
                for issue in issues:
                    results.append({
                        "patient_id": patient_id,
                        "main_diag_code": main_diag,
                        "age": age,
                        "gender": gender,
                        "department": record.get("department", ""),
                        "error_type": issue["type"],
                        "description": issue["description"],
                        "suggestion": issue["suggestion"],
                        "misclassification_prob": issue["misclassification_prob"]
                    })

        return pd.DataFrame(results) if results else pd.DataFrame()

    def detect_missing_complication(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        检测合并症遗漏导致的分组偏移

        Args:
            df: 病案数据

        Returns:
            可能因合并症遗漏而错分的病例
        """
        results = []

        for _, record in df.iterrows():
            patient_id = record["patient_id"]
            main_diag = str(record["main_diag_code"])
            other_diags = str(record.get("other_diag_codes", ""))
            age = record.get("age", 0)

            # 检查是否有高风险合并症被遗漏
            high_risk_diags = ["I10", "I25", "E11", "E14", "N18"]  # 高血压、糖尿病、慢性肾病

            has_high_risk = any(diag in other_diags for diag in high_risk_diags)
            age_risk = age > 60

            # 如果患者年龄大但无高风险合并症记录，可能是遗漏
            if age_risk and not has_high_risk:
                results.append({
                    "patient_id": patient_id,
                    "main_diag_code": main_diag,
                    "other_diag_codes": other_diags,
                    "age": age,
                    "error_type": "possible_complication_missing",
                    "description": f"年龄{age}岁但无高风险合并症记录，可能遗漏",
                    "suggestion": "建议检查是否遗漏高血压、糖尿病等常见合并症",
                    "misclassification_prob": 0.4
                })

        return pd.DataFrame(results) if results else pd.DataFrame()


def train_decision_tree(
    X: pd.DataFrame,
    y: pd.Series,
    max_depth: int = 5,
    output_dir: str = "data",
    detector: Optional['BoundaryCaseDetector'] = None
) -> Tuple[DecisionTreeClassifier, pd.DataFrame]:
    """
    训练决策树模型

    Args:
        X: 特征 DataFrame
        y: 标签 Series
        max_depth: 树的最大深度
        output_dir: 输出目录
        detector: 可选的检测器实例，用于保存特征重要性

    Returns:
        (训练好的模型, 特征重要性 DataFrame)
    """
    # 确保无缺失值
    X = X.fillna(0)

    # 分割数据
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # 训练模型
    clf = DecisionTreeClassifier(
        max_depth=max_depth,
        min_samples_split=10,
        min_samples_leaf=5,
        random_state=42
    )
    clf.fit(X_train, y_train)

    # 特征重要性
    importance_df = pd.DataFrame({
        "feature": X.columns,
        "importance": clf.feature_importances_
    }).sort_values("importance", ascending=False)

    # 如果传入了检测器，保存特征重要性
    if detector is not None:
        detector.feature_importance = importance_df.copy()
        detector._trained_model = clf

    # 输出决策树文本规则
    tree_rules = export_text(clf, feature_names=list(X.columns))
    rules_path = os.path.join(output_dir, "decision_tree_rules.txt")
    os.makedirs(output_dir, exist_ok=True)
    with open(rules_path, "w", encoding="utf-8") as f:
        f.write("决策树规则（文本格式）\n")
        f.write("=" * 60 + "\n\n")
        f.write(tree_rules)
        f.write("\n\n特征重要性排序\n")
        f.write("=" * 60 + "\n")
        f.write(importance_df.to_string(index=False))

    # 输出特征重要性
    importance_path = os.path.join(output_dir, "feature_importance.csv")
    importance_df.to_csv(importance_path, index=False, encoding="utf-8")

    return clf, importance_df


def predict_misclassification(model: DecisionTreeClassifier, features: pd.DataFrame) -> Tuple[List[int], List[float]]:
    """
    预测新病例的错分风险

    Args:
        model: 训练好的决策树模型
        features: 特征 DataFrame

    Returns:
        (预测标签列表, 预测概率列表)
    """
    features = features.fillna(0)
    predictions = model.predict(features)
    probabilities = model.predict_proba(features)[:, 1]  # 错分概率
    return predictions.tolist(), probabilities.tolist()


if __name__ == "__main__":
    # 测试边界检测
    from drg_rules_parser import DRGRulesParser

    # 加载规则
    parser = DRGRulesParser()

    # 模拟测试数据
    test_data = pd.DataFrame({
        "patient_id": ["P001", "P002", "P003", "P004"],
        "main_diag_code": ["K25", "K25", "I21", "I60"],
        "surgery_codes": ["51.2", "", "36.1", ""],
        "age": [45, 50, 60, 70],
        "gender": ["男", "女", "男", "女"],
        "department": ["消化内科", "消化内科", "心血管内科", "神经内科"]
    })

    # 检测边界
    detector = BoundaryCaseDetector()
    results = detector.detect_boundary_by_rules(test_data, parser)

    print("边界病例检测结果:")
    print(results.to_string())