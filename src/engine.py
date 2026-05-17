"""
DRG 边界病例分析引擎
整合规则解析+决策树+风险评分，提供完整的分析流程
"""

import sys
import os
import json
import pandas as pd
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import importlib.util

sys.path.insert(0, os.path.dirname(__file__))

# Import from sibling modules (in src/) - handle space in filename via importlib
def _import_src_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

data_loader_mod = _import_src_module('data_loader', os.path.join(os.path.dirname(__file__), 'data_loader.py'))
MedicalRecordLoader = data_loader_mod.MedicalRecordLoader
simulate_medical_record = data_loader_mod.simulate_medical_record

drg_rules_mod = _import_src_module('drg_rules_parser', os.path.join(os.path.dirname(__file__), 'drg_rules_parser.py'))
DRGRulesParser = drg_rules_mod.DRGRulesParser

decision_tree_mod = _import_src_module('decision_tree_detector', os.path.join(os.path.dirname(__file__), 'decision_tree_detector.py'))
BoundaryCaseDetector = decision_tree_mod.BoundaryCaseDetector
train_decision_tree = decision_tree_mod.train_decision_tree
predict_misclassification = decision_tree_mod.predict_misclassification

risk_scorer_mod = _import_src_module('risk_scorer', os.path.join(os.path.dirname(__file__), 'risk_scorer.py'))
RiskScorer = risk_scorer_mod.RiskScorer

# Import custom exceptions
exceptions_mod = _import_src_module('exceptions', os.path.join(os.path.dirname(__file__), 'exceptions.py'))
DataLoadError = exceptions_mod.DataLoadError
RuleParseError = exceptions_mod.RuleParseError
AnalysisError = exceptions_mod.AnalysisError
ValidationError = exceptions_mod.ValidationError
ConfigurationError = exceptions_mod.ConfigurationError


