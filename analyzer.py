import json
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def load_clusters():
    """Load cluster data."""
    with open("data/clusters.json", "r") as f:
        return json.load(f)

def analyze_gaps():
    """Use Groq AI to write a market opportunity report."""
    
    clusters = load_clusters()
    
    # Get top gap clusters
    gap_clusters = [c for c in clusters if c["is_gap"]]
    gap_clusters.sort(key=lambda x: x["avg_votes"], reverse=True)
    top_gaps = gap_clusters[:10]
    
    print(f"🤖 Analyzing {len(top_gaps)} market gaps with Groq AI...")
    
    # Build context for the LLM
    gaps_text = ""
    for i, gap in enumerate(top_gaps, 1):
        gaps_text += f"""
Gap #{i}:
- Size: {gap['size']} products (small = underserved)
- Average votes: {gap['avg_votes']}
- Topics: {', '.join(gap['top_topics'])}
- Example products: {', '.join(gap['sample_products'])}
"""
    
    prompt = f"""You are a startup market analyst. Based on ProductHunt data, I found these underserved market niches (small clusters = few competing products):

{gaps_text}

Write a professional "Market Opportunity Report" with:
1. Executive Summary (2-3 sentences)
2. Top 5 Market Gaps (for each: opportunity name, why it's underserved, target audience, product idea)
3. Recommended Action (which gap to build in first)
4. Risk Assessment (brief)

Be specific, actionable, and write like a VC analyst. Use the actual product examples as evidence."""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are an expert startup market analyst and VC researcher."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=2000,
        temperature=0.7
    )
    
    report = response.choices[0].message.content
    
    # Save report
    with open("data/report.md", "w", encoding="utf-8") as f:
        f.write("# 📊 ProductHunt Market Gap Analysis Report\n\n")
        f.write(report)
    
    print("💾 Saved report to data/report.md")
    print("\n" + "="*60)
    print(report)
    print("="*60)
    
    return report

if __name__ == "__main__":
    analyze_gaps()