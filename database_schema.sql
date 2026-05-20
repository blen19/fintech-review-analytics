-- PostgreSQL Database Schema Dump
-- Assignment Reference: Task 3 - Relational Storage Implementation

-- 1. Create the Dimension Table for Bank Metadata Tracking
CREATE TABLE IF NOT EXISTS dim_banks (
    bank_id SERIAL PRIMARY KEY,
    bank_name VARCHAR(100) UNIQUE NOT NULL,
    app_name VARCHAR(100) NOT NULL
);

-- Pre-populate stable reference metadata keys
INSERT INTO dim_banks (bank_name, app_name) 
VALUES 
    ('cbe', 'CBE Birr / CBE Mobile Banking'), 
    ('boa', 'BoA Smart App'), 
    ('dashen', 'Dashen Amole / Mobile App')
ON CONFLICT (bank_name) DO UPDATE SET app_name = EXCLUDED.app_name;

-- 2. Create the Analytical Fact Table for Processed Reviews
CREATE TABLE IF NOT EXISTS fact_reviews (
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

-- 3. High-Performance Dashboard Filter Indexes
CREATE INDEX IF NOT EXISTS idx_reviews_sentiment ON fact_reviews(sentiment_label);
CREATE INDEX IF NOT EXISTS idx_reviews_theme ON fact_reviews(identified_theme);