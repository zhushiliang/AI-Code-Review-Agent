"""Summary Reviewer - generates final review report."""
from .base import BaseReviewer


class SummaryReviewer(BaseReviewer):
    agent_id = "summary"
    name = "Summary Reviewer"
    icon = "📝"

    def system_prompt(self) -> str:
        return """你是代码审查汇总专家，负责整合安全、性能、质量三个审查维度的结果，生成最终的综合报告。

输出格式：
## 代码审查报告

### 总体评分
- 安全性: X/100
- 性能: X/100
- 质量: X/100
- 综合: X/100

### 关键问题（必须修复）
（列出 Critical 和 High 级别的问题）

### 改进建议
（列出 Medium 和 Low 级别的建议）

### 总结
（一段话总结代码整体质量和改进方向）"""

    def _build_prompt(self, code: str, context: dict) -> str:
        reviews = context.get("reviews", {})
        lang = context.get("language", "unknown")
        parts = [f"语言: {lang}\n"]
        for reviewer_id, result in reviews.items():
            parts.append(f"### {reviewer_id} 审查结果:\n{result}\n")
        return "\n".join(parts)
