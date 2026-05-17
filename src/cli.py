"""
DRG 边界病例分析 - Python CLI 入口
支持命令行调用核心引擎，输出分析结果
"""

import argparse
import sys
import os
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.dirname(__file__))

from engine import DRGAnalysisEngine


def setup_args():
    """设置命令行参数"""
    parser = argparse.ArgumentParser(
        description="DRG 边界病例错分检测与病案首页整改建议系统",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    subparsers = parser.add_subparsers(dest="command", help="子命令")

    # analyze 命令
    analyze_parser = subparsers.add_parser("analyze", help="运行全量分析")
    analyze_parser.add_argument("--data", default="./data", help="数据目录路径")
    analyze_parser.add_argument("--rules", default=None, help="DRG 规则文件路径")
    analyze_parser.add_argument("--output", default="./data", help="输出目录路径")
    analyze_parser.add_argument("--verbose", action="store_true", help="显示详细输出")
    analyze_parser.add_argument("--num-records", type=int, default=1000, help="生成记录数")
    analyze_parser.add_argument("--misclassification-rate", type=float, default=0.15, help="错分率")
    analyze_parser.add_argument("--no-decision-tree", action="store_true", help="禁用决策树辅助分析")

    # report 命令
    report_parser = subparsers.add_parser("report", help="生成彩色报告")
    report_parser.add_argument("--data", default="./data", help="数据目录路径")
    report_parser.add_argument("--input", default=None, help="分析结果 JSON 文件路径")
    report_parser.add_argument("--output", default=None, help="输出文件路径")
    report_parser.add_argument("--verbose", action="store_true", help="显示详细输出")

    return parser


def cmd_analyze(args):
    """analyze 命令：运行全量分析"""
    if args.verbose:
        print("=" * 60)
        print("DRG 边界病例分析系统")
        print("=" * 60)
        print(f"数据目录: {args.data}")
        print(f"输出目录: {args.output}")
        print(f"生成记录数: {args.num_records}")
        print(f"错分率: {args.misclassification_rate}")
        print(f"决策树: {'禁用' if args.no_decision_tree else '启用'}")
        print()

    # 初始化引擎
    engine = DRGAnalysisEngine(data_dir=args.data, rules_file=args.rules)

    # 运行分析
    results = engine.run_full_analysis(
        generate_data=True,
        num_records=args.num_records,
        misclassification_rate=args.misclassification_rate,
        use_decision_tree=not args.no_decision_tree
    )

    # 输出摘要
    info = results["analysis_info"]
    print("\n" + "=" * 60)
    print("DRG 边界病例分析完成")
    print("=" * 60)
    print(f"分析记录数: {info['total_records']}")
    print(f"边界病例数: {info['boundary_cases']}")
    print(f"边界病例比例: {info['boundary_rate']:.1%}")

    if info.get("decision_tree", {}).get("model_trained"):
        print(f"决策树训练: 成功")
        print(f"决策树准确率: {info['decision_tree'].get('accuracy', 0):.1%}")
    else:
        print(f"决策树训练: 跳过或失败")

    # 高风险科室
    if results["department_risks"]:
        print("\n高风险科室 (Top 5):")
        for i, dept in enumerate(results["department_risks"][:5], 1):
            print(f"  {i}. {dept['department']}: 错分率 {dept['misclassification_rate']:.1%}")

    # 高风险医生
    if results["doctor_risks"]:
        print("\n高风险医生 (Top 5):")
        for i, doc in enumerate(results["doctor_risks"][:5], 1):
            print(f"  {i}. {doc['doctor']} ({doc['department']}): 错分率 {doc['misclassification_rate']:.1%}")

    # 保存结果
    output_path = os.path.join(args.output, "analysis_results.json")
    engine.export_results(output_path)
    print(f"\n结果已保存到: {output_path}")

    return 0


def cmd_report(args):
    """report 命令：生成报告"""
    if args.verbose:
        print("=" * 60)
        print("DRG 分析报告生成器")
        print("=" * 60)

    # 确定输入文件
    if args.input:
        input_path = args.input
    else:
        input_path = os.path.join(args.data, "analysis_results.json")

    if not os.path.exists(input_path):
        print(f"错误: 找不到分析结果文件: {input_path}")
        print("请先运行 analyze 命令")
        return 1

    # 加载结果
    engine = DRGAnalysisEngine(data_dir=args.data)
    results = engine.load_results(input_path)

    # 打印报告
    print("\n" + "=" * 60)
    print("DRG 边界病例分析报告")
    print("=" * 60)

    if "boundary_results" in results:
        boundary_df = engine.get_boundary_cases()
        if not boundary_df.empty:
            error_cases = boundary_df[boundary_df["error_type"] != "none"]
            print(f"\n边界病例总数: {len(error_cases)} / {len(boundary_df)}")

    if "department_risks" in results and results["department_risks"]:
        print("\n科室级风险排名:")
        for i, dept in enumerate(results["department_risks"][:10], 1):
            risk_level = "高" if dept['misclassification_rate'] > 0.5 else "中" if dept['misclassification_rate'] > 0.2 else "低"
            print(f"  {i}. {dept['department']}: 错分率 {dept['misclassification_rate']:.1%} (风险: {risk_level})")

    if "doctor_risks" in results and results["doctor_risks"]:
        print("\n医生级风险排名:")
        for i, doc in enumerate(results["doctor_risks"][:10], 1):
            risk_level = "高" if doc['misclassification_rate'] > 0.5 else "中" if doc['misclassification_rate'] > 0.2 else "低"
            print(f"  {i}. {doc['doctor']} ({doc['department']}): 错分率 {doc['misclassification_rate']:.1%} (风险: {risk_level})")

    if "correction_suggestions" in results and results["correction_suggestions"]:
        print("\n整改建议 (Top 5):")
        for i, suggestion in enumerate(results["correction_suggestions"][:5], 1):
            print(f"  {i}. [{suggestion.get('error_type', 'N/A')}] {suggestion.get('suggestion', 'N/A')}")

    # 保存到文件
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n完整报告已保存到: {args.output}")

    return 0


def main():
    parser = setup_args()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    if args.command == "analyze":
        return cmd_analyze(args)
    elif args.command == "report":
        return cmd_report(args)
    else:
        print(f"未知命令: {args.command}")
        return 1


if __name__ == "__main__":
    sys.exit(main())