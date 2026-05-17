# DRG 边界病例分析系统数据字典

## 数据文件概述

| 文件名 | 描述 | 记录数 |
|--------|------|--------|
| sample_medical_records.csv | 模拟病案首页数据 | 1000 |
| sample_insurance_settlements.csv | 医保结算数据 | 1000 |
| drg_rules.json | DRG 分组规则表 | 5 MDC, 12 ADRG |

## sample_medical_records.csv 字段说明

| 字段名 | 类型 | 说明 | 示例 |
|--------|------|------|------|
| patient_id | 字符串 | 患者唯一标识符 | P001 |
| age | 整数 | 年龄 | 45 |
| gender | 字符串 | 性别（男/女） | 男 |
| department | 字符串 | 入院科室 | 消化内科 |
| main_diag_code | 字符串 | 主要诊断编码（ICD-10） | K25 |
| other_diag_codes | 字符串 | 其他诊断编码列表（分号分隔） | K29;K30 |
| surgery_codes | 字符串 | 手术操作编码列表（分号分隔） | 51.2;45.8 |
| hospitalization_days | 整数 | 住院天数 | 10 |
| doctor | 字符串 | 主治医生 | 张医生 |

## sample_insurance_settlements.csv 字段说明

| 字段名 | 类型 | 说明 | 示例 |
|--------|------|------|------|
| patient_id | 字符串 | 患者唯一标识符（关联病案） | P001 |
| actual_drg_code | 字符串 | 实际分组 DRG 编码 | ADRG_G1 |
| payment_amount | 浮点数 | 支付金额（元） | 15000.00 |
| settlement_date | 字符串 | 结算日期 | 2024-01-15 |

## drg_rules.json 结构说明

```json
{
  "MDC_XX": {
    "name": "MDC名称",
    "adrg_groups": {
      "ADRG_XX": {
        "name": "ADRG组名称",
        "conditions": {
          "main_diag_prefix": ["诊断编码前缀列表"],
          "surgery_required": true/false,
          "surgery_codes": ["手术编码列表（如果需要手术）"]
        },
        "description": "分组条件描述"
      }
    }
  }
}
```

### 边界条件说明

| 边界条件类型 | 说明 |
|-------------|------|
| 手术要求 | `surgery_required: true` 表示该 ADRG 组需要特定手术操作 |
| 保守治疗 | `surgery_required: false` 表示该 ADRG 组为非手术治疗 |
| 诊断前缀匹配 | 主诊断编码前缀匹配某范围时触发该规则 |
| 手术代码匹配 | 当需要手术时，必须匹配 `surgery_codes` 中的编码 |

## 错误类型说明

| error_type | 说明 | 优先级 |
|-----------|------|--------|
| surgery_unexpected | 诊断与手术不匹配（应保守但做了手术） | 高 |
| no_rule_match | 主诊断无匹配 DRG 规则 | 中 |
| age_boundary | 未成年/高龄患者手术风险 | 中 |
| possible_complication_missing | 可能遗漏常见合并症 | 低 |
| gender_boundary | 性别相关诊断不匹配 | 中 |

## 风险等级说明

| 风险等级 | 错分率范围 | 说明 |
|---------|-----------|------|
| 高危 | > 15% | 需要重点关注和整改 |
| 中危 | 5% - 15% | 需要常规关注 |
| 低危 | < 5% | 基本可控 |