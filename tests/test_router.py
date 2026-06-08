import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from agents.router import route

test_cases = [
    ("Explain how transformers work", False),
    ("Write me a Python script to read a CSV file", False),
    ("Summarize this document for me", True),
    ("What are the weaknesses in this paper", True),
    ("What is 2 + 2", False),
]

def test_router():
    for message, has_file in test_cases:
        result = route(message, has_file)
        print(f"\nInput:  {message}")
        print(f"Agent:  {result.agent}")
        print(f"Task:   {result.extracted_task}")
        print(f"Conf:   {result.confidence}")
        if result.needs_clarification:
            print(f"Asks:   {result.clarification_question}")
        assert result.agent is not None
        assert result.confidence > 0.0
