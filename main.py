import argparse
from scraper import fetch_products, load_products
from embeddings import create_embeddings
from clustering import cluster_products
from analyzer import analyze_gaps
import uvicorn

def run_full_pipeline():
    """Run the complete pipeline from scratch."""
    print("🚀 Running full ProductHunt Gap Finder pipeline...\n")
    
    print("📡 Step 1/4: Scraping ProductHunt...")
    fetch_products(days_back=180)
    
    print("\n🧠 Step 2/4: Creating embeddings...")
    create_embeddings()
    
    print("\n🔍 Step 3/4: Clustering products...")
    cluster_products()
    
    print("\n📊 Step 4/4: Analyzing market gaps...")
    analyze_gaps()
    
    print("\n✅ Pipeline complete! Starting dashboard...")
    uvicorn.run("dashboard:app", host="0.0.0.0", port=8000, reload=False)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="ProductHunt Gap Finder")
    parser.add_argument("--mode", choices=["pipeline", "dashboard", "scrape", "analyze"], 
                       default="dashboard",
                       help="Mode to run")
    
    args = parser.parse_args()
    
    if args.mode == "pipeline":
        run_full_pipeline()
    elif args.mode == "dashboard":
        print("🌐 Starting dashboard at http://localhost:8000")
        uvicorn.run("dashboard:app", host="0.0.0.0", port=8000, reload=True)
    elif args.mode == "scrape":
        fetch_products(days_back=180)
    elif args.mode == "analyze":
        analyze_gaps()