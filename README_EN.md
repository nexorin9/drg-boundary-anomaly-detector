# DRG Boundary Case Misclassification Detection and Medical Record Front Page Correction Advisory System

## Project Overview

Aligns medical record front page data with DRG grouping logic, uses data mining methods to discover systematically misclassified case combinations at grouping boundaries, and outputs department/physician-level misclassification risk scores along with medical record front page filling correction suggestions. Targeted at hospital IT departments, medical insurance offices, and medical records rooms.

## Core Features

- **Boundary Case Identification**: Uses rule engine to identify boundary cases where "primary diagnosis and surgical procedure do not match"
- **Decision Tree Misclassification Pattern Learning**: Trains decision trees on historical data to discover feature differences between "misclassified cases vs correctly classified cases"
- **Department/Physician-Level Risk Scoring**: Aggregates misclassification rates by department/physician and outputs risk rankings
- **Medical Record Front Page Correction Suggestions**: Generates filling correction suggestions for each type of misclassification pattern

## Tech Stack

- **Python**: Core engine (data loading, rule parsing, decision tree, risk scoring)
- **TypeScript/Node.js**: CLI client (colored output, report generation)
- **scikit-learn**: Decision tree model
- **pandas**: Data processing

## Directory Structure

```
drg-boundary-anomaly-detector/
├── src/                    # Python core engine
│   ├── data_loader.py      # Medical record front page + insurance settlement data loader
│   ├── drg_rules_parser.py # DRG rule parsing engine
│   ├── decision_tree_detector.py # Decision tree misclassification detector
│   ├── risk_scorer.py      # Risk scoring and correction suggestion generator
│   ├── engine.py           # Main analysis engine
│   └── cli.py             # Python CLI entry point
├── cli/                    # TypeScript CLI
│   ├── src/
│   │   ├── index.ts       # CLI main entry
│   │   ├── commands/      # Subcommands
│   │   └── formatters/    # Formatters
│   └── package.json
├── data/                   # Data directory
├── tests/                  # Unit tests
├── docs/                   # Documentation
├── README.md
├── requirements.txt
└── buymeacoffee.png
```

## Installation

### Python Dependencies

```bash
pip install -r requirements.txt
```

### Node.js CLI

```bash
cd cli
npm install
npm run build
```

## Usage

### Python CLI

```bash
python -m src.cli --data ./data --rules ./data/drg_rules.json --output ./output --verbose
```

### TypeScript CLI

```bash
node cli/dist/index.js analyze --data ./data
node cli/dist/index.js report --output ./output
```

## Quick Start

1. Install dependencies
2. Run analysis: `npm run analyze`
3. View reports: `npm run report`

## Configuration

### Configuration File (config/default.json)

The default configuration file contains the following settings:

- **data**: Data file path configuration
  - `medical_records_path`: Path to medical record front page data
  - `insurance_settlements_path`: Path to insurance settlement data
  - `processed_records_path`: Path to preprocessed data

- **rules**: Rule configuration
  - `drg_rules_path`: Path to DRG rules file
  - `boundary_threshold`: Boundary threshold (default 0.15)
  - `min_samples_for_tree`: Minimum samples for decision tree

- **output**: Output configuration
  - `output_dir`: Output directory
  - Report file name configurations

- **risk_scoring**: Risk scoring thresholds
  - High risk (>0.3), Medium risk (>0.15), Low risk (>0.05)

- **decision_tree**: Decision tree parameters
  - `max_depth`: Tree depth (default 5)
  - `min_samples_split`: Minimum samples to split
  - `random_state`: Random seed

- **logging**: Logging configuration
  - `level`: Log level (DEBUG/INFO/WARNING/ERROR)
  - `log_file`: Log file path

### Environment Variables (.env.example)

You can use environment variables to override values in the configuration file. Copy `.env.example` to `.env` and modify the values:

```bash
cp .env.example .env
```

Common environment variables:
- `DATA_MEDICAL_RECORDS`: Medical record data path
- `RULES_DRG_PATH`: DRG rules file path
- `OUTPUT_DIR`: Output directory
- `LOG_LEVEL`: Log level

## Sample Data

The project includes 1000 simulated medical record front page entries, of which approximately 15% are misclassified cases (boundary diagnosis + procedure combinations), used for demonstration and testing.

## Use Cases

- Hospital IT Department: Monitor DRG grouping quality
- Medical Insurance Office: Reconciliation and appeal material preparation
- Medical Records Room: Medical record front page quality control