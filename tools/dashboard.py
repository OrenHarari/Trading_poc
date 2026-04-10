"""
Trading Dashboard — Real-time Performance & Results Visualization
"""

import json
from pathlib import Path
from datetime import datetime


def load_iterations():
    """Load all iterations from logs/iterations.jsonl"""
    iterations = []
    log_file = Path("logs/iterations.jsonl")
    
    if not log_file.exists():
        return iterations
    
    with open(log_file, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                try:
                    iterations.append(json.loads(line))
                except:
                    pass
    
    return iterations


def safe_float(val):
    """Safely convert to float"""
    if val == "N/A" or val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)
    if isinstance(val, str):
        clean = val.replace("$", "").replace("%", "").strip()
        if "nan" in clean.lower():
            return None
        try:
            return float(clean)
        except:
            return None
    return None


def generate_dashboard():
    """Generate comprehensive HTML dashboard"""
    iterations = load_iterations()
    
    if not iterations:
        iter_rows = ""
        html = "<h2>⏳ No iterations yet. System is running...</h2>"
        stats = {"count": 0, "profitable": 0, "best_sharpe": "N/A"}
    else:
        iter_rows = ""
        best_sharpe = float('-inf')
        best_iter = None
        profitable_count = 0
        
        for it in iterations:
            status = it.get("status", "UNKNOWN")
            status_icon = "✅" if status == "SUCCESS_ALL_TARGETS_MET" else "⚠️" if status == "FAILED" else "•"
            
            metrics = it.get("metrics", {})
            sharpe = safe_float(metrics.get("sharpe_oos"))
            pnl = safe_float(metrics.get("total_pnl_oos"))
            drawdown = safe_float(metrics.get("max_drawdown"))
            win_rate = safe_float(metrics.get("win_rate"))
            
            if sharpe is not None and sharpe > best_sharpe:
                best_sharpe = sharpe
                best_iter = it['iteration']
            
            if status == "SUCCESS_ALL_TARGETS_MET":
                profitable_count += 1
            
            sharpe_str = f"{sharpe:.2f}" if sharpe is not None else "N/A"
            drawdown_str = f"{drawdown:.1%}" if drawdown is not None else "N/A"
            win_rate_str = f"{win_rate:.1%}" if win_rate is not None else "N/A"
            pnl_str = f"${pnl:,.2f}" if pnl is not None else "N/A"
            
            edge = it.get("edge_hypothesis", "")[:50]
            
            iter_rows += f"""
            <tr>
                <td class="iteration-num">{status_icon} #{it['iteration']}</td>
                <td class="edge">{edge}...</td>
                <td class="metric">{sharpe_str}</td>
                <td class="metric">{drawdown_str}</td>
                <td class="metric">{win_rate_str}</td>
                <td class="metric">{pnl_str}</td>
                <td><span class="status-badge {status.lower()}">{status}</span></td>
            </tr>
            """
        
        best_sharpe_str = f"{best_sharpe:.2f}" if best_iter else "N/A"
        stats = {"count": len(iterations), "profitable": profitable_count, "best_sharpe": best_sharpe_str}
        
        html = f"""
        <div class="summary-cards">
            <div class="card">
                <div class="card-value">{len(iterations)}</div>
                <div class="card-label">Iterations Completed</div>
            </div>
            <div class="card">
                <div class="card-value">{profitable_count}</div>
                <div class="card-label">Profitable Strategies</div>
            </div>
            <div class="card">
                <div class="card-value">{best_sharpe_str}</div>
                <div class="card-label">Best Sharpe OOS</div>
            </div>
            <div class="card">
                <div class="card-value">{datetime.now().strftime('%H:%M:%S')}</div>
                <div class="card-label">Last Update</div>
            </div>
        </div>
        
        <table class="iterations-table">
            <thead>
                <tr>
                    <th>Iteration</th>
                    <th>Strategy</th>
                    <th>Sharpe OOS</th>
                    <th>Max Drawdown</th>
                    <th>Win Rate</th>
                    <th>PnL OOS</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
                {iter_rows}
            </tbody>
        </table>
        """
    
    full_html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Trading Agents Dashboard</title>
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            
            body {{
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                background: linear-gradient(135deg, #0f172a 0%, #1a1f3a 100%);
                color: #e2e8f0;
                min-height: 100vh;
                padding: 20px;
            }}
            
            .container {{
                max-width: 1200px;
                margin: 0 auto;
            }}
            
            header {{
                margin-bottom: 30px;
                text-align: center;
            }}
            
            h1 {{
                font-size: 2.5em;
                font-weight: 700;
                background: linear-gradient(135deg, #60a5fa 0%, #3b82f6 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                margin-bottom: 10px;
            }}
            
            .subtitle {{
                font-size: 1.1em;
                color: #94a3b8;
            }}
            
            .summary-cards {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 20px;
                margin-bottom: 30px;
            }}
            
            .card {{
                background: linear-gradient(135deg, rgba(96, 165, 250, 0.1) 0%, rgba(59, 130, 246, 0.05) 100%);
                border: 1px solid rgba(96, 165, 250, 0.3);
                border-radius: 12px;
                padding: 20px;
                text-align: center;
                transition: all 0.3s ease;
            }}
            
            .card:hover {{
                border-color: rgba(96, 165, 250, 0.8);
                background: linear-gradient(135deg, rgba(96, 165, 250, 0.2) 0%, rgba(59, 130, 246, 0.1) 100%);
                transform: translateY(-5px);
            }}
            
            .card-value {{
                font-size: 2.5em;
                font-weight: 700;
                color: #60a5fa;
                margin-bottom: 10px;
            }}
            
            .card-label {{
                font-size: 0.9em;
                color: #94a3b8;
                text-transform: uppercase;
                letter-spacing: 0.1em;
            }}
            
            .iterations-table {{
                width: 100%;
                border-collapse: collapse;
                background: rgba(15, 23, 42, 0.5);
                border: 1px solid rgba(96, 165, 250, 0.2);
                border-radius: 8px;
                overflow: hidden;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
            }}
            
            thead {{
                background: linear-gradient(135deg, rgba(96, 165, 250, 0.2) 0%, rgba(59, 130, 246, 0.1) 100%);
                border-bottom: 2px solid rgba(96, 165, 250, 0.3);
            }}
            
            th {{
                padding: 15px 12px;
                text-align: left;
                font-weight: 600;
                color: #60a5fa;
                font-size: 0.9em;
                text-transform: uppercase;
                letter-spacing: 0.05em;
            }}
            
            td {{
                padding: 12px;
                border-bottom: 1px solid rgba(96, 165, 250, 0.1);
                font-size: 0.95em;
            }}
            
            tbody tr:hover {{
                background: rgba(96, 165, 250, 0.1);
            }}
            
            tbody tr:last-child td {{
                border-bottom: none;
            }}
            
            .iteration-num {{
                font-weight: 600;
                color: #60a5fa;
            }}
            
            .edge {{
                color: #cbd5e1;
                font-size: 0.9em;
                max-width: 300px;
                overflow: hidden;
                text-overflow: ellipsis;
                white-space: nowrap;
            }}
            
            .metric {{
                text-align: right;
                font-family: 'Monaco', 'Courier New', monospace;
                color: #a5f3fc;
            }}
            
            .status-badge {{
                display: inline-block;
                padding: 4px 12px;
                border-radius: 20px;
                font-size: 0.85em;
                font-weight: 600;
                text-transform: uppercase;
            }}
            
            .status-badge.completed {{
                background: rgba(34, 197, 94, 0.2);
                color: #86efac;
                border: 1px solid rgba(34, 197, 94, 0.4);
            }}
            
            .status-badge.failed {{
                background: rgba(239, 68, 68, 0.2);
                color: #fca5a5;
                border: 1px solid rgba(239, 68, 68, 0.4);
            }}
            
            .status-badge.success_all_targets_met {{
                background: rgba(34, 197, 94, 0.3);
                color: #4ade80;
                border: 1px solid rgba(34, 197, 94, 0.6);
            }}
            
            footer {{
                margin-top: 40px;
                text-align: center;
                color: #64748b;
                font-size: 0.9em;
            }}
            
            .refresh-info {{
                text-align: center;
                margin-top: 20px;
                color: #94a3b8;
                font-size: 0.9em;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <h1>📊 Trading Agents Dashboard</h1>
                <p class="subtitle">Multi-Agent Strategy Optimization System</p>
            </header>
            
            <main>
                {html}
            </main>
            
            <div class="refresh-info">
                <p>🔄 Dashboard updates every 30 seconds</p>
                <p>📁 Data: logs/iterations.jsonl • backtests/iter_XXX/</p>
            </div>
            
            <footer>
                <p>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                <p>Trading Stock System © 2026</p>
            </footer>
        </div>
        
        <script>
            setTimeout(() => {{ location.reload(); }}, 30000);
        </script>
    </body>
    </html>
    """
    
    return full_html


def save_dashboard(output_path: str = "backtests/dashboard.html"):
    """Generate and save dashboard"""
    html = generate_dashboard()
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
    return output_path


if __name__ == "__main__":
    dashboard_path = save_dashboard()
    print(f"✅ Dashboard: {dashboard_path}")
    print(f"📂 Open: file:///{Path(dashboard_path).absolute()}")
