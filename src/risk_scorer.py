"""
风险评分与整改建议生成器
综合规则引擎+决策树，输出科室/医生级错分风险评分和病案填写整改建议
"""

import pandas as pd
from typing import List, Dict, Optional
from collections import defaultdict

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.text import Text
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False


class RiskScorer:
    """风险评分器"""

    def __init__(self):
        self.department_risks = []
        self.doctor_risks = []
        self.correction_suggestions = []
        self._console = Console() if RICH_AVAILABLE else None

    def calculate_department_risk(self, boundary_results: pd.DataFrame) -> pd.DataFrame:
        """
        按科室聚合错分率，计算科室级风险排名

        Args:
            boundary_results: 边界检测结果

        Returns:
            科室级风险 DataFrame
        """
        if boundary_results.empty:
            return pd.DataFrame()

        # 过滤有问题的病例
        problem_cases = boundary_results[boundary_results["error_type"] != "none"].copy()

        if problem_cases.empty:
            return pd.DataFrame()

        # 按科室统计
        dept_stats = problem_cases.groupby("department").agg(
            total_cases=("patient_id", "count"),
            misclassification_count=("misclassification_prob", lambda x: (x > 0.5).sum()),
            avg_risk_score=("misclassification_prob", "mean")
        ).reset_index()

        dept_stats["misclassification_rate"] = dept_stats["misclassification_count"] / dept_stats["total_cases"]

        # 风险等级（高危 > 15%，中危 5-15%，低危 < 5%）
        def risk_level(rate):
            if rate > 0.15:
                return "高危"
            elif rate > 0.05:
                return "中危"
            else:
                return "低危"

        dept_stats["risk_level"] = dept_stats["misclassification_rate"].apply(risk_level)

        # 按风险评分排序
        dept_stats = dept_stats.sort_values("avg_risk_score", ascending=False)

        self.department_risks = dept_stats.to_dict("records")

        return dept_stats

    def calculate_doctor_risk(self, boundary_results: pd.DataFrame) -> pd.DataFrame:
        """
        按医生聚合错分率，计算医生级风险排名

        Args:
            boundary_results: 边界检测结果

        Returns:
            医生级风险 DataFrame
        """
        if boundary_results.empty or "doctor" not in boundary_results.columns:
            return pd.DataFrame()

        # 过滤有问题的病例
        problem_cases = boundary_results[boundary_results["error_type"] != "none"].copy()

        if problem_cases.empty:
            return pd.DataFrame()

        # 按医生统计
        doc_stats = problem_cases.groupby(["doctor", "department"]).agg(
            total_cases=("patient_id", "count"),
            misclassification_count=("misclassification_prob", lambda x: (x > 0.5).sum()),
            avg_risk_score=("misclassification_prob", "mean")
        ).reset_index()

        doc_stats["misclassification_rate"] = doc_stats["misclassification_count"] / doc_stats["total_cases"]

        # 风险等级
        def risk_level(rate):
            if rate > 0.15:
                return "高危"
            elif rate > 0.05:
                return "中危"
            else:
                return "低危"

        doc_stats["risk_level"] = doc_stats["misclassification_rate"].apply(risk_level)

        # 按风险评分排序
        doc_stats = doc_stats.sort_values("avg_risk_score", ascending=False)

        self.doctor_risks = doc_stats.to_dict("records")

        return doc_stats

    def generate_correction_suggestion(self, boundary_results: pd.DataFrame) -> pd.DataFrame:
        """
        针对每类错分模式生成病案首页填写整改建议

        Args:
            boundary_results: 边界检测结果

        Returns:
            整改建议 DataFrame
        """
        if boundary_results.empty:
            return pd.DataFrame()

        # 按错误类型分组
        error_groups = boundary_results[boundary_results["error_type"] != "none"].groupby("error_type")

        suggestions = []

        for error_type, group in error_groups:
            # 生成整改建议
            if error_type == "surgery_unexpected":
                suggestion = {
                    "error_type": error_type,
                    "problem_description": "主诊断与手术操作不匹配",
                    "correction_action": "请核实主要诊断编码，若确实需要手术治疗的疾病，应选择对应手术操作编码匹配的诊断",
                    "example_cases": len(group),
                    "priority": "高"
                }
            elif error_type == "no_rule_match":
                suggestion = {
                    "error_type": error_type,
                    "problem_description": "主诊断无匹配 DRG 规则",
                    "correction_action": "请检查主要诊断编码是否正确，或补充完整其他诊断/手术操作信息",
                    "example_cases": len(group),
                    "priority": "中"
                }
            elif error_type == "age_boundary":
                suggestion = {
                    "error_type": error_type,
                    "problem_description": "未成年患者有手术操作",
                    "correction_action": "请确认手术操作是否适用于未成年患者，必要时与临床科室核实",
                    "example_cases": len(group),
                    "priority": "中"
                }
            elif error_type == "possible_complication_missing":
                suggestion = {
                    "error_type": error_type,
                    "problem_description": "可能遗漏常见合并症",
                    "correction_action": "请检查是否遗漏高血压、糖尿病、慢性肾病等常见合并症的诊断编码",
                    "example_cases": len(group),
                    "priority": "低"
                }
            else:
                suggestion = {
                    "error_type": error_type,
                    "problem_description": f"未知错误类型: {error_type}",
                    "correction_action": "请人工复核此类病例的病案首页填写",
                    "example_cases": len(group),
                    "priority": "待定"
                }

            suggestions.append(suggestion)

        self.correction_suggestions = suggestions

        return pd.DataFrame(suggestions)

    def get_top_risks(self, n: int = 10) -> Dict[str, List]:
        """
        获取 Top N 高风险科室/医生

        Args:
            n: 返回数量

        Returns:
            包含 top_departments 和 top_doctors 的字典
        """
        return {
            "top_departments": self.department_risks[:n],
            "top_doctors": self.doctor_risks[:n] if self.doctor_risks else []
        }

    def report_to_cli(self, boundary_results: pd.DataFrame) -> None:
        """
        使用 rich 输出彩色报告到 CLI

        Args:
            boundary_results: 边界检测结果
        """
        if not RICH_AVAILABLE:
            print(format_risk_report(self, boundary_results))
            return

        console = self._console

        # 计算各项风险
        dept_risks = self.calculate_department_risk(boundary_results)
        doc_risks = self.calculate_doctor_risk(boundary_results)
        corrections = self.generate_correction_suggestion(boundary_results)

        # 标题
        console.print(Panel("[bold cyan]DRG 边界病例错分风险报告[/bold cyan]", expand=False))

        # 科室风险
        if not dept_risks.empty:
            console.print("\n[bold yellow]科室级风险排名[/bold yellow]")
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("科室", style="cyan")
            table.add_column("总病例", justify="right")
            table.add_column("错分数", justify="right")
            table.add_column("错分率", justify="right")
            table.add_column("风险等级", justify="center")

            for _, row in dept_risks.head(10).iterrows():
                level_color = "red" if row["risk_level"] == "高危" else ("yellow" if row["risk_level"] == "中危" else "green")
                table.add_row(
                    str(row["department"]),
                    str(int(row["total_cases"])),
                    str(int(row["misclassification_count"])),
                    f"{row['misclassification_rate']:.1%}",
                    f"[{level_color}]{row['risk_level']}[/{level_color}]"
                )
            console.print(table)

        # 医生风险
        if not doc_risks.empty:
            console.print("\n[bold yellow]医生级风险排名[/bold yellow]")
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("医生", style="cyan")
            table.add_column("科室", style="cyan")
            table.add_column("总病例", justify="right")
            table.add_column("错分数", justify="right")
            table.add_column("错分率", justify="right")
            table.add_column("风险等级", justify="center")

            for _, row in doc_risks.head(10).iterrows():
                level_color = "red" if row["risk_level"] == "高危" else ("yellow" if row["risk_level"] == "中危" else "green")
                table.add_row(
                    str(row["doctor"]),
                    str(row["department"]),
                    str(int(row["total_cases"])),
                    str(int(row["misclassification_count"])),
                    f"{row['misclassification_rate']:.1%}",
                    f"[{level_color}]{row['risk_level']}[/{level_color}]"
                )
            console.print(table)

        # 整改建议
        if not corrections.empty:
            console.print("\n[bold yellow]整改建议清单[/bold yellow]")
            for _, row in corrections.iterrows():
                priority_color = {"高": "red", "中": "yellow", "低": "green", "待定": "white"}.get(str(row["priority"]), "white")
                console.print(f"\n[{priority_color}]{row['priority']}[/{priority_color}] [bold]{row['error_type']}[/bold]")
                console.print(f"  问题: {row['problem_description']}")
                console.print(f"  措施: {row['correction_action']}")
                console.print(f"  涉及病例数: {row['example_cases']}")


