from codeforge.security.policy import SecurityPolicy, SubAgentPolicy

def test_policy_defaults():
    p = SecurityPolicy()
    assert p.risk_threshold == 0.7
    assert len(p.blocked_paths) > 0

def test_subagent_role_auditor():
    p = SubAgentPolicy.for_role("auditor")
    assert p.read_only is True
    assert "bash" not in p.allowed_tools

def test_subagent_role_implementer():
    p = SubAgentPolicy.for_role("implementer")
    assert p.read_only is False
    assert "write_file" in p.allowed_tools

def test_subagent_role_unknown_fallback():
    p = SubAgentPolicy.for_role("nonexistent")
    assert p.agent_role == "nonexistent"
