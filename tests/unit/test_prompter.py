from codeforge.context.prompter import Prompter

def test_prompter_assemble():
    p = Prompter()
    result = p.assemble(
        system="You are a coding agent",
        skill_context="You are reviewing code",
        memory_context="Related: pytest patterns",
        history="User: check this\nAssistant: OK",
        placeholders={"file": "def foo(): pass"},
    )
    assert "coding agent" in result.system
    assert len(result.messages) >= 2
