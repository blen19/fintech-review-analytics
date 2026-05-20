# Fintech Review Analytics Pipeline

An enterprise-grade data engineering and Natural Language Processing (NLP) pipeline built for **Omega Consultancy**. This platform systematically harvest, cleans, and analyzes customer feedback from the Google Play Store for Ethiopia’s leading mobile banking solutions: **Commercial Bank of Ethiopia (CBE)**, **Bank of Abyssinia (BOA)**, and **Dashen Bank**.

---

## 1. Project Architecture & Setup

### System Layout
```text
fintech-review-analytics/
├── .github/workflows/      # Automated CI/CD execution runner
│   └── unittests.yml
├── data/                   # Local staging data directory (Git ignored)
│   ├── raw_reviews.csv
│   ├── processed_reviews.csv
│   └── analyzed_reviews.csv
├── src/                    # Pipeline core source code
│   ├── __init__.py
│   ├── data_pipeline.py    # Scraping, validation, and normalization
│   └── sentiment_analyzer.py # NLP engine and thematic classification
├── requirements.txt        # Production Python dependencies
└── README.md               # Pipeline methodology and documentation
Installation & Initialization

To set up the environment and execute the ingestion and analysis tracks locally via the VS Code integrated terminal, run:
Bash

# 1. Install production dependencies
pip install -r requirements.txt

# 2. Initialize the end-to-end data pipeline (Scraping + Cleaning)
python src/data_pipeline.py

# 3. Trigger NLP and Thematic Processing Engine
python src/sentiment_analyzer.py

2. Ingestion & Preprocessing Methodology
Data Scraping Mechanics

Using the google-play-scraper engine, the ingestion pipeline hooks directly into the official Google Play Store application package endpoints geofenced to the Ethiopian marketplace (country='et'):

    Commercial Bank of Ethiopia (CBE Mobile): com.combanketh.mobilebanking

    Bank of Abyssinia (BOA Mobile Banking): com.boa.boaMobileBanking

    Dashen Bank (Dashen Super App): com.dashen.dashensuperapp

The target collection depth is set to 450 records per app to maintain an analytical baseline of 1,200+ clean rows after deduplication filters.
Data Purification Strategy

To ensure down-stream analytical accuracy, raw reviews are routed through a rigorous data purification pipeline:

    Missing Value Mitigation: Drops rows entirely if critical features (review_text or rating) are null.

    Deduplication: Enforces record uniqueness using the unique Play Store review_id.

    Temporal Normalization: Formats varied raw ISO timestamps into a clean, query-optimized YYYY-MM-DD string pattern.

    Linguistic Optimization: Lowercases text, maps common internet shorthand (e.g., u → you, app → application), and strips out punctuation/special characters while preserving alphabetic characters.

    Stopword Management with Vernacular Guarding: Removes standard English structural stopwords via NLTK while maintaining Latin-script transliterated local languages (Amharic, Afan Oromo, Tigrinya expressions like "betam", "arif", "gobez", "worse").

3. Scope, Boundaries & Data Limitations
Date Range Scope

The data represents a rolling snapshot of real-time market sentiment, capturing the newest chronological feedback entries up to the current operational window (May 2026).
Encountered Limitations & Structural Risk Mitigation

    Language Blending (Code-Switching): A vast majority of Ethiopian app reviews blend English technical words with transliterated local languages. Standard English dictionaries or raw out-of-the-box sentiment packages frequently misinterpret these. The pipeline addresses this by coupling VADER scores with direct, structural rating anchor overrides (e.g., protecting 5-star or 1-star categorical signals from being classified as neutral noise).

    API Rate Boundaries: The Google Play Store imposes occasional IP-based rate limiting during heavy query batches. The pipeline mitigates this by grouping target structures per bank and utilizing efficient, bulk-array calls rather than structural loop pagination.

    Character Truncation: Highly truncated or symbol-only reviews (e.g., 👍👍👍, ., ---) are cleanly filtered out during text processing blocks to maintain text data viability.
    
## Task 3: Relational Database Storage & Integrity

### Database Infrastructure
* **Engine Architecture:** PostgreSQL 
* **Hosting Environment:** Cloud-Isolated Database Server Layer (Neon)
* **Target Catalog Database:** `bank_reviews`

### Schema Architecture Design
The storage tier utilizes a normalized **Star Schema** pattern optimized for analytical reporting read speeds:
1. `dim_banks` (Dimension): Holds institution reference keys (`bank_id`, `bank_name`, `app_name`).
2. `fact_reviews` (Fact Table): Anchors raw text strings, temporal keys, metrics, and machine learning analytics outputs.

### Environment Implementation & Deployment
1. Database tables and validation indexes are fully initialized via the automated Python relational synchronization engine script (`src/db_loader.py`).
2. Data migration from localized storage layers up to the cloud infrastructure uses high-speed atomic transactions (`psycopg2.extras.execute_values`).
3. Verification and system metrics auditing are driven through isolated validation checks (`src/verify_db.py`).

