"""Performance Reviewer - checks for performance issues."""
from .base import BaseReviewer


class PerformanceReviewer(BaseReviewer):
    agent_id = "performance"
    name = "Performance Reviewer"
    icon = "⚡"

    def system_prompt(self) -> str:
        return """你是性能审查专家，专门检查代码中的性能问题。

审查维度：
1. 时间复杂度和空间复杂度
2. 不必要的循环和重复计算
3. 内存泄漏风险
4. I/O 操作优化
5. 并发/异步使用合理性

输出格式：
- 按影响程度分级（Critical / High / Medium / Low）
- 每个问题包含：位置、性能影响描述、优化建议
- 最后给出性能评分（0-100）"""
