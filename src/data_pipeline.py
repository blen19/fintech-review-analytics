import os
import pandas as pd
from google_play_scraper import Sort, reviews_all

# Application Configuration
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

def scrape_playstore_reviews(app_id: str, bank_name: str, target_count: int = 450) -> pd.DataFrame:
    """
    Scrapes user reviews for a given package ID from the Google Play Store.
    Handles fallbacks gracefully if targeted volumes are restricted.
    """
    print(f"[*] Extracting data for {bank_name} ({app_id})...")
    
    try:
        # Fetching all available recent reviews
        scraped_raw = reviews_all(
            app_id,
            lang='en',      # Pulls reviews typed or recognized in Latin characters
            country='et',   # Geofenced to the Ethiopian marketplace
            sort=Sort.NEWEST
        )
        
        if not scraped_raw:
            print(f"[!] Warning: No reviews returned for {bank_name}. Checking package name validity.")
            return pd.DataFrame()
            
        # Structure into a DataFrame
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
        
        # Enforce sampling control boundaries
        total_found = len(extracted_data)
        print(f"[+] Successfully harvested {total_found} reviews for {bank_name}.")
        
        if total_found < target_count:
            print(f"[!] Data Limit Notification: Available reviews ({total_found}) fell short of target ({target_count}).")
            return extracted_data
            
        return extracted_data.head(target_count)

    except Exception as e:
        print(f"[-] Critical Failure while scraping {bank_name}: {str(e)}")
        return pd.DataFrame()

def run_extraction_pipeline():
    """
    Orchestrates the sequence across all target institutions and exports raw metrics.
    """
    master_collection = []
    
    for key, info in APP_CONFIG.items():
        bank_data = scrape_playstore_reviews(info['app_id'], info['display_name'])
        if not bank_data.empty:
            master_collection.append(bank_data)
            
    if master_collection:
        compiled_df = pd.concat(master_collection, ignore_index=True)
        
        # Ensure target destination data folder exists locally
        os.makedirs('data', exist_ok=True)
        
        output_path = 'data/raw_reviews.csv'
        compiled_df.to_csv(output_path, index=False)
        print(f"\n[✔] Data collection phase closed successfully. Aggregated dataset stored at: {output_path}")
        print(compiled_df['bank_name'].value_counts())
    else:
        print("\n[-] Pipeline Execution Failure: No structured records were harvested.")

if __name__ == "__main__":
    run_extraction_pipeline()