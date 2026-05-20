import os
import psycopg2
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# --- CLOUD POSTGRESQL CONNECTION STRING ---
DB_CONNECTION_URI = "postgresql://neondb_owner:npg_pHE5BcmdIT0t@ep-winter-voice-aqlzlxh3-pooler.c-8.us-east-1.aws.neon.tech/bank_reviews?sslmode=require&channel_binding=require"

def fetch_data_from_db():
    """Extracts joined review records from PostgreSQL cloud cluster."""
    query = """
    SELECT 
        r.rating, 
        r.review_date, 
        r.sentiment_label, 
        r.identified_theme, 
        b.bank_name
    FROM fact_reviews r
    JOIN dim_banks b ON r.bank_id = b.bank_id;
    """
    conn = psycopg2.connect(DB_CONNECTION_URI)
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def generate_analytical_plots():
    # 1. Fetch live data
    print("[*] Accessing PostgreSQL 'bank_reviews' for data extraction...")
    df = fetch_data_from_db()
    
    # Standardize text casing for uniform visual labels
    df['bank_name'] = df['bank_name'].str.upper()
    df['sentiment_label'] = df['sentiment_label'].str.title()
    df['identified_theme'] = df['identified_theme'].str.title()
    df['review_date'] = pd.to_datetime(df['review_date'])
    
    # Set standard Seaborn styling
    sns.set_theme(style="whitegrid")
    os.makedirs('outputs', exist_ok=True)
    
    print("[*] Data successfully pulled. Generating 4 assignment plots...")

    # -------------------------------------------------------------------------
    # PLOT 1: Sentiment Distribution by Bank (Stacked Bar Chart)
    # -------------------------------------------------------------------------
    plt.figure(figsize=(10, 6))
    sentiment_data = pd.crosstab(df['bank_name'], df['sentiment_label'], normalize='index') * 100
    
    # Plot using a clear, clean color palette matching standard sentiments
    colors = ['#E74C3C', '#F1C40F', '#2ECC71']  # Negative (Red), Neutral (Yellow), Positive (Green)
    sentiment_data.plot(kind='bar', stacked=True, color=colors, figsize=(10, 6), edgecolor='black')
    
    plt.title("Sentiment Volume Distribution Across Monitored Banks", fontsize=14, fontweight='bold', pad=15)
    plt.xlabel("Financial Institution", fontsize=12, labelpad=10)
    plt.ylabel("Proportion Percentage (%)", fontsize=12)
    plt.xticks(rotation=0)
    plt.legend(title="Sentiment Pillar", bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig('outputs/1_sentiment_distribution.png', dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # PLOT 2: Rating Distribution per Bank (Boxplot)
    # -------------------------------------------------------------------------
    plt.figure(figsize=(10, 6))
    sns.boxplot(
        x='bank_name', 
        y='rating', 
        data=df, 
        palette='Set2', 
        linewidth=2,
        width=0.5
    )
    plt.title("App Rating Spread & Outlier Analysis per Bank", fontsize=14, fontweight='bold', pad=15)
    plt.xlabel("Financial Institution", fontsize=12, labelpad=10)
    plt.ylabel("Rating Distribution Score (1-5)", fontsize=12)
    plt.tight_layout()
    plt.savefig('outputs/2_rating_distribution.png', dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # PLOT 3: Top Feedback Themes Frequency per Bank (Horizontal Bar Chart)
    # -------------------------------------------------------------------------
    plt.figure(figsize=(12, 7))
    # Grab the top 7 most common operational themes in the database
    top_themes = df['identified_theme'].value_counts().head(7).index
    filtered_theme_df = df[df['identified_theme'].isin(top_themes)]
    
    sns.countplot(
        y='identified_theme', 
        hue='bank_name', 
        data=filtered_theme_df, 
        palette='Blues_r',
        order=top_themes,
        edgecolor='gray'
    )
    plt.title("Top Operational Feedback Themes by Review Volume", fontsize=14, fontweight='bold', pad=15)
    plt.xlabel("Review Volume Count", fontsize=12, labelpad=10)
    plt.ylabel("Identified Operational Theme", fontsize=12)
    plt.legend(title="Bank Code", loc='lower right')
    plt.tight_layout()
    plt.savefig('outputs/3_theme_frequency.png', dpi=300)
    plt.close()

    # -------------------------------------------------------------------------
    # PLOT 4: Sentiment Trend Over Time (Line Chart)
    # -------------------------------------------------------------------------
    plt.figure(figsize=(11, 6))
    # Resample tracking records by week to smooth out lines and show clean trends
    df_trend = df.copy()
    df_trend['year_week'] = df_trend['review_date'].dt.to_period('W').dt.to_timestamp()
    
    # Calculate positive sentiment ratio trend lines
    trend_summary = df_trend.groupby(['year_week', 'bank_name']).apply(
        lambda x: (x['sentiment_label'] == 'Positive').sum() / len(x) * 100,
        include_groups=False
    ).reset_index(name='positive_ratio')
    
    sns.lineplot(
        x='year_week', 
        y='positive_ratio', 
        hue='bank_name', 
        data=trend_summary, 
        marker='o', 
        linewidth=2.5
    )
    plt.title("Weekly Positive Customer Sentiment Trajectory Trend", fontsize=14, fontweight='bold', pad=15)
    plt.xlabel("Timeline Timeline (Weekly Anchors)", fontsize=12, labelpad=10)
    plt.ylabel("Positive Sentiment Ratio (%)", fontsize=12)
    plt.ylim(-5, 105)
    plt.tight_layout()
    plt.savefig('outputs/4_sentiment_trend.png', dpi=300)
    plt.close()

    print("[✔] Success! All 4 analytic plots saved locally inside the 'outputs/' folder.")

if __name__ == "__main__":
    generate_analytical_plots()