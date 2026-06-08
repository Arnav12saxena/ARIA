import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from pipeline.schemas import Message
import agents.chat as chat_agent
import agents.coder as coder_agent
import agents.summarizer as summarizer_agent

history = []

def test_chat_agent():
    result = chat_agent.run("What is gradient descent?", history)
    print(f"\n[CHAT]\n{result.content}")
    print(f"Follow-ups: {result.follow_up_questions}")
    assert len(result.content) > 0
    assert len(result.follow_up_questions) > 0

def test_coder_agent():
    result = coder_agent.run("Write a Python function to calculate fibonacci numbers", history)
    print(f"\n[CODER]\nLanguage: {result.language}")
    print(f"Code:\n{result.code}")
    print(f"Explanation: {result.explanation}")
    assert len(result.code) > 0

def test_summarizer_agent():
    text = """
    Deep learning has revolutionized computer vision. Convolutional neural networks
    have achieved superhuman performance on image classification benchmarks like ImageNet.
    Key architectures include AlexNet, VGG, ResNet, and Vision Transformers.
    ResNet introduced skip connections solving the vanishing gradient problem.
    Vision Transformers apply attention mechanisms directly to image patches.
    """
    result = summarizer_agent.run("Summarize this", history, document=text)
    print(f"\n[SUMMARIZER]\n{result.summary}")
    print(f"Key points: {result.key_points}")
    assert len(result.summary) > 0
    assert len(result.key_points) > 0
