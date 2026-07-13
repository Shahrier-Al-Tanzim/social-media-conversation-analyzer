import os
import pandas as pd
from analyzer import load_data, get_summary_stats

def test_analyzer():
    print("Testing data loading and parsing...")
    df = load_data("takapay_sample_data.csv")
    
    assert df is not None, "DataFrame is None"
    assert not df.empty, "DataFrame is empty"
    print(f"Dataset successfully loaded with {len(df)} rows.")
    
    # Assert columns exist
    required_cols = ['corrected_sentiment', 'corrected_sentiment_score', 'is_mislabeled', 'mentions_competitor']
    for col in required_cols:
        assert col in df.columns, f"Missing required column: {col}"
    print("All required enrichment columns created.")
    
    # Get stats
    stats = get_summary_stats(df)
    print("Summary Stats:")
    for key, value in stats.items():
        print(f"  {key}: {value}")
        
    # Check some mislabeled stats
    print(f"Mislabeled posts flagged: {stats['mislabeled_count']} ({stats['mislabeled_pct']:.2f}%)")
    print(f"Competitor mentions: {stats['competitor_mentions']}")
    
    print("Tests completed successfully!")

if __name__ == "__main__":
    test_analyzer()
