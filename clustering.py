import json
import numpy as np
import umap
import hdbscan
from scraper import load_products

def cluster_products():
    """Cluster products using UMAP + HDBSCAN to find market gaps."""
    
    # Load embeddings and products
    print("📂 Loading embeddings...")
    embeddings = np.load("data/embeddings.npy")
    products = load_products()
    
    print(f"⚙️ Reducing dimensions with UMAP...")
    reducer = umap.UMAP(
        n_components=2,
        n_neighbors=15,
        min_dist=0.1,
        random_state=42
    )
    reduced = reducer.fit_transform(embeddings)
    
    print("🔍 Clustering with HDBSCAN...")
    clusterer = hdbscan.HDBSCAN(
        min_cluster_size=5,
        min_samples=3,
        prediction_data=True
    )
    labels = clusterer.fit_predict(reduced)
    
    # Analyze clusters
    unique_labels = set(labels)
    n_clusters = len(unique_labels) - (1 if -1 in unique_labels else 0)
    n_noise = list(labels).count(-1)
    
    print(f"\n📊 Found {n_clusters} clusters and {n_noise} outlier products")
    
    # Build cluster data
    clusters = {}
    for i, (product, label, coords) in enumerate(zip(products, labels, reduced)):
        label = int(label)
        if label not in clusters:
            clusters[label] = {
                "id": label,
                "products": [],
                "x_coords": [],
                "y_coords": []
            }
        clusters[label]["products"].append(product)
        clusters[label]["x_coords"].append(float(coords[0]))
        clusters[label]["y_coords"].append(float(coords[1]))
    
    # Find market gaps (small clusters = underserved niches)
    print("\n🎯 Identifying market gaps (small clusters)...")
    gaps = []
    for label, cluster in clusters.items():
        if label == -1:
            continue  # Skip noise
        size = len(cluster["products"])
        avg_votes = sum(p["votes"] for p in cluster["products"]) / size
        topics = []
        for p in cluster["products"]:
            topics.extend(p.get("topics", []))
        top_topics = list(set(topics))[:5]
        
        cluster_info = {
            "cluster_id": label,
            "size": size,
            "avg_votes": round(avg_votes, 1),
            "top_topics": top_topics,
            "sample_products": [p["name"] for p in cluster["products"][:3]],
            "is_gap": size <= 8,  # Small clusters = market gaps
            "x": float(np.mean(cluster["x_coords"])),
            "y": float(np.mean(cluster["y_coords"])),
            "all_x": cluster["x_coords"],
            "all_y": cluster["y_coords"],
            "all_products": cluster["products"]
        }
        gaps.append(cluster_info)
    
    # Sort by size
    gaps.sort(key=lambda x: x["size"])
    
    # Save results
    import json
    save_data = []
    for g in gaps:
        save_item = {k: v for k, v in g.items() if k not in ["all_x", "all_y", "all_products"]}
        save_data.append(save_item)
    
    with open("data/clusters.json", "w") as f:
        json.dump(save_data, f, indent=2)
    
    # Save full coords for dashboard
    coords_data = {
        "x": reduced[:, 0].tolist(),
        "y": reduced[:, 1].tolist(),
        "labels": labels.tolist(),
        "names": [p["name"] for p in products],
        "taglines": [p["tagline"] for p in products],
        "votes": [p["votes"] for p in products]
    }
    with open("data/coords.json", "w") as f:
        json.dump(coords_data, f)
    
    print(f"💾 Saved cluster data to data/clusters.json")
    print(f"💾 Saved coordinates to data/coords.json")
    
    # Print gap summary
    gap_clusters = [g for g in gaps if g["is_gap"]]
    print(f"\n🎯 Found {len(gap_clusters)} potential market gaps!")
    for g in gap_clusters[:5]:
        print(f"  Cluster {g['cluster_id']}: {g['size']} products, avg {g['avg_votes']} votes")
        print(f"    Topics: {', '.join(g['top_topics'])}")
        print(f"    Examples: {', '.join(g['sample_products'])}")
    
    return gaps, reduced, labels

if __name__ == "__main__":
    gaps, reduced, labels = cluster_products()
    print(f"\n✅ Clustering complete!")