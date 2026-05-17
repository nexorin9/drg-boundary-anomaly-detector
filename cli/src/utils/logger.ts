/**
 * CLI 日志模块
 * 支持详细日志输出和文件日志
 */

import * as fs from "fs";
import * as path from "path";

export enum LogLevel {
  DEBUG = 0,
  INFO = 1,
  WARNING = 2,
  ERROR = 3,
}

const LOG_LEVEL_NAMES = ["DEBUG", "INFO", "WARNING", "ERROR"];

export interface LoggerOptions {
  level: LogLevel;
  outputFile?: string;
  prefix?: string;
}

const DEFAULT_OPTIONS: LoggerOptions = {
  level: LogLevel.INFO,
  prefix: "",
};

/**
 * CLI 日志记录器
 */
export class Logger {
  private level: LogLevel;
  private outputFile?: string;
  private prefix: string;

  constructor(options: Partial<LoggerOptions> = {}) {
    const opts = { ...DEFAULT_OPTIONS, ...options };
    this.level = opts.level;
    this.outputFile = opts.outputFile;
    this.prefix = opts.prefix || "";

    // 确保日志目录存在
    if (this.outputFile) {
      const dir = path.dirname(this.outputFile);
      if (!fs.existsSync(dir)) {
        fs.mkdirSync(dir, { recursive: true });
      }
    }
  }

  /**
   * 设置日志级别
   */
  setLevel(level: LogLevel): void {
    this.level = level;
  }

  /**
   * 设置日志文件输出
   */
  setOutputFile(filePath: string): void {
    this.outputFile = filePath;
    const dir = path.dirname(filePath);
    if (!fs.existsSync(dir)) {
      fs.mkdirSync(dir, { recursive: true });
    }
  }

  private formatMessage(level: LogLevel, message: string): string {
    const timestamp = new Date().toISOString();
    const levelName = LOG_LEVEL_NAMES[level];
    const prefix = this.prefix ? `[${this.prefix}] ` : "";
    return `[${timestamp}] [${levelName}] ${prefix}${message}`;
  }

  private log(level: LogLevel, message: string): void {
    if (level < this.level) return;

    const formatted = this.formatMessage(level, message);

    // 输出到控制台
    switch (level) {
      case LogLevel.DEBUG:
        console.debug(formatted);
        break;
      case LogLevel.INFO:
        console.log(formatted);
        break;
      case LogLevel.WARNING:
        console.warn(formatted);
        break;
      case LogLevel.ERROR:
        console.error(formatted);
        break;
    }

    // 输出到文件
    if (this.outputFile) {
      fs.appendFileSync(this.outputFile, formatted + "\n", "utf-8");
    }
  }

  debug(message: string): void {
    this.log(LogLevel.DEBUG, message);
  }

  info(message: string): void {
    this.log(LogLevel.INFO, message);
  }

  warning(message: string): void {
    this.log(LogLevel.WARNING, message);
  }

  error(message: string): void {
    this.log(LogLevel.ERROR, message);
  }

  /**
   * 创建子日志记录器（带前缀）
   */
  child(prefix: string): Logger {
    return new Logger({
      level: this.level,
      outputFile: this.outputFile,
      prefix: this.prefix ? `${this.prefix}:${prefix}` : prefix,
    });
  }
}

// 全局日志实例
let globalLogger = new Logger();

/**
 * 设置全局日志级别
 */
export function setGlobalLogLevel(level: LogLevel): void {
  globalLogger.setLevel(level);
}

/**
 * 设置全局日志输出文件
 */
export function setGlobalLogFile(filePath: string): void {
  globalLogger.setOutputFile(filePath);
}

/**
 * 获取全局日志实例
 */
export function getLogger(): Logger {
  return globalLogger}

/**
 * 便捷日志函数
 */
export const log_info = (message: string) => globalLogger.info(message);
export const log_warning = (message: string) => globalLogger.warning(message);
export const log_error = (message: string) => globalLogger.error(message);
export const log_debug = (message: string) => globalLogger.debug(message);

/**
 * 从环境变量初始化日志配置
 */
export function initLoggerFromEnv(): Logger {
  const logLevel = process.env.LOG_LEVEL?.toLowerCase();
  let level = LogLevel.INFO;

  switch (logLevel) {
    case "debug":
      level = LogLevel.DEBUG;
      break;
    case "info":
      level = LogLevel.INFO;
      break;
    case "warning":
      level = LogLevel.WARNING;
      break;
    case "error":
      level = LogLevel.ERROR;
      break;
  }

  globalLogger.setLevel(level);

  const logFile = process.env.LOG_FILE;
  if (logFile) {
    globalLogger.setOutputFile(logFile);
  }

  return globalLogger;
}