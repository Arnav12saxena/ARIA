import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.runner import run_pipeline

history = []

def test_chat_route():
    result = run_pipeline("Explain what a neural network is", history)
    print(f"\n[PIPELINE: CHAT]")
    print(f"Agent: {result['agent_used']}")
    print(f"Response: {result['content']}")
    print(f"Follow-ups: {result['follow_up_questions']}")
    assert result["agent_used"] == "chat"
    assert len(result["content"]) > 0

def test_coder_route():
    result = run_pipeline("Write a Python class for a stack data structure", history)
    print(f"\n[PIPELINE: CODER]")
    print(f"Agent: {result['agent_used']}")
    print(f"Code:\n{result['code']}")
    print(f"Explanation: {result['content']}")
    assert result["agent_used"] == "coder"
    assert len(result["code"]) > 0

def test_summarizer_route():
    doc = """
    Attention mechanisms have become a core component of modern NLP.
    The transformer architecture relies entirely on attention, dispensing with recurrence.
    BERT uses bidirectional attention for pre-training language representations.
    GPT uses unidirectional attention for autoregressive language modeling.
    Both models have achieved state of the art results across many NLP benchmarks.
    """
    result = run_pipeline("Summarize this for me", history, document=doc)
    print(f"\n[PIPELINE: SUMMARIZER]")
    print(f"Agent: {result['agent_used']}")
    print(f"Summary: {result['content']}")
    print(f"Key points: {result['key_points']}")
    assert result["agent_used"] == "summarizer"
    assert len(result["content"]) > 0
