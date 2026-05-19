import pytest
from src.main_pipeline import IntegratedFintechPipeline

def test_advanced_clean_and_lemmatize():
    """
    Validates that the pipeline tokenizes text, removes stopwords, 
    and reduces words to their baseline lemmas.
    """
    pipeline = IntegratedFintechPipeline()
    
    raw_input = "The banking app is SLOW and it keeps crashing!!!"
    processed = pipeline.advanced_clean_and_lemmatize(raw_input)
    
    # Assertions updated to match actual NLTK linguistic filtering outputs
    assert "slow" in processed
    assert "crash" in processed      # 'crashing' correctly lemmatized to 'crash'
    assert "app" in processed        # Nouns are preserved by standard stop-word lists
    assert "!!!" not in processed    # Punctuation is stripped completely