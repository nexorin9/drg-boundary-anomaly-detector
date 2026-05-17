/**
 * 配置文件加载模块
 * 从 config.json 和 .env 加载配置
 */

import * as fs from "fs";
import * as path from "path";
import * as dotenv from "dotenv";

// 加载 .env 文件
dotenv.config();

export interface Config {
  data_dir: string;
  rules_file: string;
  output_dir: string;
  verbose: boolean;
  max_results: number;
  risk_threshold: number;
}

export interface EnvConfig {
  PYTHON_PATH?: string;
  NODE_ENV?: string;
  LOG_LEVEL?: string;
}

const DEFAULT_CONFIG: Config = {
  data_dir: "./data",
  rules_file: "./data/drg_rules.json",
  output_dir: "./output",
  verbose: false,
  max_results: 100,
  risk_threshold: 0.5,
};

/**
 * 从 config.json 加载配置
 */
export function loadConfig(configPath?: string): Config {
  const defaultPath = path.join(process.cwd(), "config", "default.json");
  const targetPath = configPath || defaultPath;

  if (!fs.existsSync(targetPath)) {
    console.warn(`Config file not found at ${targetPath}, using defaults`);
    return { ...DEFAULT_CONFIG };
  }

  try {
    const content = fs.readFileSync(targetPath, "utf-8");
    const userConfig = JSON.parse(content);

    return {
      ...DEFAULT_CONFIG,
      ...userConfig,
      verbose: userConfig.verbose || DEFAULT_CONFIG.verbose,
    };
  } catch (error) {
    console.error(`Failed to load config from ${targetPath}:`, error);
    return { ...DEFAULT_CONFIG };
  }
}

/**
 * 从 .env 加载环境变量
 */
export function loadEnv(): EnvConfig {
  return {
    PYTHON_PATH: process.env.PYTHON_PATH,
    NODE_ENV: process.env.NODE_ENV || "development",
    LOG_LEVEL: process.env.LOG_LEVEL || "info",
  };
}

/**
 * 验证配置完整性
 */
export function validateConfig(config: Config): { valid: boolean; errors: string[] } {
  const errors: string[] = [];

  if (!config.data_dir) {
    errors.push("data_dir is required");
  }

  if (!config.rules_file) {
    errors.push("rules_file is required");
  }

  if (config.risk_threshold < 0 || config.risk_threshold > 1) {
    errors.push("risk_threshold must be between 0 and 1");
  }

  if (config.max_results <= 0) {
    errors.push("max_results must be positive");
  }

  return {
    valid: errors.length === 0,
    errors,
  };
}

/**
 * 获取配置描述字符串（用于调试）
 */
export function getConfigDescription(config: Config): string {
  return `
Config:
  data_dir: ${config.data_dir}
  rules_file: ${config.rules_file}
  output_dir: ${config.output_dir}
  verbose: ${config.verbose}
  max_results: ${config.max_results}
  risk_threshold: ${config.risk_threshold}
`.trim();
}