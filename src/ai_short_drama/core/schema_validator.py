"""LLM 输出校验器 - JSON Schema 校验 + 自动修复"""
import json
import re
from typing import Optional

from pydantic import ValidationError

from ..models.script import Script
from ..utils.logging import get_logger

logger = get_logger(__name__)


class SchemaValidator:
    """LLM JSON输出结构校验 + 自动修复"""

    def __init__(self, retry: int = 2, repair: bool = True):
        self.retry = retry
        self.repair = repair

    def validate(self, raw_output: str) -> Script:
        """
        校验 LLM 输出，失败自动重试/修复
        """
        for attempt in range(self.retry):
            try:
                data = self._parse_json(raw_output)
                return Script(**data)
            except (json.JSONDecodeError, ValidationError) as e:
                logger.warning(
                    "script_validation_failed",
                    attempt=attempt + 1,
                    error=str(e)
                )
                if self.repair and attempt < self.retry - 1:
                    raw_output = self._attempt_repair(raw_output, e)
                continue

        raise ScriptParseError(f"Failed after {self.retry} attempts")

    def _parse_json(self, raw_output: str) -> dict:
        """解析 JSON"""
        # 尝试直接解析
        try:
            return json.loads(raw_output)
        except json.JSONDecodeError:
            pass

        # 尝试提取 ```json ... ``` 块
        json_match = re.search(r'```json\s*(.*?)\s*```', raw_output, re.DOTALL)
        if json_match:
            return json.loads(json_match.group(1))

        # 尝试提取 ``` ... ``` 块
        code_match = re.search(r'```\s*(.*?)\s*```', raw_output, re.DOTALL)
        if code_match:
            try:
                return json.loads(code_match.group(1))
            except json.JSONDecodeError:
                pass

        # 尝试提取 { ... } 块
        brace_match = re.search(r'\{[\s\S]*\}', raw_output)
        if brace_match:
            return json.loads(brace_match.group())

        raise json.JSONDecodeError("No valid JSON found", raw_output, 0)

    async def _attempt_repair(self, raw_output: str, error: Exception) -> str:
        """尝试修复损坏的 JSON"""
        # 如果是 ValidationError，给 LLM 一个修复提示
        if isinstance(error, ValidationError):
            # 提取错误字段
            errors = error.errors()
            error_fields = [e["loc"] for e in errors]
            logger.info("attempting_repair", error_fields=error_fields)

        # 这里可以调用 LLM 来修复 JSON
        # 暂时返回原文本让 LLM 重试
        return raw_output


class ScriptParseError(Exception):
    """剧本解析错误"""
    pass


def create_validator(retry: int = 2, repair: bool = True) -> SchemaValidator:
    """创建校验器"""
    return SchemaValidator(retry=retry, repair=repair)
