"""自定义异常类模块"""


class DRGAnalysisError(Exception):
    """DRG分析基础异常类"""

    def __init__(self, message: str = "", detail: str = ""):
        super().__init__(message)
        self.message = message
        self.detail = detail

    def __str__(self):
        if self.detail:
            return f"{self.message}: {self.detail}"
        return self.message


class DataLoadError(DRGAnalysisError):
    """数据加载异常"""

    def __init__(self, message: str = "数据加载失败", detail: str = ""):
        super().__init__(message, detail)


class RuleParseError(DRGAnalysisError):
    """规则解析异常"""

    def __init__(self, message: str = "规则解析失败", detail: str = ""):
        super().__init__(message, detail)


class AnalysisError(DRGAnalysisError):
    """分析引擎异常"""

    def __init__(self, message: str = "分析执行失败", detail: str = ""):
        super().__init__(message, detail)


class ValidationError(DRGAnalysisError):
    """数据验证异常"""

    def __init__(self, message: str = "数据验证失败", detail: str = ""):
        super().__init__(message, detail)


class ConfigurationError(DRGAnalysisError):
    """配置异常"""

    def __init__(self, message: str = "配置错误", detail: str = ""):
        super().__init__(message, detail)