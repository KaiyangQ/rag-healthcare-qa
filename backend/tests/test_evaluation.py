from app.evaluation.metrics import RAGEvaluator


def test_coverage_all_cited():
    evaluator = RAGEvaluator()
    answer = "Treatment includes levodopa [PMID: 111] and DBS [PMID: 222]."
    chunks = [
        {"text": "...", "metadata": {"pmid": "111", "title": "A"}},
        {"text": "...", "metadata": {"pmid": "222", "title": "B"}},
    ]
    score = evaluator._coverage(answer, chunks)
    assert score == 1.0


def test_coverage_none_cited():
    evaluator = RAGEvaluator()
    answer = "Treatment includes levodopa and DBS."
    chunks = [
        {"text": "...", "metadata": {"pmid": "111", "title": "A"}},
        {"text": "...", "metadata": {"pmid": "222", "title": "B"}},
    ]
    score = evaluator._coverage(answer, chunks)
    assert score == 0.0


def test_coverage_partial():
    evaluator = RAGEvaluator()
    answer = "Levodopa is effective [PMID: 111]."
    chunks = [
        {"text": "...", "metadata": {"pmid": "111", "title": "A"}},
        {"text": "...", "metadata": {"pmid": "222", "title": "B"}},
    ]
    score = evaluator._coverage(answer, chunks)
    assert score == 0.5


def test_relevance_returns_float():
    evaluator = RAGEvaluator()
    chunks = [
        {"text": "Parkinson's Disease is a neurodegenerative disorder", "metadata": {}},
    ]
    score = evaluator._relevance("What is Parkinson's Disease?", chunks)
    assert 0.0 <= score <= 1.0


def test_faithfulness_returns_float():
    evaluator = RAGEvaluator()
    answer = "Parkinson's Disease is a neurodegenerative disorder affecting dopamine neurons."
    chunks = [
        {"text": "Parkinson's Disease is a neurodegenerative disorder", "metadata": {}},
    ]
    score = evaluator._faithfulness(answer, chunks)
    assert 0.0 <= score <= 1.0


def test_split_sentences():
    evaluator = RAGEvaluator()
    text = "This is a sentence about PD. This is another one about treatment. Short."
    sentences = evaluator._split_sentences(text)
    # "Short." is < 20 chars, should be filtered out
    assert len(sentences) == 2