def format_risk_report(scorer: RiskScorer, boundary_results: pd.DataFrame) -> str:
    """
    格式化风险报告（用于 CLI 彩色输出）

    Args:
        scorer: 风险评分器实例
        boundary_results: 边界检测结果

    Returns:
        格式化的报告字符串
    """
    lines = []
    lines.append("=" * 60)
    lines.append("DRG 边界病例错分风险报告")
    lines.append("=" * 60)

    # 科室风险
    dept_risks = scorer.calculate_department_risk(boundary_results)
    if not dept_risks.empty:
        lines.append("\n【科室级风险排名】")
        lines.append(f"{'科室':<15} {'错分数':<10} {'错分率':<10} {'风险等级':<10}")
        lines.append("-" * 50)
        for _, row in dept_risks.head(10).iterrows():
            lines.append(
                f"{row['department']:<15} "
                f"{int(row['misclassification_count']):<10} "
                f"{row['misclassification_rate']:.1%}     "
                f"{row['risk_level']:<10}"
            )

    # 医生风险
    doc_risks = scorer.calculate_doctor_risk(boundary_results)
    if not doc_risks.empty:
        lines.append("\n【医生级风险排名】")
        lines.append(f"{'医生':<10} {'科室':<12} {'错分数':<10} {'错分率':<10} {'风险等级':<10}")
        lines.append("-" * 55)
        for _, row in doc_risks.head(10).iterrows():
            lines.append(
                f"{row['doctor']:<10} "
                f"{row['department']:<12} "
                f"{int(row['misclassification_count']):<10} "
                f"{row['misclassification_rate']:.1%}     "
                f"{row['risk_level']:<10}"
            )

    # 整改建议
    corrections = scorer.generate_correction_suggestion(boundary_results)
    if not corrections.empty:
        lines.append("\n【整改建议清单】")
        for _, row in corrections.iterrows():
            lines.append(f"\n[{row['priority']}] {row['error_type']}")
            lines.append(f"  问题: {row['problem_description']}")
            lines.append(f"  措施: {row['correction_action']}")
            lines.append(f"  涉及病例数: {row['example_cases']}")

    lines.append("\n" + "=" * 60)

    return "\n".join(lines)


