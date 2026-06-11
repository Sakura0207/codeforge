from codeforge.security.risk_classifier import RiskClassifier

def test_safe_operation_low_score():
    rc = RiskClassifier()
    report = rc.classify("bash", {"command": "ls -la"})
    # bash has base risk 0.5, safe command doesn't add to it
    assert report.score == 0.5

def test_dangerous_operation_high_score():
    rc = RiskClassifier()
    report = rc.classify("bash", {"command": "rm -rf /home/prod/data"})
    assert report.score > 0.5

def test_read_file_low_risk():
    rc = RiskClassifier()
    report = rc.classify("read_file", {"path": "/home/user/test.py"})
    assert report.score <= 0.2
