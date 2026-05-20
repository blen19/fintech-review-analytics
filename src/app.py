import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import plotly.express as px

# Set web page configuration
st.set_page_config(
    page_title="Fintech Review Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# --- CLOUD POSTGRESQL CONNECTION STRING ---
DB_CONNECTION_URI = "postgresql://neondb_owner:npg_pHE5BcmdIT0t@ep-winter-voice-aqlzlxh3-pooler.c-8.us-east-1.aws.neon.tech/bank_reviews?sslmode=require&channel_binding=require"

@st.cache_data(ttl=60)  # Caches data for 60 seconds to optimize speed
def load_dashboard_data():
    """
    Connects to PostgreSQL using SQLAlchemy engine to prevent UserWarnings.
    """
    query = """
    SELECT 
        r.review_id, r.review_text, r.rating, r.review_date,
        r.sentiment_label, r.sentiment_score, r.identified_theme, r.source,
        b.bank_name, b.app_name
    FROM fact_reviews r
    JOIN dim_banks b ON r.bank_id = b.bank_id;
    """
    # Create an SQLAlchemy engine connection to replace the raw DBAPI object
    engine = create_engine(DB_CONNECTION_URI)
    df = pd.read_sql_query(query, engine)
    return df

# Main Title & Subheader
st.title("📊 Fintech Mobile Banking Review Analytics")
st.markdown("Interactive performance tracking and sentiment mining across major Ethiopian retail banking applications.")
st.write("---")

try:
    # Load data from PostgreSQL
    df = load_dashboard_data()

    # -------------------------------------------------------------------------
    # SIDEBAR CONTROLS & FILTER SYSTEM
    # -------------------------------------------------------------------------
    st.sidebar.header("🎯 Dashboard Filter Panel")
    
    # 1. Filter by Bank (With modern Dashen SuperApp branding injection)
    raw_banks = list(df['bank_name'].str.lower().unique())
    clean_banks = [
        "DASHEN SUPERAPP" if b == "dashen" else b.upper() 
        for b in raw_banks
    ]
    bank_options = ["All Banks"] + clean_banks
    selected_bank = st.sidebar.selectbox("Choose Target Bank:", bank_options)
    
    # 2. Filter by Sentiment
    sentiment_options = ["All Sentiments"] + list(df['sentiment_label'].str.title().unique())
    selected_sentiment = st.sidebar.selectbox("Filter by Sentiment Pillar:", sentiment_options)

    # Apply filters dynamically to the dataset
    filtered_df = df.copy()
    if selected_bank != "All Banks":
        # Map the clean UI display label back onto the actual database string key
        target_match = "dashen" if selected_bank == "DASHEN SUPERAPP" else selected_bank.lower()
        filtered_df = filtered_df[filtered_df['bank_name'].str.lower() == target_match]
        
    if selected_sentiment != "All Sentiments":
        filtered_df = filtered_df[filtered_df['sentiment_label'].str.lower() == selected_sentiment.lower()]

    # -------------------------------------------------------------------------
    # TOP-LEVEL KPI METRICS ROW
    # -------------------------------------------------------------------------
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Reviews Analyzed", len(filtered_df))
        
    with col2:
        avg_rating = filtered_df['rating'].mean()
        st.metric("Average App Rating", f"{avg_rating:.2f} / 5.0" if not pd.isna(avg_rating) else "N/A")
        
    with col3:
        if len(filtered_df) > 0:
            pos_pct = (filtered_df['sentiment_label'].str.lower() == 'positive').sum() / len(filtered_df) * 100
            st.metric("Positive Sentiment Ratio", f"{pos_pct:.1f}%")
        else:
            st.metric("Positive Sentiment Ratio", "0.0%")
            
    with col4:
        st.metric("Monitored Institutions", df['bank_name'].nunique())

    st.markdown("---")

    # Create layout zones for visual charts
    row1_col1, row1_col2 = st.columns(2)

    # -------------------------------------------------------------------------
    # CHART 1: SENTIMENT VOLUME DISTRIBUTION (PIE CHART)
    # -------------------------------------------------------------------------
    with row1_col1:
        st.subheader("🎭 Sentiment Distribution Breakdown")
        if len(filtered_df) > 0:
            sentiment_counts = filtered_df['sentiment_label'].str.title().value_counts().reset_index()
            sentiment_counts.columns = ['Sentiment', 'Total Records']
            
            # Map clean operational colors
            color_map = {"Positive": "#2ECC71", "Neutral": "#F1C40F", "Negative": "#E74C3C"}
            
            fig_pie = px.pie(
                sentiment_counts, 
                values='Total Records', 
                names='Sentiment',
                color='Sentiment',
                color_discrete_map=color_map,
                hole=0.4
            )
            fig_pie.update_layout(margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("No data available for the current filter configurations.")

    # -------------------------------------------------------------------------
    # CHART 2: STRATEGIC BUSINESS THEMES (BAR CHART)
    # -------------------------------------------------------------------------
    with row1_col2:
        st.subheader("💡 Identified Feedback Operational Themes")
        if len(filtered_df) > 0:
            theme_counts = filtered_df['identified_theme'].str.title().value_counts().reset_index()
            theme_counts.columns = ['Operational Theme', 'Review Volume']
            
            fig_bar = px.bar(
                theme_counts.head(8),  # Show top 8 operational categories
                x='Review Volume',
                y='Operational Theme',
                orientation='h',
                color='Review Volume',
                color_continuous_scale='Blues'
            )
            fig_bar.update_layout(yaxis={'categoryorder':'total ascending'}, margin=dict(t=20, b=20, l=20, r=20))
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("No data available for the current filter configurations.")

    st.markdown("---")

    # -------------------------------------------------------------------------
    # DATA EXPLORER & GRANULAR INSPECTION SECTION
    # -------------------------------------------------------------------------
    st.subheader("🔍 Granular Review Records Explorer")
    st.markdown("Inspect the individual textual reviews along with their machine learning generated analytical labels.")
    
    # Render the clean scannable dataset grid
    display_cols = ['bank_name', 'review_text', 'rating', 'sentiment_label', 'identified_theme']
    
    # Create a localized display copy to show "Dashen SuperApp" inside the record grid rows
    grid_df = filtered_df[display_cols].copy()
    grid_df['bank_name'] = grid_df['bank_name'].apply(
        lambda x: "Dashen SuperApp" if x.lower() == "dashen" else x.upper()
    )
    
    st.dataframe(
        grid_df.rename(columns={
            'bank_name': 'Bank Asset',
            'review_text': 'Customer Review Text',
            'rating': 'Rating',
            'sentiment_label': 'Sentiment Output',
            'identified_theme': 'Core Theme'
        }),
        use_container_width=True,
        hide_index=True
    )

except Exception as e:
    st.error(f"❌ Failed to connect to the cloud dashboard repository tier: {e}")
    st.info("Please verify your PostgreSQL connection URI parameters in 'src/app.py'.")