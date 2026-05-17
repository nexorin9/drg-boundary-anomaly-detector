"""
日志模块 - 为 DRG 边界异常检测引擎提供日志功能
"""
import os
import logging
from datetime import datetime
from typing import Optional


class Logger:
    """日志记录器"""

    _instance: Optional['Logger'] = None
    _logger: Optional[logging.Logger] = None

    def __new__(cls, level: str = "INFO", log_file: Optional[str] = None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_logger(level, log_file)
        return cls._instance

    def _init_logger(self, level: str = "INFO", log_file: Optional[str] = None):
        """初始化日志记录器"""
        self._logger = logging.getLogger("drg_analyzer")
        self._logger.setLevel(getattr(logging, level.upper(), logging.INFO))

        # 清除现有 handlers
        self._logger.handlers.clear()

        # 控制台 handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, level.upper(), logging.INFO))
        console_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        self._logger.addHandler(console_handler)

        # 文件 handler（如果指定了日志文件路径）
        if log_file:
            log_dir = os.path.dirname(log_file)
            if log_dir and not os.path.exists(log_dir):
                os.makedirs(log_dir, exist_ok=True)
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(getattr(logging, level.upper(), logging.INFO))
            file_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(file_formatter)
            self._logger.addHandler(file_handler)

    @classmethod
    def configure(cls, level: str = "INFO", log_file: Optional[str] = None):
        """配置日志记录器"""
        cls._instance = None
        return cls(level, log_file)

    @classmethod
    def reset(cls):
        """重置日志记录器（用于测试）"""
        cls._instance = None
        cls._logger = None


def log_info(message: str, *args, **kwargs):
    """记录 INFO 级别日志"""
    logger = Logger._logger or (Logger._instance._logger if Logger._instance else None)
    if logger:
        logger.info(message, *args, **kwargs)


def log_warning(message: str, *args, **kwargs):
    """记录 WARNING 级别日志"""
    logger = Logger._logger or (Logger._instance._logger if Logger._instance else None)
    if logger:
        logger.warning(message, *args, **kwargs)


def log_error(message: str, *args, **kwargs):
    """记录 ERROR 级别日志"""
    logger = Logger._logger or (Logger._instance._logger if Logger._instance else None)
    if logger:
        logger.error(message, *args, **kwargs)


def log_debug(message: str, *args, **kwargs):
    """记录 DEBUG 级别日志"""
    logger = Logger._logger or (Logger._instance._logger if Logger._instance else None)
    if logger:
        logger.debug(message, *args, **kwargs)