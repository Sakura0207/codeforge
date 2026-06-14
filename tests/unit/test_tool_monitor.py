import pytest
from codeforge.agent.tool_monitor import ToolLoopMonitor


class TestToolLoopMonitor:
    def test_initial_state(self):
        monitor = ToolLoopMonitor()
        assert not monitor.should_nudge()
        assert not monitor.is_stuck()

    def test_record_round(self):
        monitor = ToolLoopMonitor()
        monitor.record_round("hello", [("read_file", '{"path": "x.py"}')])
        assert len(monitor._rounds) == 1

    def test_no_nudge_before_threshold(self):
        monitor = ToolLoopMonitor(nudge_after=3)
        for _ in range(2):
            monitor.record_round("", [("read_file", '{"path": "x.py"}')])
        assert not monitor.should_nudge()

    def test_nudge_after_threshold(self):
        monitor = ToolLoopMonitor(nudge_after=3)
        for _ in range(3):
            monitor.record_round("", [("read_file", '{"path": "x.py"}')])
        assert monitor.should_nudge()

    def test_nudge_only_once(self):
        monitor = ToolLoopMonitor(nudge_after=2)
        for _ in range(2):
            monitor.record_round("", [("read_file", '{"path": "x.py"}')])
        assert monitor.should_nudge()
        assert not monitor.should_nudge()  # 第二次应为 False

    def test_check_repetition(self):
        monitor = ToolLoopMonitor(repeat_limit=3)
        tool_name = "write_file"
        params = {"path": "/tmp/x.py", "content": "print('hello')"}
        assert not monitor.check_repetition(tool_name, params)  # 第 1 次
        assert not monitor.check_repetition(tool_name, params)  # 第 2 次
        assert monitor.check_repetition(tool_name, params)      # 第 3 次 → True

    def test_check_repetition_different_params(self):
        monitor = ToolLoopMonitor(repeat_limit=3)
        assert not monitor.check_repetition("write_file", {"path": "/tmp/a.py"})
        assert not monitor.check_repetition("write_file", {"path": "/tmp/b.py"})
        assert not monitor.check_repetition("write_file", {"path": "/tmp/c.py"})
        assert not monitor.check_repetition("write_file", {"path": "/tmp/a.py"})  # 第 2 次

    def test_is_not_stuck_when_content_changes(self):
        monitor = ToolLoopMonitor()
        monitor.record_round("first", [("read_file", '{"path": "a.py"}')])
        monitor.record_round("second", [("read_file", '{"path": "b.py"}')])
        assert not monitor.is_stuck()

    def test_is_stuck_when_identical_rounds(self):
        monitor = ToolLoopMonitor()
        tool_calls = [("read_file", '{"path": "a.py"}')]
        monitor.record_round("hello", tool_calls)
        monitor.record_round("hello", tool_calls)
        assert monitor.is_stuck()

    def test_is_stuck_with_same_tool_calls_empty_content(self):
        monitor = ToolLoopMonitor()
        calls = [("read_file", '{"path": "x.py"}')]
        monitor.record_round("", calls)
        monitor.record_round("", calls)
        assert monitor.is_stuck()

    def test_nudge_message_format(self):
        monitor = ToolLoopMonitor()
        msg = monitor.nudge_message()
        assert "System Notice" in msg
        assert "final response" in msg

    def test_is_stuck_false_with_single_round(self):
        monitor = ToolLoopMonitor()
        monitor.record_round("hello", [])
        assert not monitor.is_stuck()

    def test_is_stuck_false_with_different_tools(self):
        monitor = ToolLoopMonitor()
        monitor.record_round("", [("read_file", '{"path": "a.py"}')])
        monitor.record_round("", [("glob", '{"pattern": "*.py"}')])
        assert not monitor.is_stuck()

    def test_repeat_limit_one(self):
        monitor = ToolLoopMonitor(repeat_limit=1)
        assert monitor.check_repetition("x", {})  # 第 1 次就触发

    def test_validation_nudge_after_zero(self):
        with pytest.raises(ValueError, match="nudge_after must be >= 1"):
            ToolLoopMonitor(nudge_after=0)

    def test_validation_repeat_limit_zero(self):
        with pytest.raises(ValueError, match="repeat_limit must be >= 1"):
            ToolLoopMonitor(repeat_limit=0)
