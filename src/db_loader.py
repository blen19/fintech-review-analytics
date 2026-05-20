import os
import pandas as pd
import psycopg2
from psycopg2 import extras

# --- CLOUD POSTGRESQL CONNECTION STRING ---
# Ensure your updated Neon connection string pointing to bank_reviews is active here
DB_CONNECTION_URI = "postgresql://neondb_owner:npg_pHE5BcmdIT0t@ep-winter-voice-aqlzlxh3-pooler.c-8.us-east-1.aws.neon.tech/bank_reviews?sslmode=require&channel_binding=require"  

class PostgresDatabaseLoader:
    def __init__(self):
        print("[*] Initializing Assignment-Compliant Schema Pipeline...")

    def get_connection(self):
        """
        Establishes a secure connection to your cloud database.
        """
        return psycopg2.connect(DB_CONNECTION_URI)

    def provision_assignment_schema(self):
        """
        Deploys explicit schemas matching assignment column specification filters.
        """
        ddl_script = """
        -- Clear out old structural iterations to avoid column schema mismatches
        DROP TABLE IF EXISTS fact_reviews CASCADE;
        DROP TABLE IF EXISTS dim_banks CASCADE;

        -- 1. Create the dimension table for banks metadata tracking
        CREATE TABLE dim_banks (
            bank_id SERIAL PRIMARY KEY,
            bank_name VARCHAR(100) UNIQUE NOT NULL,
            app_name VARCHAR(100) NOT NULL
        );

        -- 2. Populate target reference records
        INSERT INTO dim_banks (bank_name, app_name) 
        VALUES 
            ('cbe', 'CBE Birr / CBE Mobile Banking'), 
            ('boa', 'BoA Smart App'), 
            ('dashen', 'Dashen Amole / Mobile App')
        ON CONFLICT (bank_name) DO UPDATE SET app_name = EXCLUDED.app_name;

        -- 3. Create the granular analytical fact reviews table
        CREATE TABLE fact_reviews (
            review_id VARCHAR(100) PRIMARY KEY,
            bank_id INT REFERENCES dim_banks(bank_id),
            review_text TEXT NOT NULL,
            rating INT,
            review_date TIMESTAMP,
            sentiment_label VARCHAR(30) NOT NULL,
            sentiment_score NUMERIC(5, 4) NOT NULL,
            identified_theme VARCHAR(150) NOT NULL,
            source VARCHAR(50) DEFAULT 'Google Play Store',
            inserted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        -- 4. Set up index definitions to accelerate dashboard read operations
        CREATE INDEX IF NOT EXISTS idx_reviews_sentiment ON fact_reviews(sentiment_label);
        CREATE INDEX IF NOT EXISTS idx_reviews_theme ON fact_reviews(identified_theme);
        """
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute(ddl_script)
            conn.commit()
            print("[✔] Database schema designs successfully mapped and applied to 'bank_reviews'.")
        except Exception as e:
            conn.rollback()
            print(f"[-] Schema Deployment Error: {e}")
            raise e
        finally:
            conn.close()

    def load_review_records(self, csv_path: str):
        """
        Parses processed dataset arrays and executes high-speed relational inserts.
        """
        if not os.path.exists(csv_path):
            print(f"[-] Ingest Error: Target pipeline file '{csv_path}' is missing.")
            return

        df = pd.read_csv(csv_path)

        # Fallback mappings for metadata configurations if column attributes aren't explicit
        if 'bank' not in df.columns:
            df['bank'] = 'dashen'
        if 'rating' not in df.columns:
            df['rating'] = 5  # Default fallback if blank
        if 'review_date' not in df.columns:
            df['review_date'] = pd.Timestamp.now() # Fallback timestamp anchor
        if 'source' not in df.columns:
            df['source'] = 'Google Play Store'

        # Ensure correct temporal formatting for PostgreSQL ingestion matrices
        df['review_date'] = pd.to_datetime(df['review_date']).dt.strftime('%Y-%m-%d %H:%M:%S')

        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                # Resolve primary keys from the metadata master table
                cursor.execute("SELECT bank_id, bank_name FROM dim_banks;")
                bank_mapping = {name: b_id for b_id, name in cursor.fetchall()}
                
                insert_payload = []
                for _, row in df.iterrows():
                    bank_clean = str(row.get('bank', 'dashen')).lower().strip()
                    bank_id = bank_mapping.get(bank_clean, bank_mapping.get('dashen'))
                    
                    insert_payload.append((
                        row['review_id'],
                        bank_id,
                        row['review_text'],
                        int(row['rating']),
                        row['review_date'],
                        row['sentiment_label'],
                        float(row['sentiment_score']),
                        row['identified_theme'],
                        row['source']
                    ))

                # Assignment-compliant bulk-upsert execution script
                upsert_query = """
                INSERT INTO fact_reviews (review_id, bank_id, review_text, rating, review_date, sentiment_label, sentiment_score, identified_theme, source)
                VALUES %s
                ON CONFLICT (review_id) DO UPDATE SET
                    sentiment_label = EXCLUDED.sentiment_label,
                    sentiment_score = EXCLUDED.sentiment_score,
                    identified_theme = EXCLUDED.identified_theme,
                    rating = EXCLUDED.rating;
                """
                
                print(f"[*] Bulk loading {len(insert_payload)} rows to the 'bank_reviews' cloud database instance...")
                extras.execute_values(cursor, upsert_query, insert_payload)
                
            conn.commit()
            print(f"[✔] Success! Assignment schema is fully populated and active.")
            
        except Exception as e:
            conn.rollback()
            print(f"[-] Database Sync Error: Transaction aborted: {e}")
        finally:
            conn.close()

if __name__ == "__main__":
    loader = PostgresDatabaseLoader()
    # 1. Establish database schema architecture
    loader.provision_assignment_schema()
    # 2. Run data ingest loop
    loader.load_review_records('data/final_pipeline_output.csv')