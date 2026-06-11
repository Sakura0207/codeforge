from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class SecurityPolicy:
    # L1: Rules
    blocked_commands: list[str] = field(default_factory=lambda: [
        "rm -rf /", "mkfs", "dd if=", "> /dev/", ":(){ :|:& };:", "eval",
    ])
    blocked_paths: list[str] = field(default_factory=lambda: [
        "/etc/shadow", "/etc/sudoers", "~/.ssh/", "/etc/passwd",
    ])
    allowed_domains: list[str] = field(default_factory=lambda: [
        "api.anthropic.com", "pypi.org", "files.pythonhosted.org",
    ])
    workspace_boundary: str = "."

    # L3: AI Risk
    risk_threshold: float = 0.7

    # L4: Approval
    approval_timeout: int = 120


@dataclass
class SubAgentPolicy:
    agent_role: str = "general"
    allowed_tools: list[str] = field(default_factory=list)
    denied_tools: list[str] = field(default_factory=list)
    read_only: bool = False
    max_iterations: int = 15
    token_budget: int = 50_000
    timeout_seconds: int = 300

    @classmethod
    def for_role(cls, role: str) -> "SubAgentPolicy":
        policies = {
            "auditor": cls(
                agent_role="auditor",
                allowed_tools=["read_file", "grep", "glob"],
                denied_tools=["write_file", "bash", "edit_file"],
                read_only=True,
                max_iterations=10,
            ),
            "implementer": cls(
                agent_role="implementer",
                allowed_tools=["read_file", "write_file", "edit_file", "grep", "glob", "bash"],
                max_iterations=20,
                token_budget=80_000,
            ),
            "tester": cls(
                agent_role="tester",
                allowed_tools=["read_file", "grep", "bash"],
                denied_tools=["write_file", "edit_file"],
                max_iterations=15,
                token_budget=60_000,
            ),
        }
        return policies.get(role, cls(agent_role=role))
