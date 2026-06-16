import requests
import json
import os
import time
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("PRODUCTHUNT_DEVELOPER_TOKEN")

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
    "Accept": "application/json"
}

GRAPHQL_URL = "https://api.producthunt.com/v2/api/graphql"

def fetch_products(days_back=180):
    """Fetch products from ProductHunt for the last 6 months."""
    all_products = []
    
    # Calculate date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days_back)
    
    cursor = None
    page = 1
    
    print(f"🔍 Fetching ProductHunt launches from last {days_back} days...")
    
    while True:
        # GraphQL query
        after_clause = f', after: "{cursor}"' if cursor else ''
        
        query = f"""
        {{
          posts(first: 50, order: NEWEST{after_clause}) {{
            pageInfo {{
              hasNextPage
              endCursor
            }}
            edges {{
              node {{
                id
                name
                tagline
                description
                votesCount
                createdAt
                website
                topics {{
                  edges {{
                    node {{
                      name
                    }}
                  }}
                }}
              }}
            }}
          }}
        }}
        """
        
        response = requests.post(
            GRAPHQL_URL,
            json={"query": query},
            headers=HEADERS
        )
        
        if response.status_code != 200:
            print(f"❌ Error: {response.status_code} - {response.text}")
            break
            
        data = response.json()
        
        if "errors" in data:
            print(f"❌ GraphQL Error: {data['errors']}")
            break
        
        posts = data["data"]["posts"]
        edges = posts["edges"]
        
        if not edges:
            break
        
        for edge in edges:
            node = edge["node"]
            
            # Parse date
            created_at = datetime.fromisoformat(node["createdAt"].replace("Z", "+00:00"))
            
            # Stop if we've gone past our date range
            if created_at < start_date.replace(tzinfo=created_at.tzinfo):
                print(f"✅ Reached date limit. Stopping.")
                save_products(all_products)
                return all_products
            
            # Extract topics
            topics = [t["node"]["name"] for t in node["topics"]["edges"]]
            
            product = {
                "id": node["id"],
                "name": node["name"],
                "tagline": node["tagline"],
                "description": node["description"] or node["tagline"],
                "votes": node["votesCount"],
                "created_at": node["createdAt"],
                "website": node["website"],
                "topics": topics
            }
            
            all_products.append(product)
        
        print(f"📦 Page {page}: collected {len(all_products)} products so far...")
        
        # Check if there are more pages
        page_info = posts["pageInfo"]
        if not page_info["hasNextPage"]:
            break
            
        cursor = page_info["endCursor"]
        page += 1
        
        # Be respectful to the API
        time.sleep(1)
    
    save_products(all_products)
    return all_products

def save_products(products):
    """Save products to a JSON file, avoiding duplicates."""
    filepath = "data/products.json"
    
    # Load existing products if file exists
    existing = []
    if os.path.exists(filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            existing = json.load(f)
    
    # Merge and remove duplicates by id
    existing_ids = {p["id"] for p in existing}
    new_products = [p for p in products if p["id"] not in existing_ids]
    all_products = existing + new_products
    
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(all_products, f, indent=2, ensure_ascii=False)
    print(f"💾 Saved {len(all_products)} total products ({len(new_products)} new) to {filepath}")

def load_products():
    """Load products from JSON file."""
    filepath = "data/products.json"
    if not os.path.exists(filepath):
        print("No data found. Running scraper first...")
        return fetch_products()
    
    with open(filepath, "r", encoding="utf-8") as f:
        products = json.load(f)
    print(f"📂 Loaded {len(products)} products from {filepath}")
    return products

if __name__ == "__main__":
    products = fetch_products(days_back=180)
    print(f"\n✅ Done! Fetched {len(products)} products total.")