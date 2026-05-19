import os
import pandas as pd
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

# Import our custom logic blocks from your existing project files
from src.data_pipeline import run_extraction_pipeline, APP_CONFIG
from src.sentiment_analyzer import RuleBasedReviewAnalyzer
from src.thematic_analyzer import FintechThematicAnalyzer

# Ensure all essential linguistic sub-components are present locally
try:
    nltk.data.find('corpora/stopwords')
    nltk.data.find('tokenizers/punkt_tab')
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('stopwords', quiet=True)
    nltk.download('punkt_tab', quiet=True)
    nltk.download('wordnet', quiet=True)

class IntegratedFintechPipeline:
    def __init__(self):
        print("[*] Initializing Integrated Omega Analytics Pipeline Engine...")
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        self.sentiment_engine = RuleBasedReviewAnalyzer()
        self.thematic_engine = FintechThematicAnalyzer()

    def advanced_clean_and_lemmatize(self, text: str) -> str:
        """
        Executes modular string tokenization, stop-word eviction, 
        and WordNet morphological lemmatization.
        """
        if not isinstance(text, str) or text.strip() == "":
            return "fallback_review_entry"
        
        # 1. Clean structure and lower-case text
        clean_text = text.lower().strip()
        
        # 2. Extract specific tokens
        tokens = word_tokenize(clean_text)
        
        # 3. Filter stop words and evaluate root words (lemmatization)
        processed_tokens = []
        for word in tokens:
            # Drop purely alpha-numeric symbols/punctuation blocks and standard stop words
            if word.isalnum() and word not in self.stop_words:
                # Reduce words to their core base lemma (e.g., "transfers" -> "transfer")
                lemma = self.lemmatizer.lemmatize(word)
                processed_tokens.append(lemma)
                
        if not processed_tokens:
            return "fallback_review_entry"
            
        return " ".join(processed_tokens)

    def execute_end_to_end_workflow(self):
        raw_path = 'data/raw_reviews.csv'
        final_output_path = 'data/final_pipeline_output.csv'

        print("\n=== STEP 1: HARVESTING REVIEWS FROM PLAY STORE ===")
        run_extraction_pipeline()

        if not os.path.exists(raw_path):
            print(f"[-] Operational Failure: '{raw_path}' was not generated. Aborting pipeline.")
            return

        print("\n=== STEP 2: LOAD & PROCESS CHANNELS THROUGH NLP ENGINE ===")
        df_raw = pd.read_csv(raw_path)
        
        # Drop entries missing foundational tracking criteria
        df_raw = df_raw.dropna(subset=['review_id', 'review_text', 'rating'])
        df_raw = df_raw.drop_duplicates(subset=['review_id'])

        print("[*] Applying tokenization, stop-word filters, and lemmatization...")
        df_raw['nlp_cleaned_text'] = df_raw['review_text'].apply(self.advanced_clean_and_lemmatize)

        print("[*] Calculating analytical metrics and mapping overarching thematic drivers...")
        
        sentiments = []
        scores = []
        themes = []

        # Iterate over structural dimensions to fill the explicit schema values
        for _, row in df_raw.iterrows():
            sentiment_label, confidence_score = self.sentiment_engine.compute_sentiment(
                row['nlp_cleaned_text'], row['rating']
            )
            identified_theme = self.thematic_engine.map_themes_to_review(row['nlp_cleaned_text'])
            
            sentiments.append(sentiment_label)
            scores.append(confidence_score)
            themes.append(identified_theme)

        # 4. Restructure output to the exact user required CSV column schema specification
        # Format requirements: review_id, review_text, sentiment_label, sentiment_score, identified_theme
        final_schema_df = pd.DataFrame({
            'review_id': df_raw['review_id'],
            'review_text': df_raw['review_text'],  # Preserved original feedback context for business review
            'sentiment_label': sentiments,
            'sentiment_score': scores,
            'identified_theme': themes
        })

        # Persist production database staging matrix to local file structure
        os.makedirs('data', exist_ok=True)
        final_schema_df.to_csv(final_output_path, index=False)
        
        print("\n=== PIPELINE WORKFLOW COMPLETE ===")
        print(f"[✔] Final Production Data Staging Matrix saved to: {final_output_path}")
        print(f"    - Clean Rows Processed: {len(final_schema_df)}")
        print(f"    - Target Column Distribution: {list(final_schema_df.columns)}\n")

if __name__ == "__main__":
    pipeline_orchestrator = IntegratedFintechPipeline()
    pipeline_orchestrator.execute_end_to_end_workflow()