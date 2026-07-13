import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from analyzer import load_data, get_summary_stats

# Set Streamlit Page Configuration
st.set_page_config(
    page_title="TakaPay Sentiment Hub",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Custom CSS Injection for Glassmorphism & High-End Aesthetics
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
    
    /* Main container and fonts */
    html, body, [class*="css"], .stApp {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Sleek gradient background */
    .stApp {
        background: radial-gradient(circle at 10% 20%, rgba(18, 16, 28, 1) 0%, rgba(10, 10, 15, 1) 100%);
        color: #F1F5F9; /* Bright font color for main body */
    }
    
    /* Sidebar text, headers, and control visibility */
    section[data-testid="stSidebar"] {
        background-color: rgba(22, 22, 37, 0.95) !important;
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }
    
    section[data-testid="stSidebar"] label, 
    section[data-testid="stSidebar"] p, 
    section[data-testid="stSidebar"] h2 {
        color: #F8FAFC !important;
        font-weight: 600 !important;
    }
    
    /* Tabs visibility styling */
    button[data-baseweb="tab"] {
        color: #94A3B8 !important;
        font-size: 1.05rem !important;
        font-weight: 600 !important;
        background-color: transparent !important;
        border: none !important;
        padding: 10px 20px !important;
        margin-right: 5px !important;
    }
    
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #FFD93D !important;
        border-bottom: 2px solid #FFD93D !important;
    }

    button[data-baseweb="tab"]:hover {
        color: #F8FAFC !important;
    }
    
    /* Headers styling */
    h1, h2, h3, h4, h5, h6 {
        font-weight: 800;
        background: linear-gradient(135deg, #FF6B6B 0%, #FFD93D 50%, #4D96FF 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.5px;
    }
    
    /* Glassmorphic Cards */
    .glass-card {
        background: rgba(255, 255, 255, 0.04);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        backdrop-filter: blur(8px);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        margin-bottom: 20px;
        transition: transform 0.3s ease, border-color 0.3s ease;
    }
    
    .glass-card:hover {
        transform: translateY(-4px);
        border-color: rgba(255, 255, 255, 0.15);
    }
    
    /* Subtext colors */
    .text-muted {
        color: #CBD5E1;
        font-size: 0.9rem;
    }
    
    /* Custom metric value design */
    .metric-val {
        font-size: 2.2rem;
        font-weight: 800;
        margin-top: 8px;
        margin-bottom: 0px;
        color: #F8FAFC;
    }
    
    /* Custom status badges */
    .badge-positive {
        background-color: rgba(16, 185, 129, 0.2);
        color: #34D399;
        padding: 4px 10px;
        border-radius: 8px;
        font-size: 0.8rem;
        font-weight: bold;
    }
    .badge-negative {
        background-color: rgba(239, 68, 68, 0.2);
        color: #F87171;
        padding: 4px 10px;
        border-radius: 8px;
        font-size: 0.8rem;
        font-weight: bold;
    }
    .badge-neutral {
        background-color: rgba(100, 116, 139, 0.2);
        color: #CBD5E1;
        padding: 4px 10px;
        border-radius: 8px;
        font-size: 0.8rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Load data helper
@st.cache_data
def get_clean_data():
    return load_data()

df = get_clean_data()

# --- SIDEBAR FILTERS ---
st.sidebar.markdown("## 🔍 Dashboard Controls")

# Platform Filter
platforms = ["All"] + sorted(list(df['platform'].unique()))
selected_platform = st.sidebar.selectbox("Filter by Platform", platforms)

# Topic Filter
topics = ["All"] + sorted(list(df['topic'].unique()))
selected_topic = st.sidebar.selectbox("Filter by Topic", topics)

# Sentiment Filter
sentiment_options = ["All", "Corrected Positives", "Corrected Negatives", "Corrected Neutrals", "Mislabeled Only"]
selected_sentiment_filter = st.sidebar.selectbox("Sentiment Filter Mode", sentiment_options)

# Keyword search
search_query = st.sidebar.text_input("Search Text Keywords", "")

# Apply Filters to dataframe
filtered_df = df.copy()

if selected_platform != "All":
    filtered_df = filtered_df[filtered_df['platform'] == selected_platform]

if selected_topic != "All":
    filtered_df = filtered_df[filtered_df['topic'] == selected_topic]

if selected_sentiment_filter == "Corrected Positives":
    filtered_df = filtered_df[filtered_df['corrected_sentiment'] == "Positive"]
elif selected_sentiment_filter == "Corrected Negatives":
    filtered_df = filtered_df[filtered_df['corrected_sentiment'] == "Negative"]
elif selected_sentiment_filter == "Corrected Neutrals":
    filtered_df = filtered_df[filtered_df['corrected_sentiment'] == "Neutral"]
elif selected_sentiment_filter == "Mislabeled Only":
    filtered_df = filtered_df[filtered_df['is_mislabeled'] == True]

if search_query:
    filtered_df = filtered_df[filtered_df['text'].str.contains(search_query, case=False, na=False)]

# Main Dashboard Header
st.title("📊 TakaPay Conversation Hub")
st.write("Turn raw, messy social media chatter into actionable brand intelligence.")

# --- KEY METRICS ---
total_raw = len(df)
total_filtered = len(filtered_df)
mislabeled_count = filtered_df['is_mislabeled'].sum()
competitor_count = filtered_df['mentions_competitor'].sum()

# Quick calculation of Net Sentiment
pos_count = (filtered_df['corrected_sentiment'] == 'Positive').sum()
neg_count = (filtered_df['corrected_sentiment'] == 'Negative').sum()
net_sentiment = ((pos_count - neg_count) / total_filtered * 100) if total_filtered > 0 else 0

m1, m2, m3, m4 = st.columns(4)

with m1:
    st.markdown(f"""
    <div class="glass-card">
        <div class="text-muted">TOTAL CONVERSATIONS</div>
        <div class="metric-val">{total_filtered}</div>
        <div class="text-muted" style="margin-top: 8px;">Filtered from {total_raw} total</div>
    </div>
    """, unsafe_allow_html=True)

with m2:
    sentiment_color = "#10B981" if net_sentiment >= 0 else "#EF4444"
    st.markdown(f"""
    <div class="glass-card">
        <div class="text-muted">NET SENTIMENT (NPS)</div>
        <div class="metric-val" style="color: {sentiment_color};">{net_sentiment:+.1f}%</div>
        <div class="text-muted" style="margin-top: 8px;">{pos_count} Positive / {neg_count} Negative</div>
    </div>
    """, unsafe_allow_html=True)

with m3:
    st.markdown(f"""
    <div class="glass-card">
        <div class="text-muted">MISLABELED DATA DETECTED</div>
        <div class="metric-val" style="color: #FBBF24;">{mislabeled_count}</div>
        <div class="text-muted" style="margin-top: 8px;">{((mislabeled_count / total_filtered * 100) if total_filtered > 0 else 0):.1f}% of filtered posts</div>
    </div>
    """, unsafe_allow_html=True)

with m4:
    st.markdown(f"""
    <div class="glass-card">
        <div class="text-muted">COMPETITOR MENTIONS</div>
        <div class="metric-val" style="color: #60A5FA;">{competitor_count}</div>
        <div class="text-muted" style="margin-top: 8px;">NgoodPay comparisons</div>
    </div>
    """, unsafe_allow_html=True)

# --- TABS ---
tab_overview, tab_topics, tab_competitors, tab_explorer = st.tabs([
    "📈 Sentiment Analysis", 
    "🏷️ Topics & Engagement", 
    "🥊 Competitor Battleground", 
    "🔍 Conversation Explorer"
])

# Theme Colors for Plotly Charts
chart_color_sequence = ['#EF4444', '#10B981', '#64748B'] # Neg, Pos, Neu matching corrected sentiment colors

# --- TAB 1: SENTIMENT ANALYSIS ---
with tab_overview:
    st.header("Sentiment Insights")
    st.write("Mislabeled data is a major challenge in social media analysis. Below is the comparison between the original labeling and our cleaned, corrected sentiment model.")
    
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("Original Sentiment vs. Corrected Sentiment")
        
        orig_counts = filtered_df['sentiment'].str.capitalize().value_counts().reset_index()
        orig_counts.columns = ['Sentiment', 'Original Count']
        
        corr_counts = filtered_df['corrected_sentiment'].value_counts().reset_index()
        corr_counts.columns = ['Sentiment', 'Corrected Count']
        
        comparison_df = pd.merge(orig_counts, corr_counts, on='Sentiment', how='outer').fillna(0)
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            name='Original (Dirty Data)',
            x=comparison_df['Sentiment'],
            y=comparison_df['Original Count'],
            marker=dict(
                color='rgba(239, 68, 68, 0.5)',
                line=dict(color='rgba(239, 68, 68, 1)', width=1.5)
            )
        ))
        fig.add_trace(go.Bar(
            name='Corrected (Cleaned)',
            x=comparison_df['Sentiment'],
            y=comparison_df['Corrected Count'],
            marker=dict(
                color='rgba(16, 185, 129, 0.8)',
                line=dict(color='rgba(16, 185, 129, 1)', width=1.5)
            )
        ))
        fig.update_layout(
            barmode='group',
            template='plotly_dark',
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(showgrid=False),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)'),
        )
        st.plotly_chart(fig, use_container_width=True)
        
    with c2:
        st.subheader("Sentiment Distribution by Platform")
        
        platform_sent = filtered_df.groupby(['platform', 'corrected_sentiment']).size().reset_index(name='count')
        
        fig = px.bar(
            platform_sent, 
            x='platform', 
            y='count', 
            color='corrected_sentiment',
            color_discrete_map={'Positive': '#10B981', 'Negative': '#EF4444', 'Neutral': '#64748B'},
            barmode='stack',
            template='plotly_dark'
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(showgrid=False, title="Platform"),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', title="Post Count"),
        )
        st.plotly_chart(fig, use_container_width=True)

    # Spotting the Mislabeled Examples
    st.subheader("⚠️ High-Impact Mislabeled Examples (Cleaned by Heuristics)")
    mislabeled_examples = filtered_df[filtered_df['is_mislabeled'] == True].sort_values(by='reactions', ascending=False).head(5)
    
    if not mislabeled_examples.empty:
        for idx, row in mislabeled_examples.iterrows():
            st.markdown(f"""
            <div style="background: rgba(251, 191, 36, 0.05); border-left: 4px solid #FBBF24; padding: 15px; border-radius: 0 12px 12px 0; margin-bottom: 12px;">
                <strong>Platform:</strong> {row['platform']} | <strong>Topic:</strong> {row['topic']} | <strong>Author:</strong> {row['author']}<br/>
                <span style="font-style: italic; color: #E2E8F0;">"{row['text']}"</span><br/>
                <span style="font-size: 0.85rem; margin-top: 8px; display: inline-block;">
                    Original Label: <span class="badge-positive" style="background-color: rgba(16, 185, 129, 0.1);">{row['sentiment'].capitalize()}</span> (Score: {row['sentiment_score']}) | 
                    Corrected Label: <span class="badge-negative" style="background-color: rgba(239, 68, 68, 0.1);">{row['corrected_sentiment']}</span> (Score: {row['corrected_sentiment_score']})
                </span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No mislabeled conversations found for the current filters.")

# --- TAB 2: TOPICS & ENGAGEMENT ---
with tab_topics:
    st.header("Topic & Engagement Analysis")
    st.write("Understand what topics generate the most chatter and which ones elicit the strongest reactions and comments.")
    
    c1, c2 = st.columns(2)
    
    with c1:
        st.subheader("Topic Frequency & Breakdown")
        topic_counts = filtered_df['topic'].value_counts().reset_index()
        topic_counts.columns = ['Topic', 'Count']
        
        fig = px.bar(
            topic_counts,
            y='Topic',
            x='Count',
            orientation='h',
            color='Count',
            color_continuous_scale=px.colors.sequential.Sunsetdark,
            template='plotly_dark'
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)'),
            yaxis=dict(autorange="reversed", showgrid=False)
        )
        st.plotly_chart(fig, use_container_width=True)
        
    with c2:
        st.subheader("Engagement by Topic (Reactions + Comments)")
        filtered_df['total_engagement'] = filtered_df['reactions'] + filtered_df['comments']
        topic_eng = filtered_df.groupby('topic')['total_engagement'].sum().reset_index().sort_values(by='total_engagement', ascending=False)
        
        fig = px.pie(
            topic_eng,
            values='total_engagement',
            names='topic',
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Pastel,
            template='plotly_dark'
        )
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)'
        )
        st.plotly_chart(fig, use_container_width=True)

    # Average sentiment score per topic
    st.subheader("Average Sentiment Score by Topic")
    topic_sent_score = filtered_df.groupby('topic')['corrected_sentiment_score'].mean().reset_index().sort_values(by='corrected_sentiment_score')
    
    fig = px.bar(
        topic_sent_score,
        x='corrected_sentiment_score',
        y='topic',
        orientation='h',
        color='corrected_sentiment_score',
        color_continuous_scale=px.colors.diverging.RdYlGn,
        range_color=[0, 100],
        labels={'corrected_sentiment_score': 'Avg Sentiment Score (0-100)'},
        template='plotly_dark'
    )
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)'),
        yaxis=dict(showgrid=False)
    )
    st.plotly_chart(fig, use_container_width=True)

# --- TAB 3: COMPETITOR BATTLEGROUND ---
with tab_competitors:
    st.header("🥊 TakaPay vs. NgoodPay")
    st.write("A deep dive into competitor mentions. Our data flags posts comparing TakaPay directly to **NgoodPay**.")
    
    comp_df = df[df['mentions_competitor'] == True]
    
    if not comp_df.empty:
        c1, c2 = st.columns(2)
        
        with c1:
            st.subheader("Sentiment of Competitor Mentions")
            comp_sent = comp_df['corrected_sentiment'].value_counts().reset_index()
            comp_sent.columns = ['Sentiment', 'Count']
            
            fig = px.pie(
                comp_sent,
                values='count',
                names='Sentiment',
                color='Sentiment',
                color_discrete_map={'Positive': '#10B981', 'Negative': '#EF4444', 'Neutral': '#64748B'},
                template='plotly_dark'
            )
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)'
            )
            st.plotly_chart(fig, use_container_width=True)
            
        with c2:
            st.subheader("Key Competitor Topics")
            comp_topics = comp_df['topic'].value_counts().reset_index()
            comp_topics.columns = ['Topic', 'Count']
            
            fig = px.bar(
                comp_topics,
                x='Count',
                y='Topic',
                orientation='h',
                color='Count',
                color_continuous_scale=px.colors.sequential.Mint,
                template='plotly_dark'
            )
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)'),
                yaxis=dict(showgrid=False)
            )
            st.plotly_chart(fig, use_container_width=True)

        st.subheader("💬 What Users Say When Comparing to NgoodPay")
        st.write("These posts contain keyword matches comparing customer care, transaction speeds, cashbacks, or cashout charges.")
        
        # Display sample competitor posts
        for idx, row in comp_df.head(6).iterrows():
            badge_class = "badge-negative" if row['corrected_sentiment'] == "Negative" else ("badge-positive" if row['corrected_sentiment'] == "Positive" else "badge-neutral")
            st.markdown(f"""
            <div style="background: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255, 255, 255, 0.05); padding: 15px; border-radius: 12px; margin-bottom: 12px;">
                <strong>Platform:</strong> {row['platform']} | <strong>Author:</strong> {row['author']} | 
                <span class="{badge_class}">{row['corrected_sentiment']}</span><br/>
                <span style="font-style: italic; color: #E2E8F0; margin-top: 8px; display: inline-block;">"{row['text']}"</span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No competitor comparison data available under the selected filters.")

# --- TAB 4: CONVERSATION EXPLORER ---
with tab_explorer:
    st.header("🔍 Conversation Explorer")
    st.write("Browse and filter the complete, raw and corrected dataset.")
    
    # Selection of columns to show
    show_cols = ['platform', 'timestamp', 'author', 'text', 'topic', 'reactions', 'comments', 'sentiment', 'corrected_sentiment', 'is_mislabeled']
    
    # Prepare display version of dataframe
    display_df = filtered_df[show_cols].copy()
    display_df['timestamp'] = display_df['timestamp'].dt.strftime('%Y-%m-%d %H:%M')
    
    st.dataframe(
        display_df,
        use_container_width=True,
        column_config={
            "text": st.column_config.TextColumn("Post Text", width="medium"),
            "is_mislabeled": st.column_config.CheckboxColumn("Mislabeled?"),
            "reactions": st.column_config.NumberColumn("Reactions"),
            "comments": st.column_config.NumberColumn("Comments"),
        }
    )
    
    # Download as CSV button
    csv_data = filtered_df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Filtered Data as CSV",
        data=csv_data,
        file_name="filtered_takapay_conversations.csv",
        mime="text/csv"
    )
