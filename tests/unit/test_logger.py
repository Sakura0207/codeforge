import logging
from codeforge.core.logger import get_logger

def test_get_logger_returns_logger():
    logger = get_logger("test")
    assert logger is not None
    assert logger.name == "test"

def test_logger_writes_to_propagate(caplog):
    caplog.set_level(logging.INFO)
    logger = get_logger("test_logger_writes")
    logger.info("hello world")
    assert any("hello world" in rec.message for rec in caplog.records)
