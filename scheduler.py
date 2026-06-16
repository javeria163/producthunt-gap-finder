import schedule
import time
from scraper import fetch_products
from embeddings import create_embeddings
from clustering import cluster_products
from analyzer import analyze_gaps

def run_pipeline():
    """Run the full pipeline: scrape → embed → cluster → analyze."""
    print("\n🚀 Starting weekly pipeline run...")
    
    print("\n📡 Step 1: Scraping ProductHunt...")
    fetch_products(days_back=7)  # Only fetch last 7 days on weekly runs
    
    print("\n🧠 Step 2: Creating embeddings...")
    create_embeddings()
    
    print("\n🔍 Step 3: Clustering products...")
    cluster_products()
    
    print("\n📊 Step 4: Analyzing gaps...")
    analyze_gaps()
    
    print("\n✅ Weekly pipeline complete! Dashboard updated.")

if __name__ == "__main__":
    print("⏰ Scheduler started — pipeline runs every Monday at 9:00 AM")
    print("Running pipeline once now to verify everything works...")
    
    # Schedule weekly run every Monday at 9am
    schedule.every().monday.at("09:00").do(run_pipeline)
    
    # Run once immediately to test
    run_pipeline()
    
    # Keep running
    while True:
        schedule.run_pending()
        time.sleep(60)