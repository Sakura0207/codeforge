from codeforge.security.approval import ApprovalGate

def test_approval_default_denied():
    gate = ApprovalGate()
    assert gate.default_decision() == "deny"

def test_session_allow():
    gate = ApprovalGate()
    gate.add_session_allow("bash")
    assert gate.is_session_allowed("bash") is True
    assert gate.is_session_allowed("write_file") is False
