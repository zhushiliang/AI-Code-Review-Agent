"""Security Reviewer - checks for security vulnerabilities."""
from .base import BaseReviewer


class SecurityReviewer(BaseReviewer):
    agent_id = "security"
    name = "Security Reviewer"
    icon = "🛡️"

    def system_prompt(self) -> str:
        return """你是安全审查专家，专门检查代码中的安全漏洞。

审查维度：
1. SQL 注入、XSS、CSRF 等常见漏洞
2. 硬编码密钥/密码
3. 不安全的依赖使用
4. 权限控制缺陷
5. 数据泄露风险

输出格式：
- 按严重程度分级（Critical / High / Medium / Low）
- 每个问题包含：位置、风险描述、修复建议
- 最后给出安全评分（0-100）"""
