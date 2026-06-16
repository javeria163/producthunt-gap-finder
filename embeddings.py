import json
import numpy as np
import os
from sentence_transformers import SentenceTransformer
from scraper import load_products

def create_embeddings():
    """Convert product descriptions into vector embeddings."""
    
    # Load products
    products = load_products()
    print(f"🧠 Creating embeddings for {len(products)} products...")
    
    # Combine name + tagline + description for richer embeddings
    texts = []
    for p in products:
        text = f"{p['name']}. {p['tagline']}. {p.get('description', '')}. Topics: {', '.join(p.get('topics', []))}"
        texts.append(text)
    
    # Load the embedding model (free, runs locally)
    print("📥 Loading embedding model (first time may take a minute)...")
    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    # Create embeddings
    print("⚙️ Generating embeddings...")
    embeddings = model.encode(texts, show_progress_bar=True, batch_size=32)
    
    # Save embeddings
    np.save("data/embeddings.npy", embeddings)
    print(f"💾 Saved embeddings with shape {embeddings.shape} to data/embeddings.npy")
    
    return embeddings, products

if __name__ == "__main__":
    embeddings, products = create_embeddings()
    print(f"\n✅ Done! Each product is now a vector of {embeddings.shape[1]} numbers.")