from codeforge.context.summarizer import Summarizer

def test_summarizer_keeps_recent():
    summarizer = Summarizer()
    history = [
        {"role": "user", "content": f"message {i}"}
        for i in range(10)
    ]
    compressed = summarizer.compress(history, target_tokens=100)
    assert len(compressed.recent) == 3
    assert compressed.recent[0]["content"] == "message 7"

def test_summarizer_small_history():
    summarizer = Summarizer()
    history = [{"role": "user", "content": "hi"}]
    compressed = summarizer.compress(history)
    assert len(compressed.recent) == 1
    assert compressed.summary == ""
