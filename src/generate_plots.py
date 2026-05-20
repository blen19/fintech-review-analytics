import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sqlalchemy import create_engine

# 1. Establish Secure Connection to Cloud Database
DB_CONNECTION_URI = "postgresql://neondb_owner:npg_pHE5BcmdIT0t@ep-winter-voice-aqlzlxh3-pooler.c-8.us-east-1.aws.neon.tech/bank_reviews?sslmode=require"
engine = create_engine(DB_CONNECTION_URI)

query = """
SELECT r.rating, r.sentiment_label, r.identified_theme, r.review_date, b.bank_name 
FROM fact_reviews r
JOIN dim_banks b ON r.bank_id = b.bank_id;
"""
df = pd.read_sql_query(query, engine)

# Normalize strings for clean visuals
df['bank_name'] = df['bank_name'].apply(lambda x: "Dashen SuperApp" if x.lower() == "dashen" else ("CBE Mobile" if x.lower() == "cbe" else "BoA Smart App"))
df['sentiment_label'] = df['sentiment_label'].str.title()
df['identified_theme'] = df['identified_theme'].str.title()
df['review_date'] = pd.to_datetime(df['review_date'])

# Set global styles
sns.set_theme(style="whitegrid")
plt.rcParams.update({'font.size': 11, 'axes.labelsize': 12, 'axes.titlesize': 14})
os.makedirs("outputs", exist_ok=True)

# --- PLOT 1: SENTIMENT DISTRIBUTION BY BANK (STACKED BAR) ---
sentiment_pct = df.groupby(['bank_name', 'sentiment_label']).size().unstack(fill_value=0)
sentiment_pct = sentiment_pct.div(sentiment_pct.sum(axis=1), axis=0) * 100

fig, ax = plt.subplots(figsize=(10, 6))
sentiment_pct.plot(kind='bar', stacked=True, color=['#E74C3C', '#F1C40F', '#2ECC71'], ax=ax, width=0.5)
ax.set_title("Competitive Sentiment Distribution Comparison", pad=15)
ax.set_ylabel("Percentage (%)")
ax.set_xlabel("Financial Institution")
ax.legend(title="Sentiment Category", bbox_to_anchor=(1.05, 1), loc='upper left')
plt.tight_layout()
plt.savefig("outputs/sentiment_distribution.png", dpi=300)
plt.close()

# --- PLOT 2: RATING SPREAD DISTRIBUTION (BOXPLOT) ---
fig, ax = plt.subplots(figsize=(9, 6))
sns.boxplot(data=df, x='bank_name', y='rating', palette='Set2', width=0.4, ax=ax)
ax.set_title("App User Rating Variance & Spreads", pad=15)
ax.set_ylabel("User Score (1 - 5 Stars)")
ax.set_xlabel("Financial Institution")
plt.tight_layout()
plt.savefig("outputs/rating_variance.png", dpi=300)
plt.close()

# --- PLOT 3: TOP THEMES PER BANK (HORIZONTAL BAR SURGERY) ---
fig, axes = plt.subplots(3, 1, figsize=(11, 14), sharex=True)
banks = ["Dashen SuperApp", "CBE Mobile", "BoA Smart App"]

for idx, bank in enumerate(banks):
    bank_data = df[df['bank_name'] == bank]
    theme_counts = bank_data['identified_theme'].value_counts().head(5).reset_index()
    theme_counts.columns = ['Theme', 'Volume']
    
    sns.barplot(data=theme_counts, x='Volume', y='Theme', ax=axes[idx], palette='Blues_r')
    axes[idx].set_title(f"Primary Operational Themes: {bank}", loc='left', pad=10)
    axes[idx].set_ylabel("")
    axes[idx].set_xlabel("Review Entry Volume" if idx == 2 else "")

plt.tight_layout()
plt.savefig("outputs/operational_themes.png", dpi=300)
plt.close()

# --- PLOT 4: SENTIMENT TRENDS OVER TIME (LINE CHART) ---
df['year_week'] = df['review_date'].dt.to_period('W').dt.to_timestamp()
weekly_trend = df[df['sentiment_label'] == 'Positive'].groupby(['year_week', 'bank_name']).size().unstack(fill_value=0)

fig, ax = plt.subplots(figsize=(12, 6))
weekly_trend.plot(kind='line', marker='o', ax=ax, linewidth=2, markersize=5)
ax.set_title("Weekly Customer Satisfaction Trajectory (Positive Volume Trends)", pad=15)
ax.set_ylabel("Positive Review Entries")
ax.set_xlabel("Timeline Matrix")
ax.legend(title="Institution")
plt.tight_layout()
plt.savefig("outputs/historical_trends.png", dpi=300)
plt.close()

print("[✔] Visualization pipeline successful! Charts exported to 'outputs/'.")