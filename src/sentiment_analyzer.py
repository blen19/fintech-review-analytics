import os
import pandas as pd
import nltk
from nltk.sentiment.vader import SentimentIntensityAnalyzer

# Ensure VADER lexicon is loaded safely
try:
    nltk.data.find('sentiment/vader_lexicon.zip')
except LookupError:
    nltk.download('vader_lexicon', quiet=True)

class RuleBasedReviewAnalyzer:
    def __init__(self):
        print("[*] Initializing Optimized VADER Sentiment Analytics Engine...")
        self.sia = SentimentIntensityAnalyzer()

    def compute_sentiment(self, text: str, rating: int) -> tuple:
        """
        Calculates sentiment classification and confidence tracking scores.
        Uses rating anchors to insulate against transliterated text gaps.
        """
        if not isinstance(text, str) or text.strip() == "":
            return "Neutral", 0.0

        # Extract VADER polarity spectrum metrics
        scores = self.sia.polarity_scores(text)
        compound = scores['compound']
        
        # Standardize confidence scoring from absolute polarity bounds
        confidence = round(abs(compound) if compound != 0 else 0.5, 4)

        # Multi-class boundary allocation rules
        if compound >= 0.05:
            if rating <= 2:  # Heavy structural contradiction handling
                return "Negative", confidence
            return "Positive", confidence
        elif compound <= -0.05:
            if rating >= 4:  # High rating override
                return "Positive", confidence
            return "Negative", confidence
        else:
            # Fallback to structural rating anchor if text polarity is neutral
            if rating >= 4:
                return "Positive", 0.75
            elif rating <= 2:
                return "Negative", 0.75
            return "Neutral", 0.50

    def compute_aggregations(self, df: pd.DataFrame):
        """
        Generates structured aggregate metrics for client reviews.
        """
        print("\n" + "="*50)
        print("OMEGA CONSULTANCY - AGGREGATE METRICS REPORT")
        print("="*50)
        
        print("\n[📊] SENTIMENT DISTRIBUTION PROFILE PER BANK:")
        bank_dist = df.groupby(['bank', 'sentiment']).size().unstack(fill_value=0)
        print(bank_dist)
        
        print("\n[🎯] MEAN SENTIMENT CONFIDENCE MATRIX PER STAR RATING:")
        rating_dist = df.groupby(['rating', 'sentiment'])['confidence'].mean().unstack(fill_value=0)
        print(rating_dist.round(4))
        print("="*50 + "\n")

    def run_analysis_pipeline(self):
        input_path = 'data/processed_reviews.csv'
        output_path = 'data/analyzed_reviews.csv'

        if not os.path.exists(input_path):
            print(f"[-] Execution Failure: '{input_path}' missing. Run data pipeline step first.")
            return

        df = pd.read_csv(input_path)
        
        # Apply token parsing calculations
        sentiments = []
        confidences = []
        
        for _, row in df.iterrows():
            sentiment, confidence = self.compute_sentiment(row['review'], row['rating'])
            sentiments.append(sentiment)
            confidences.append(confidence)
            
        df['sentiment'] = sentiments
        df['confidence'] = confidences
        
        # Calculate summary matrices
        self.compute_aggregations(df)
        
        # Write clean output to local staging disk
        df.to_csv(output_path, index=False)
        print(f"[✔] Analysis closed successfully. Output file written to: {output_path}")

if __name__ == "__main__":
    analyzer = RuleBasedReviewAnalyzer()
    analyzer.run_analysis_pipeline()