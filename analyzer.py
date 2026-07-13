import pandas as pd
import re

def load_data(filepath="takapay_sample_data.csv"):
    """
    Loads and cleans the TakaPay conversation dataset.
    """
    df = pd.read_csv(filepath)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    # Apply cleaning and heuristics
    df = apply_sentiment_correction(df)
    df = apply_competitor_flag(df)
    
    return df

def apply_sentiment_correction(df):
    """
    Analyzes and corrects mislabeled sentiments in the dataset.
    We use keyword heuristics tailored to mixed English, Bangla, and Banglish.
    """
    corrected_sentiments = []
    corrected_scores = []
    mislabeled_flags = []
    
    # Heuristic rules
    # Negative indicators
    neg_patterns = [
        r"কেটে নিয়েছে", r"হয়নি", r"হয়নি", r"নেই", r"pending", r"robbery", r"rob", r"expensive", r"dhorlo na", r"atke ache",
        r"fail", r"error", r"robber", r"response nai", r"atke", r"deri", r"bristi", r"wait korlam", r"dhorlo na"
    ]
    
    # Positive indicators
    pos_patterns = [
        r"smooth", r"darun", r"daroon", r"love", r"instant", r"fast", r"solved", r"solve", r"impressed", r"পেলাম",
        r"cashback", r"bonus", r"ভালো", r"valora", r"politely", r"cheye onek valo", r"done"
    ]
    
    for _, row in df.iterrows():
        text = str(row['text']).lower()
        orig_sentiment = str(row['sentiment']).lower()
        orig_score = row['sentiment_score']
        
        # Default starting values
        corrected_sentiment = row['sentiment'].capitalize()
        corrected_score = orig_score
        
        has_neg = any(re.search(pattern, text, re.IGNORECASE) for pattern in neg_patterns)
        has_pos = any(re.search(pattern, text, re.IGNORECASE) for pattern in pos_patterns)
        
        # Check specific case overrides where labels are clearly wrong
        # Case 1: Labeled positive but text mentions clear failures
        if orig_sentiment == 'positive' and has_neg and not has_pos:
            corrected_sentiment = 'Negative'
            corrected_score = max(10, int(orig_score * 0.2)) # Scale down high positive score
        
        # Case 2: Labeled negative but text contains clear praises/cashbacks
        elif orig_sentiment == 'negative' and has_pos and not has_neg:
            if "charge" not in text and "expensive" not in text:
                corrected_sentiment = 'Positive'
                corrected_score = min(90, int(orig_score + 50))
        
        # Case 3: Competitor comparisons (e.g. "NgoodPay is faster", "NgoodPay er customer care TakaPay er cheye onek valo")
        # Usually negative towards TakaPay if it praises competitor or complains about TakaPay.
        if "ngoodpay" in text:
            if any(x in text for x in ["valero", "better", "faster", "fast", "care", "oneke valo", "extra bonus", "kom", "bonus"]):
                corrected_sentiment = 'Negative'
                corrected_score = min(30, orig_score)
        
        # Flags if there's a difference in sentiment type
        is_mislabeled = (corrected_sentiment.lower() != orig_sentiment)
        
        corrected_sentiments.append(corrected_sentiment)
        corrected_scores.append(corrected_score)
        mislabeled_flags.append(is_mislabeled)
        
    df['corrected_sentiment'] = corrected_sentiments
    df['corrected_sentiment_score'] = corrected_scores
    df['is_mislabeled'] = mislabeled_flags
    return df

def apply_competitor_flag(df):
    """
    Flags whether a post mentions competitor NgoodPay.
    """
    df['mentions_competitor'] = df['text'].str.contains("NgoodPay", case=False, na=False)
    return df

def get_summary_stats(df):
    """
    Generates summary statistics for the dashboard.
    """
    stats = {
        'total_posts': len(df),
        'mislabeled_count': int(df['is_mislabeled'].sum()),
        'mislabeled_pct': float(df['is_mislabeled'].mean() * 100),
        'competitor_mentions': int(df['mentions_competitor'].sum()),
        'original_sentiment_counts': df['sentiment'].str.capitalize().value_counts().to_dict(),
        'corrected_sentiment_counts': df['corrected_sentiment'].value_counts().to_dict(),
        'platform_counts': df['platform'].value_counts().to_dict(),
        'topic_counts': df['topic'].value_counts().to_dict(),
    }
    return stats
