import json
import os
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import uvicorn
import markdown

app = FastAPI()

def load_data():
    with open("data/coords.json", "r") as f:
        coords = json.load(f)
    with open("data/clusters.json", "r") as f:
        clusters = json.load(f)
    with open("data/report.md", "r", encoding="utf-8") as f:
        report = f.read()
    return coords, clusters, report

@app.get("/", response_class=HTMLResponse)
def index():
    coords, clusters, report = load_data()
    
    # Prepare data for chart
    gap_clusters = [c for c in clusters if c["is_gap"]]
    normal_clusters = [c for c in clusters if not c["is_gap"] and c["cluster_id"] != -1]
    
    # Convert markdown to HTML
    report_html = markdown.markdown(report)
    
    coords_json = json.dumps(coords)
    clusters_json = json.dumps(clusters)
    
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ProductHunt Gap Finder</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: 'Segoe UI', sans-serif; 
            background: #0d1117; 
            color: #e6edf3;
        }}
        header {{
            background: linear-gradient(135deg, #1a1a2e, #16213e);
            padding: 20px 40px;
            border-bottom: 1px solid #30363d;
            display: flex;
            align-items: center;
            gap: 15px;
        }}
        header h1 {{ 
            font-size: 24px; 
            color: #58a6ff;
        }}
        header p {{ color: #8b949e; font-size: 14px; }}
        .stats {{
            display: flex;
            gap: 20px;
            padding: 20px 40px;
            background: #161b22;
            border-bottom: 1px solid #30363d;
        }}
        .stat-card {{
            background: #1c2128;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 15px 25px;
            text-align: center;
        }}
        .stat-card .number {{ 
            font-size: 32px; 
            font-weight: bold; 
            color: #58a6ff; 
        }}
        .stat-card .label {{ 
            font-size: 12px; 
            color: #8b949e; 
            margin-top: 4px;
        }}
        .gap-badge {{ color: #f85149; }}
        .main {{
            display: grid;
            grid-template-columns: 1fr 380px;
            height: calc(100vh - 160px);
        }}
        #chart {{ width: 100%; height: 100%; }}
        .sidebar {{
            background: #161b22;
            border-left: 1px solid #30363d;
            overflow-y: auto;
            padding: 20px;
        }}
        .tabs {{
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
        }}
        .tab {{
            padding: 8px 16px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 13px;
            border: 1px solid #30363d;
            background: #1c2128;
            color: #8b949e;
        }}
        .tab.active {{
            background: #58a6ff;
            color: white;
            border-color: #58a6ff;
        }}
        .tab-content {{ display: none; }}
        .tab-content.active {{ display: block; }}
        .gap-item {{
            background: #1c2128;
            border: 1px solid #30363d;
            border-radius: 8px;
            padding: 12px;
            margin-bottom: 10px;
            cursor: pointer;
            transition: border-color 0.2s;
        }}
        .gap-item:hover {{ border-color: #f85149; }}
        .gap-item h4 {{ color: #f85149; font-size: 13px; margin-bottom: 6px; }}
        .gap-item p {{ color: #8b949e; font-size: 12px; }}
        .gap-item .topics {{
            display: flex;
            flex-wrap: wrap;
            gap: 4px;
            margin-top: 6px;
        }}
        .topic-tag {{
            background: #21262d;
            border: 1px solid #30363d;
            border-radius: 4px;
            padding: 2px 6px;
            font-size: 10px;
            color: #58a6ff;
        }}
        .report-content {{
            font-size: 13px;
            line-height: 1.7;
            color: #c9d1d9;
        }}
        .report-content h1 {{ color: #58a6ff; margin: 15px 0 8px; font-size: 16px; }}
        .report-content h2 {{ color: #58a6ff; margin: 15px 0 8px; font-size: 15px; }}
        .report-content h3 {{ color: #79c0ff; margin: 12px 0 6px; font-size: 14px; }}
        .report-content strong {{ color: #e6edf3; }}
        .report-content p {{ margin-bottom: 10px; }}
        .report-content ul, .report-content ol {{ 
            padding-left: 20px; 
            margin-bottom: 10px;
        }}
        .report-content li {{ margin-bottom: 4px; }}
    </style>
</head>
<body>
    <header>
        <div>
            <h1>🔍 ProductHunt Gap Finder</h1>
            <p>AI-powered market gap analysis — find underserved niches before anyone else</p>
        </div>
    </header>
    
    <div class="stats">
        <div class="stat-card">
            <div class="number">{len(coords["x"])}</div>
            <div class="label">Products Analyzed</div>
        </div>
        <div class="stat-card">
            <div class="number">{len(clusters)}</div>
            <div class="label">Clusters Found</div>
        </div>
        <div class="stat-card">
            <div class="number gap-badge">{len(gap_clusters)}</div>
            <div class="label">Market Gaps 🎯</div>
        </div>
        <div class="stat-card">
            <div class="number">{len(normal_clusters)}</div>
            <div class="label">Saturated Niches</div>
        </div>
    </div>
    
    <div class="main">
        <div id="chart"></div>
        <div class="sidebar">
            <div class="tabs">
                <div class="tab active" onclick="showTab('gaps', this)">🎯 Gaps</div>
                <div class="tab" onclick="showTab('report', this)">📊 Report</div>
            </div>
            
            <div id="gaps" class="tab-content active">
                <p style="color:#8b949e; font-size:12px; margin-bottom:15px;">
                    Small clusters = underserved niches = opportunity!
                </p>
                {"".join([f'''
                <div class="gap-item">
                    <h4>Gap #{g["cluster_id"]} — {g["size"]} products</h4>
                    <p>Avg votes: {g["avg_votes"]} | Topics: {len(g["top_topics"])}</p>
                    <div class="topics">
                        {"".join([f'<span class="topic-tag">{t}</span>' for t in g["top_topics"][:4]])}
                    </div>
                    <p style="margin-top:6px;">Examples: {", ".join(g["sample_products"])}</p>
                </div>
                ''' for g in gap_clusters[:20]])}
            </div>
            
            <div id="report" class="tab-content">
                <div class="report-content">{report_html}</div>
            </div>
        </div>
    </div>

    <script>
        const coords = {coords_json};
        const clusters = {clusters_json};
        
        const colors = coords.labels.map(l => l === -1 ? '#30363d' : (clusters.find(c => c.cluster_id === l)?.is_gap ? '#f85149' : '#58a6ff'));
        const sizes = coords.labels.map(l => l === -1 ? 4 : 7);
        
        const trace = {{
            x: coords.x,
            y: coords.y,
            mode: 'markers',
            type: 'scatter',
            marker: {{ color: colors, size: sizes, opacity: 0.8 }},
            text: coords.names.map((n, i) => `${{n}}<br>${{coords.taglines[i]}}<br>Votes: ${{coords.votes[i]}}`),
            hovertemplate: '%{{text}}<extra></extra>'
        }};
        
        const layout = {{
            paper_bgcolor: '#0d1117',
            plot_bgcolor: '#0d1117',
            font: {{ color: '#e6edf3' }},
            xaxis: {{ showgrid: false, zeroline: false, showticklabels: false }},
            yaxis: {{ showgrid: false, zeroline: false, showticklabels: false }},
            margin: {{ t: 20, b: 20, l: 20, r: 20 }},
            showlegend: false,
            annotations: [
                {{ x: 0.02, y: 0.98, xref: 'paper', yref: 'paper', text: '🔴 Market Gap (underserved)', showarrow: false, font: {{ color: '#f85149', size: 12 }} }},
                {{ x: 0.02, y: 0.94, xref: 'paper', yref: 'paper', text: '🔵 Saturated niche', showarrow: false, font: {{ color: '#58a6ff', size: 12 }} }}
            ]
        }};
        
        Plotly.newPlot('chart', [trace], layout, {{responsive: true}});
        
        function showTab(name, el) {{
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
            document.getElementById(name).classList.add('active');
            el.classList.add('active');
        }}
    </script>
</body>
</html>"""
    return HTMLResponse(content=html)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)