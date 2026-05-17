"""
病案首页与医保结算数据加载器
支持从 CSV 加载数据、生成模拟数据、对齐记录
"""

import pandas as pd
import numpy as np
from typing import Optional, Dict, List, Tuple
import os


class MedicalRecordLoader:
    """病案首页数据加载器"""

    def __init__(self, data_dir: str = "./data"):
        self.data_dir = data_dir
        os.makedirs(data_dir, exist_ok=True)

    def load_csv(self, filename: str) -> pd.DataFrame:
        """从 CSV 加载数据"""
        filepath = os.path.join(self.data_dir, filename)
        return pd.read_csv(filepath)

    def load_insurance_settlements(self, filename: str = "sample_insurance_settlements.csv") -> pd.DataFrame:
        """加载医保结算数据"""
        return self.load_csv(filename)

    def align_records(self, medical_records: pd.DataFrame, settlements: pd.DataFrame) -> pd.DataFrame:
        """将病案数据与结算数据按患者ID对齐"""
        return pd.merge(medical_records, settlements, on="patient_id", how="inner")

    def generate_features(self, df: pd.DataFrame, output_filename: str = "processed_records.csv") -> pd.DataFrame:
        """生成决策树特征并输出到CSV"""
        # 年龄分组
        df["age_group"] = pd.cut(df["age"], bins=[0, 18, 40, 60, 80, 120],
                                  labels=["0-18", "19-40", "41-60", "61-80", "80+"])

        # 性别编码
        df["gender_code"] = df["gender"].map({"男": 1, "女": 0})

        # 主要诊断大类（取前3位）并编码为数字
        df["main_diag_category"] = df["main_diag_code"].astype(str).str[:3]
        # 创建诊断大类编码映射
        diag_categories = df["main_diag_category"].unique()
        diag_mapping = {cat: i for i, cat in enumerate(diag_categories)}
        df["main_diag_category_code"] = df["main_diag_category"].map(diag_mapping)

        # 手术数量
        df["surgery_count"] = df["surgery_codes"].apply(
            lambda x: len(str(x).split(";")) if pd.notna(x) and str(x) != "" else 0
        )

        # 合并症数量
        df["complication_count"] = df["other_diag_codes"].apply(
            lambda x: len(str(x).split(";")) if pd.notna(x) and str(x) != "" else 0
        )

        # 输出预处理后的数据到CSV
        output_path = os.path.join(self.data_dir, output_filename)
        df.to_csv(output_path, index=False, encoding="utf-8-sig")
        return df


def simulate_medical_record(num_records: int = 1000, misclassification_rate: float = 0.15) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    生成模拟病案首页数据和医保结算数据

    Args:
        num_records: 记录数量
        misclassification_rate: 错分病例比例

    Returns:
        (medical_records, settlements) 元组
    """
    np.random.seed(42)

    # 基础数据分布
    departments = ["消化内科", "神经内科", "心血管内科", "呼吸内科", "泌尿外科", "骨科", "普外科"]
    doctors = ["张医生", "李医生", "王医生", "刘医生", "陈医生", "赵医生", "孙医生", "周医生"]
    genders = ["男", "女"]

    # 主要诊断编码（简化版，真实场景应从MDC表获取）
    main_diag_codes = [
        "K25", "K26", "K27",  # 消化性溃疡
        "I21", "I22", "I25",  # 缺血性心脏病
        "I60", "I61", "I63",  # 脑血管病
        "J18", "J44", "J45",  # 肺部疾病
        "N10", "N20", "N39",  # 泌尿系统疾病
        "M54", "S72", "S82"   # 肌肉骨骼疾病
    ]

    # 手术编码
    surgery_options = [
        "",  # 无手术
        "47.1",  # 阑尾切除
        "51.2",  # 胃切除
        "45.6",  # 结肠切除
        "01.2",  # 颅内引流
        "36.1",  # 冠状动脉旁路移植
        "45.8",  # 腹腔镜手术
    ]

    # 生成基础记录
    records = []
    for i in range(num_records):
        patient_id = f"P{i+1:06d}"
        age = int(np.random.normal(55, 20))
        age = max(1, min(95, age))  # 限制在合理范围
        gender = np.random.choice(genders)
        department = np.random.choice(departments)
        doctor = np.random.choice(doctors)

        main_diag = np.random.choice(main_diag_codes)
        # 其他诊断（合并症）
        num_complications = np.random.poisson(2)
        other_diags = ";".join([np.random.choice(main_diag_codes) for _ in range(num_complications)])

        # 手术（根据诊断分布）
        if np.random.random() < 0.3:
            surgery = np.random.choice(surgery_options[1:])  # 30%有手术
        else:
            surgery = ""

        hospitalization_days = int(np.random.exponential(10)) + 1

        records.append({
            "patient_id": patient_id,
            "age": age,
            "gender": gender,
            "department": department,
            "doctor": doctor,
            "main_diag_code": main_diag,
            "other_diag_codes": other_diags,
            "surgery_codes": surgery,
            "hospitalization_days": hospitalization_days
        })

    df = pd.DataFrame(records)

    # 生成错分病例（边界条件）
    num_misclass = int(num_records * misclassification_rate)
    misclass_indices = np.random.choice(num_records, num_misclass, replace=False)

    for idx in misclass_indices:
        # 模拟边界错分：主要诊断与手术不匹配
        current_diag = df.loc[idx, "main_diag_code"]
        # 换成一个"容易错分"的诊断（与当前手术不匹配）
        if current_diag.startswith("K"):  # 消化系统
            df.loc[idx, "main_diag_code"] = np.random.choice(["I21", "I60", "J18"])  # 换成其他系统
        elif current_diag.startswith("I"):  # 心血管
            df.loc[idx, "main_diag_code"] = np.random.choice(["K25", "N20", "M54"])
        elif current_diag.startswith("J"):  # 呼吸
            df.loc[idx, "main_diag_code"] = np.random.choice(["I21", "K25", "S72"])

    # 生成医保结算数据
    settlements = []
    for _, record in df.iterrows():
        patient_id = record["patient_id"]

        # 模拟分组结果（简化：实际应从DRG分组器获取）
        # 正常病例：根据诊断+手术分组
        # 错分病例：给一个错误的分组编码
        if record["patient_id"] in df.loc[misclass_indices, "patient_id"].values:
            # 错分病例：给一个偏离的DRG编码
            actual_drg = f"DRG{np.random.choice(['B11', 'C22', 'E33', 'F44', 'G55'])}"
        else:
            # 正常分组
            actual_drg = f"DRG{np.random.randint(10, 90):02d}"

        payment_amount = float(np.random.normal(8000, 3000))
        payment_amount = max(1000, payment_amount)

        settlements.append({
            "patient_id": patient_id,
            "actual_drg_code": actual_drg,
            "payment_amount": round(payment_amount, 2),
            "settlement_date": "2024-01-15"
        })

    settlements_df = pd.DataFrame(settlements)

    return df, settlements_df


if __name__ == "__main__":
    # 测试数据生成
    records, settlements = simulate_medical_record(1000)
    print(f"生成病案记录: {len(records)} 条")
    print(f"生成结算记录: {len(settlements)} 条")
    print(f"错分病例数: {len(settlements) - len(records) * 0.85:.0f} 条（约15%）")