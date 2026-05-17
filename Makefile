.PHONY: install test build run clean help

PYTHON_SRC := src
CLI_DIR := cli
DATA_DIR := data
OUTPUT_DIR := output

help:
	@echo "DRG边界病例错分检测与病案首页整改建议系统"
	@echo ""
	@echo "可用命令:"
	@echo "  make install    安装所有依赖（Python + Node.js）"
	@echo "  make test       运行测试"
	@echo "  make build      构建 TypeScript CLI"
	@echo "  make run        运行分析"
	@echo "  make clean      清理临时文件"

install:
	@echo "安装 Python 依赖..."
	pip install -r requirements.txt
	@echo "安装 Node.js 依赖..."
	cd $(CLI_DIR) && npm install

test:
	@echo "运行测试..."
	cd $(PYTHON_SRC)/.. && python -m pytest tests/ -v

build:
	@echo "构建 TypeScript CLI..."
	cd $(CLI_DIR) && npm run build

run:
	@echo "运行分析..."
	python -m $(PYTHON_SRC).cli --data $(DATA_DIR) --rules $(DATA_DIR)/drg_rules.json --output $(OUTPUT_DIR) --verbose

clean:
	@echo "清理临时文件..."
	rm -rf $(PYTHON_SRC)/__pycache__
	rm -rf $(PYTHON_SRC)/*/__pycache__
	rm -rf .pytest_cache
	rm -rf $(CLI_DIR)/dist
	rm -rf $(CLI_DIR)/node_modules/.cache
	rm -rf $(OUTPUT_DIR)
	rm -rf logs
	rm -f *.log *.tmp *.temp
	rm -f $(DATA_DIR)/analysis_results.json
	rm -f $(DATA_DIR)/processed_records.csv
	rm -f $(DATA_DIR)/decision_tree_rules.txt
	rm -f $(DATA_DIR)/feature_importance.csv
	@echo "清理完成"