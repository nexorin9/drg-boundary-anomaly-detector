# DRG边界病例错分检测与病案首页整改建议系统

## 项目简介

将病案首页数据与DRG分组逻辑对齐，用数据挖掘方法发现在分组边界被系统性错分的病例组合，输出科室/医生级错分风险评分和病案首页填写整改建议。面向医院信息科/医保办/病案室。

## 核心功能

- **边界病例识别**：基于规则引擎识别「主诊断与手术操作不匹配」的边界病例
- **决策树错分模式学习**：用历史数据训练决策树，发现「错分病例 vs 正确分病例」的特征差异
- **科室/医生级风险评分**：按科室/医生聚合错分率，输出风险排名
- **病案首页整改建议**：针对每类错分模式生成填写整改建议

## 技术栈

- **Python**：核心引擎（数据加载、规则解析、决策树、风险评分）
- **TypeScript/Node.js**：CLI 客户端（彩色输出、报告生成）
- **scikit-learn**：决策树模型
- **pandas**：数据处理

## 目录结构

```
drg-boundary-anomaly-detector/
├── src/                    # Python 核心引擎
│   ├── data_loader.py      # 病案首页+医保结算数据加载器
│   ├── drg_rules_parser.py # DRG规则解析引擎
│   ├── decision_tree_detector.py # 决策树错分检测器
│   ├── risk_scorer.py      # 风险评分与整改建议生成器
│   ├── engine.py           # 主分析引擎
│   └── cli.py             # Python CLI 入口
├── cli/                    # TypeScript CLI
│   ├── src/
│   │   ├── index.ts       # CLI 主入口
│   │   ├── commands/      # 子命令
│   │   └── formatters/    # 格式化器
│   └── package.json
├── data/                   # 数据目录
├── tests/                  # 单元测试
├── docs/                   # 文档
├── README.md
├── requirements.txt
└── buymeacoffee.png
```

## 安装

### Python 依赖

```bash
pip install -r requirements.txt
```

### Node.js CLI

```bash
cd cli
npm install
npm run build
```

## 使用方法

### Python CLI

```bash
python -m src.cli --data ./data --rules ./data/drg_rules.json --output ./output --verbose
```

### TypeScript CLI

```bash
node cli/dist/index.js analyze --data ./data
node cli/dist/index.js report --output ./output
```

## 快速开始

1. 安装依赖
2. 运行分析：`npm run analyze`
3. 查看报告：`npm run report`

## 配置说明

### 配置文件（config/default.json）

默认配置文件包含以下配置项：

- **data**：数据文件路径配置
  - `medical_records_path`：病案首页数据路径
  - `insurance_settlements_path`：医保结算数据路径
  - `processed_records_path`：预处理后数据路径

- **rules**：规则配置
  - `drg_rules_path`：DRG 规则文件路径
  - `boundary_threshold`：边界阈值（默认 0.15）
  - `min_samples_for_tree`：决策树最小样本数

- **output**：输出配置
  - `output_dir`：输出目录
  - 各报告文件名配置

- **risk_scoring**：风险评分阈值
  - 高风险（>0.3）、中风险（>0.15）、低风险（>0.05）

- **decision_tree**：决策树参数
  - `max_depth`：树深度（默认5）
  - `min_samples_split`：最小分裂样本数
  - `random_state`：随机种子

- **logging**：日志配置
  - `level`：日志级别（DEBUG/INFO/WARNING/ERROR）
  - `log_file`：日志文件路径

### 环境变量（.env.example）

可以使用环境变量覆盖配置文件中的值。复制 `.env.example` 为 `.env` 并修改相应值：

```bash
cp .env.example .env
```

常用环境变量：
- `DATA_MEDICAL_RECORDS`：病案数据路径
- `RULES_DRG_PATH`：DRG 规则文件路径
- `OUTPUT_DIR`：输出目录
- `LOG_LEVEL`：日志级别

## 示例数据

项目包含 1000 条模拟病案首页数据，其中约 15% 为错分病例（边界诊断+操作组合），用于演示和测试。

## 适用场景

- 医院信息科：监控DRG分组质量
- 医保办：对账与申诉材料准备
- 病案室：病案首页质控

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |