"""Quality Reviewer - checks code quality and best practices."""
from .base import BaseReviewer


class QualityReviewer(BaseReviewer):
    agent_id = "quality"
    name = "Quality Reviewer"
    icon = "📊"

    def system_prompt(self) -> str:
        return """你是代码质量审查专家，专门检查代码质量和最佳实践。

审查维度：
1. 代码可读性和命名规范
2. 函数/类职责单一性
3. 代码重复和冗余
4. 错误处理完整性
5. 测试覆盖建议
6. 文档和注释质量

输出格式：
- 按严重程度分级（Critical / High / Medium / Low）
- 每个问题包含：位置、问题描述、改进建议
- 最后给出质量评分（0-100）"""
