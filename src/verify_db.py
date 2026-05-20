import psycopg2

# --- CLOUD POSTGRESQL CONNECTION STRING ---
DB_CONNECTION_URI = "postgresql://neondb_owner:npg_pHE5BcmdIT0t@ep-winter-voice-aqlzlxh3-pooler.c-8.us-east-1.aws.neon.tech/bank_reviews?sslmode=require&channel_binding=require"

def run_integrity_checks():
    conn = psycopg2.connect(DB_CONNECTION_URI)
    cursor = conn.cursor()
    
    print("==================================================")
    print("        POSTGRESQL DATA INTEGRITY AUDIT           ")
    print("==================================================\n")

    # Query 1: Count reviews per bank (Checks relational join functionality)
    print("[1] Running: Count reviews per bank...")
    query_counts = """
    SELECT b.bank_name, COUNT(r.review_id) as total_reviews
    FROM fact_reviews r
    JOIN dim_banks b ON r.bank_id = b.bank_id
    GROUP BY b.bank_name
    ORDER BY total_reviews DESC;
    """
    cursor.execute(query_counts)
    print("| Bank Name  | Total Reviews |")
    print("|------------|---------------|")
    for row in cursor.fetchall():
        print(f"| {row[0]:<10} | {row[1]:<13} |")
    print("-" * 50 + "\n")

    # Query 2: Compute average rating per bank (Checks mathematical/numeric processing)
    print("[2] Running: Compute average rating per bank...")
    query_ratings = """
    SELECT b.bank_name, ROUND(AVG(r.rating), 2) as avg_rating
    FROM fact_reviews r
    JOIN dim_banks b ON r.bank_id = b.bank_id
    GROUP BY b.bank_name;
    """
    cursor.execute(query_ratings)
    print("| Bank Name  | Avg Rating (1-5) |")
    print("|------------|------------------|")
    for row in cursor.fetchall():
        print(f"| {row[0]:<10} | {row[1]:<16} |")
    print("-" * 50 + "\n")

    # Query 3: Check for nulls in key analytical columns (Data quality check)
    print("[3] Running: Null values scanning loop...")
    query_nulls = """
    SELECT 
        COUNT(CASE WHEN review_id IS NULL THEN 1 END) as null_ids,
        COUNT(CASE WHEN review_text IS NULL THEN 1 END) as null_texts,
        COUNT(CASE WHEN sentiment_label IS NULL THEN 1 END) as null_sentiments,
        COUNT(CASE WHEN identified_theme IS NULL THEN 1 END) as null_themes
    FROM fact_reviews;
    """
    cursor.execute(query_nulls)
    null_ids, null_texts, null_sentiments, null_themes = cursor.fetchone()
    print(f"• Missing Review IDs:      {null_ids}")
    print(f"• Missing Review Texts:    {null_texts}")
    print(f"• Missing Sentiments:      {null_sentiments}")
    print(f"• Missing Strategic Themes: {null_themes}")
    
    if sum([null_ids, null_texts, null_sentiments, null_themes]) == 0:
        print("\n[✔] Data Integrity Check Passed: Zero critical null entries found!")
    else:
        print("\n[!] Warning: Null values detected in your dataset parameters.")
    print("==================================================")

    cursor.close()
    conn.close()

if __name__ == "__main__":
    run_integrity_checks()