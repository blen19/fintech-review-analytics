import os
import re
import pandas as pd
import nltk
from google_play_scraper import Sort, reviews_all
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

# Ensure necessary NLTK dependencies are loaded safely
try:
    nltk.data.find('corpora/stopwords')
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('stopwords', quiet=True)
    nltk.download('punkt_tab', quiet=True)

# 1. Application Configuration for the Target Ethiopian Banks
APP_CONFIG = {
    'CBE': {
        'app_id': 'com.combanketh.mobilebanking',
        'display_name': 'Commercial Bank of Ethiopia'
    },
    'BOA': {
        'app_id': 'com.boa.boaMobileBanking',
        'display_name': 'Bank of Abyssinia'
    },
    'Dashen': {
        'app_id': 'com.dashen.dashensuperapp',
        'display_name': 'Dashen Bank'
    }
}

# 2. Web Scraping Core Module
def scrape_playstore_reviews(app_id: str, bank_name: str, target_count: int = 450) -> pd.DataFrame:
    """
    Scrapes user reviews for a given package ID from the Google Play Store.
    """
    print(f"[*] Extracting raw data for {bank_name} ({app_id})...")
    try:
        scraped_raw = reviews_all(
            app_id,
            lang='en',      # Pulls reviews typed or recognized in Latin characters
            country='et',   # Geofenced to the Ethiopian marketplace
            sort=Sort.NEWEST
        )
        
        if not scraped_raw:
            print(f"[!] Warning: No reviews returned for {bank_name}.")
            return pd.DataFrame()
            
        df_raw = pd.DataFrame(scraped_raw)
        
        # Select and map specified target fields
        extracted_data = pd.DataFrame({
            'review_id': df_raw['reviewId'],
            'user_name': df_raw['userName'],
            'review_text': df_raw['content'],
            'rating': df_raw['score'],
            'review_date': df_raw['at'],
            'bank_name': bank_name,
            'source': 'Google Play'
        })
        
        total_found = len(extracted_data)
        print(f"[+] Successfully harvested {total_found} reviews for {bank_name}.")
        
        if total_found < target_count:
            return extracted_data
            
        return extracted_data.head(target_count)

    except Exception as e:
        print(f"[-] Critical Failure while scraping {bank_name}: {str(e)}")
        return pd.DataFrame()

def run_extraction_pipeline():
    """
    Orchestrates the scraping sequence across all target institutions.
    """
    master_collection = []
    for key, info in APP_CONFIG.items():
        bank_data = scrape_playstore_reviews(info['app_id'], info['display_name'])
        if not bank_data.empty:
            master_collection.append(bank_data)
            
    if master_collection:
        compiled_df = pd.concat(master_collection, ignore_index=True)
        os.makedirs('data', exist_ok=True)
        output_path = 'data/raw_reviews.csv'
        compiled_df.to_csv(output_path, index=False)
        print(f"[✔] Data collection phase complete. Stored at: {output_path}\n")
    else:
        print("\n[-] Pipeline Execution Failure: No structured records were harvested.")

# 3. Text Preprocessing & Cleaning Module
def preprocess_review_text(text: str) -> str:
    """
    Cleans raw review text by normalizing case, stripping punctuation,
    and removing standard English stopwords. Retains transliterated vernacular.
    """
    if not isinstance(text, str) or text.strip() == "":
        return ""

    text = text.lower()
    text = re.sub(r"\bu\b", "you", text)
    text = re.sub(r"\br\b", "are", text)
    text = re.sub(r"\bapp\b", "application", text)
    text = re.sub(r'[^a-zA-Z\s]', '', text)

    tokens = word_tokenize(text)
    stop_words = set(stopwords.words('english'))
    cleaned_tokens = [word for word in tokens if word not in stop_words]

    return " ".join(cleaned_tokens)

def execute_strict_cleaning_pipeline():
    """
    Loads raw scraped reviews, handles duplicates and missing entities,
    standardizes features, and exports to a strictly formatted schema.
    """
    input_path = 'data/raw_reviews.csv'
    output_path = 'data/processed_reviews.csv'

    if not os.path.exists(input_path):
        print(f"[-] Cleaning Error: '{input_path}' not found. Execute scraping first.")
        return

    print("[*] Launching strict data purification sequence...")
    df = pd.read_csv(input_path)
    initial_rows = len(df)

    # Drop records missing critical metrics
    df = df.dropna(subset=['review_text', 'rating'])

    # Deduplicate based on unique review ID
    pre_dedup = len(df)
    df = df.drop_duplicates(subset=['review_id'])
    print(f"[i] Deduplication Audit: Eliminated {pre_dedup - len(df)} identical duplicate reviews.")

    # Standardize and normalize date formatting to YYYY-MM-DD
    df['review_date'] = pd.to_datetime(df['review_date']).dt.strftime('%Y-%m-%d')

    # Process text features using the natural language pipeline
    df['cleaned_review'] = df['review_text'].apply(preprocess_review_text)

    # Evict empty records
    df = df[df['cleaned_review'] != ""]

    # Restructure to the exact target schema required
    final_dataset = pd.DataFrame({
        'review': df['cleaned_review'],
        'rating': df['rating'].astype(int),
        'date': df['review_date'],
        'bank': df['bank_name'],
        'source': df['source']
    })

    final_dataset.to_csv(output_path, index=False)
    
    print(f"[✔] Data Cleaning Phase Complete.")
    print(f"    - Initial Raw Records: {initial_rows}")
    print(f"    - Final Clean Records: {len(final_dataset)}")
    print(f"    - Output Target Matrix Saved to: {output_path}\n")

# 4. End-to-End Orchestration Block
if __name__ == "__main__":
    print("=== STARTING FINTECH REVIEW ANALYTICS PIPELINE ===\n")
    run_extraction_pipeline()
    execute_strict_cleaning_pipeline()
    print("=== PIPELINE EXECUTION COMPLETED SUCCESSFULLY ===")