if __name__ == "__main__":
    # 测试风险评分
    import numpy as np

    # 模拟边界检测结果
    test_results = pd.DataFrame({
        "patient_id": [f"P{i:03d}" for i in range(1, 101)],
        "main_diag_code": np.random.choice(["K25", "I21", "I60", "J18"], 100),
        "surgery_codes": np.random.choice(["", "51.2", "36.1", "01.2"], 100),
        "age": np.random.randint(20, 80, 100),
        "gender": np.random.choice(["男", "女"], 100),
        "department": np.random.choice(["消化内科", "心血管内科", "神经内科", "呼吸内科"], 100),
        "doctor": np.random.choice(["张医生", "李医生", "王医生", "刘医生"], 100),
        "error_type": np.random.choice(["none", "surgery_unexpected", "no_rule_match"], 100, p=[0.7, 0.2, 0.1]),
        "misclassification_prob": np.random.uniform(0.1, 0.9, 100),
        "expected_adrg": ["ADRG_G2"] * 100,
        "actual_adrg": ["ADRG_G2"] * 100
    })

    # 计算风险
    scorer = RiskScorer()

    print("科室风险:")
    print(scorer.calculate_department_risk(test_results))

    print("\n医生风险:")
    print(scorer.calculate_doctor_risk(test_results))

    print("\n整改建议:")
    print(scorer.generate_correction_suggestion(test_results))