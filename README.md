# 🔍 ProductHunt Gap Finder

An AI-powered market gap analysis agent that scrapes ProductHunt, clusters products using NLP embeddings, identifies underserved niches, and generates a weekly opportunity report — all visualized in an interactive dashboard.

---

## 📸 Demo

### 🗺️ Full Gap Map Dashboard
![Full Dashboard](screenshot1.png)

### 🔴 Zoomed In on Market Gap Cluster
![Cluster Zoom](screenshot2.png)

### 📊 AI Generated Market Report
![AI Report](screenshot3.png)

### 📡 Live Data Pipeline
![Scraper Running](screenshot4.png)

---

## ✨ Features

| Feature | Description |
|---|---|
| 📡 Data Pipeline | Scrapes 1000+ ProductHunt launches automatically |
| 🧠 NLP Embeddings | Converts product descriptions into semantic vectors |
| 🔍 UMAP + HDBSCAN | Reduces dimensions and clusters similar products |
| 🎯 Gap Detection | Identifies underserved niches (small clusters) |
| 🤖 AI Analysis | Groq LLM writes a professional opportunity report |
| 📊 Dashboard | Interactive gap map with hover tooltips |
| ⏰ Scheduler | Runs automatically every Monday at 9AM |

---

## 🧠 How It Works
ProductHunt API → 1292 Products

↓

Sentence Transformers → 384-dim Embeddings

↓

UMAP → 2D Reduction

↓

HDBSCAN → 116 Clusters

↓

Gap Detection → 62 Underserved Niches

↓

Groq LLM → Market Opportunity Report

↓

FastAPI Dashboard → Interactive Visualization

---

## 🚀 Getting Started

### 1. Clone the repo
```bash
git clone https://github.com/javeria163/producthunt-gap-finder
cd producthunt-gap-finder
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install requests python-dotenv groq umap-learn hdbscan scikit-learn sentence-transformers fastapi uvicorn plotly pandas schedule markdown
```

### 4. Set up `.env`
PRODUCTHUNT_API_KEY=your_key_here

PRODUCTHUNT_API_SECRET=your_secret_here

PRODUCTHUNT_DEVELOPER_TOKEN=your_token_here

GROQ_API_KEY=your_groq_key_here

Get ProductHunt API keys at [api.producthunt.com](https://api.producthunt.com)
Get Groq API key at [console.groq.com](https://console.groq.com)

### 5. Run the full pipeline
```bash
python main.py --mode pipeline
```

### 6. Or just launch the dashboard
```bash
python main.py --mode dashboard
```

Open `http://localhost:8000`

---

## 🎮 How to Use

**Run individual steps:**
```bash
python scraper.py      # Collect ProductHunt data
python embeddings.py   # Generate NLP embeddings
python clustering.py   # Cluster and find gaps
python analyzer.py     # Generate AI report
python dashboard.py    # Launch dashboard
```

**Run automatically every week:**
```bash
python scheduler.py
```

---

## 🛠️ Tech Stack

- **Python 3.11**
- **ProductHunt GraphQL API** — data collection
- **Sentence Transformers** — NLP embeddings (all-MiniLM-L6-v2)
- **UMAP** — dimensionality reduction
- **HDBSCAN** — density-based clustering
- **Groq API** (llama-3.3-70b-versatile) — market analysis
- **FastAPI + Uvicorn** — web dashboard
- **Plotly** — interactive visualizations
- **Schedule** — automated weekly runs

---

## 📁 Project Structure
producthunt-gap-finder/

├── data/

│   ├── products.json       # 1292 scraped ProductHunt products

│   ├── clusters.json       # 116 clusters with gap analysis

│   ├── coords.json         # 2D UMAP coordinates for visualization

│   └── report.md           # AI-generated market opportunity report

├── scraper.py              # ProductHunt API data collection

├── embeddings.py           # Sentence transformer embeddings

├── clustering.py           # UMAP + HDBSCAN clustering

├── analyzer.py             # Groq LLM market analysis

├── dashboard.py            # FastAPI interactive dashboard

├── scheduler.py            # Weekly automated pipeline

├── main.py                 # Entry point with CLI modes

├── .env                    # API keys (never committed)

└── README.md               # Project documentation

---

## 📊 Results

- **1,292 products** analyzed from last 6 months
- **116 clusters** of similar products found
- **62 market gaps** identified
- **54 saturated niches** mapped
- Weekly automated reports generated every Monday

---

## 👩‍💻 Author

**javeria163** — [github.com/javeria163](https://github.com/javeria163)