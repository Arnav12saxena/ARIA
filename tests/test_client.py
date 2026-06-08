import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from models.ollama_client import call_structured
from pipeline.schemas import ExtractorOutput

sample_text = """
This paper proposes a convolutional neural network for rice disease detection.
We trained on 3,200 images across 4 disease classes.
The model achieves 94.2% accuracy on the test set.
We used ResNet-50 as backbone. A key limitation is the small dataset size.
"""

def test_extractor_schema():
    result = call_structured(
        prompt=f"Extract structured information from this paper:\n\n{sample_text}",
        schema=ExtractorOutput,
        system="You are a research paper extraction assistant.",
    )
    print(result.model_dump_json(indent=2))
    assert result.paper_id is not None
    assert len(result.claims) > 0
    assert 0.0 <= result.confidence <= 1.0