class DRGAnalysisEngine:
    """DRG 分析引擎"""

    def __init__(self, data_dir: str = "./data", rules_file: Optional[str] = None):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)

        # 初始化各模块
        self.loader = MedicalRecordLoader(data_dir)
        self.rules_parser = DRGRulesParser(rules_file)
        self.detector = BoundaryCaseDetector(self.rules_parser)
        self.scorer = RiskScorer()

        # 分析结果缓存
        self._boundary_results: Optional[pd.DataFrame] = None
        self._department_risks: Optional[pd.DataFrame] = None
        self._doctor_risks: Optional[pd.DataFrame] = None
        self._correction_suggestions: Optional[pd.DataFrame] = None
        self._decision_tree_model = None
        self._feature_importance: Optional[pd.DataFrame] = None

    def run_full_analysis(
        self,
        medical_records: Optional[pd.DataFrame] = None,
        settlements: Optional[pd.DataFrame] = None,
        generate_data: bool = True,
        num_records: int = 1000,
        misclassification_rate: float = 0.15,
        use_decision_tree: bool = True
    ) -> Dict:
        """
        运行完整分析流程

        Args:
            medical_records: 病案数据（可选）
            settlements: 医保结算数据（可选）
            generate_data: 是否生成模拟数据
            num_records: 生成记录数
            misclassification_rate: 错分率
            use_decision_tree: 是否使用决策树辅助分析

        Returns:
            分析结果字典
        """
        start_time = datetime.now()

        # 1. 加载或生成数据
        if medical_records is None or settlements is None:
            if generate_data:
                medical_records, settlements = simulate_medical_record(
                    num_records, misclassification_rate
                )
                # 保存生成的模拟数据
                records_path = os.path.join(self.data_dir, "sample_medical_records.csv")
                settlements_path = os.path.join(self.data_dir, "sample_insurance_settlements.csv")
                medical_records.to_csv(records_path, index=False, encoding="utf-8-sig")
                settlements.to_csv(settlements_path, index=False, encoding="utf-8-sig")
            else:
                medical_records = self.loader.load_csv("sample_medical_records.csv")
                settlements = self.loader.load_insurance_settlements()

        # 2. 对齐数据
        aligned_data = self.loader.align_records(medical_records, settlements)
        features_data = self.loader.generate_features(aligned_data)

        # 3. 规则解析+边界检测
        boundary_results = self.detector.detect_boundary_by_rules(
            features_data, self.rules_parser
        )
        self._boundary_results = boundary_results

        # 4. 决策树训练（可选）
        dt_results = {}
        if use_decision_tree and len(boundary_results) > 0:
            try:
                # 准备特征
                feature_cols = ["age", "gender_code", "main_diag_category_code",
                               "surgery_count", "complication_count", "hospitalization_days"]
                X = features_data[feature_cols].copy()
                # 创建二分类标签：是否有边界问题
                y = (boundary_results["error_type"] != "none").astype(int)

                if y.sum() > 0 and (y == 0).sum() > 0:
                    model, importance = train_decision_tree(
                        X, y, max_depth=5, output_dir=self.data_dir, detector=self.detector
                    )
                    self._decision_tree_model = model
                    self._feature_importance = importance

                    # 预测
                    predictions, probabilities = predict_misclassification(model, X)
                    boundary_results = boundary_results.copy()
                    boundary_results["dt_prediction"] = predictions
                    boundary_results["dt_probability"] = probabilities

                    # 更新错分概率为决策树和规则引擎的综合
                    boundary_results["misclassification_prob"] = (
                        boundary_results["misclassification_prob"] * 0.4 +
                        boundary_results["dt_probability"] * 0.6
                    )
                    self._boundary_results = boundary_results

                    dt_results = {
                        "model_trained": True,
                        "feature_importance": importance.to_dict("records"),
                        "accuracy": float((model.predict(X.fillna(0)) == y).mean())
                    }
            except Exception as e:
                dt_results = {"model_trained": False, "error": str(e)}

        # 5. 风险评分
        self._department_risks = self.scorer.calculate_department_risk(boundary_results)
        self._doctor_risks = self.scorer.calculate_doctor_risk(boundary_results)
        self._correction_suggestions = self.scorer.generate_correction_suggestion(boundary_results)

        # 6. 汇总结果
        end_time = datetime.now()
        summary = {
            "analysis_info": {
                "start_time": start_time.isoformat(),
                "end_time": end_time.isoformat(),
                "duration_seconds": (end_time - start_time).total_seconds(),
                "total_records": len(medical_records),
                "boundary_cases": int((boundary_results["error_type"] != "none").sum()),
                "boundary_rate": float((boundary_results["error_type"] != "none").mean()),
                "decision_tree": dt_results
            },
            "boundary_cases": boundary_results.to_dict("records"),
            "department_risks": self._department_risks.to_dict("records") if not self._department_risks.empty else [],
            "doctor_risks": self._doctor_risks.to_dict("records") if not self._doctor_risks.empty else [],
            "correction_suggestions": self._correction_suggestions.to_dict("records") if not self._correction_suggestions.empty else []
        }

        return summary

    def export_results(self, output_path: str, format: str = "json") -> str:
        """
        导出分析结果

        Args:
            output_path: 输出文件路径
            format: 输出格式（仅支持 json）

        Returns:
            输出文件路径
        """
        if self._boundary_results is None:
            raise AnalysisError(
                message="无法导出结果",
                detail="请先运行 run_full_analysis"
            )

        results = {
            "export_time": datetime.now().isoformat(),
            "boundary_results": self._boundary_results.to_dict("records"),
            "department_risks": self._department_risks.to_dict("records") if self._department_risks is not None else [],
            "doctor_risks": self._doctor_risks.to_dict("records") if self._doctor_risks is not None else [],
            "correction_suggestions": self._correction_suggestions.to_dict("records") if self._correction_suggestions is not None else [],
            "feature_importance": self._feature_importance.to_dict("records") if self._feature_importance is not None else []
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)

        return output_path

    def load_results(self, input_path: str) -> Dict:
        """
        从 JSON 文件加载历史分析结果

        Args:
            input_path: 输入文件路径

        Returns:
            分析结果字典
        """
        with open(input_path, "r", encoding="utf-8") as f:
            results = json.load(f)

        # 恢复 DataFrame
        if "boundary_results" in results:
            self._boundary_results = pd.DataFrame(results["boundary_results"])
        if "department_risks" in results:
            self._department_risks = pd.DataFrame(results["department_risks"])
        if "doctor_risks" in results:
            self._doctor_risks = pd.DataFrame(results["doctor_risks"])
        if "correction_suggestions" in results:
            self._correction_suggestions = pd.DataFrame(results["correction_suggestions"])
        if "feature_importance" in results:
            self._feature_importance = pd.DataFrame(results["feature_importance"])

        return results

    def get_boundary_cases(self) -> pd.DataFrame:
        """获取边界病例列表"""
        return self._boundary_results if self._boundary_results is not None else pd.DataFrame()

    def get_top_risks(self, n: int = 10) -> Dict[str, List]:
        """获取 Top N 高风险科室/医生"""
        return self.scorer.get_top_risks(n)

    def print_report(self) -> None:
        """在 CLI 上打印风险报告"""
        if self._boundary_results is None:
            print("请先运行 run_full_analysis")
            return
        self.scorer.report_to_cli(self._boundary_results)


def main():
    """测试主引擎"""
    engine = DRGAnalysisEngine(data_dir="./data")

    # 运行分析
    results = engine.run_full_analysis(
        generate_data=True,
        num_records=1000,
        misclassification_rate=0.15,
        use_decision_tree=True
    )

    # 输出摘要
    info = results["analysis_info"]
    print("\n" + "=" * 60)
    print("DRG 边界病例分析完成")
    print("=" * 60)
    print(f"分析记录数: {info['total_records']}")
    print(f"边界病例数: {info['boundary_cases']}")
    print(f"边界病例比例: {info['boundary_rate']:.1%}")
    print(f"决策树训练: {'成功' if info['decision_tree'].get('model_trained') else '跳过'}")
    if info['decision_tree'].get('model_trained'):
        print(f"决策树准确率: {info['decision_tree'].get('accuracy', 0):.1%}")

    # 高风险科室
    if results["department_risks"]:
        print("\n高风险科室 (Top 5):")
        for i, dept in enumerate(results["department_risks"][:5], 1):
            print(f"  {i}. {dept['department']}: 错分率 {dept['misclassification_rate']:.1%}")

    # 保存结果
    output_path = engine.export_results("./data/analysis_results.json")
    print(f"\n结果已保存到: {output_path}")


if __name__ == "__main__":
    main()