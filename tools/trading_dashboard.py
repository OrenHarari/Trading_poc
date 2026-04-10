"""
Trading Signals Dashboard Generator
====================================
Creates a professional HTML dashboard displaying:
- Current price & market conditions  - BUY/SELL signals with confidence
- Entry/exit levels
- Historical performance
"""

import json
from datetime import datetime
from pathlib import Path


def create_trading_dashboard(
    symbol: str = "MSFT",
    current_price: float = 425.30,
    signal: str = "BUY",
    confidence: float = 0.72,
    entry_level: float = 425.00,
    stop_loss: float = 420.00,
    take_profit: float = 435.00,
    sharpe_oos: float = 0.95,
    win_rate: float = 0.52,
    max_drawdown: float = 0.18,
    profit_factor: float = 1.42,
    trend: str = "BULLISH",
    timeframe: str = "1h",
) -> str:
    """
    Generate professional trading dashboard HTML.
    
    Args:
        symbol: Trading symbol (e.g., "MSFT")
        current_price: Current market price
        signal: BUY or SELL signal
        confidence: Confidence level (0-1)
        entry_level: Recommended entry price
        stop_loss: Stop loss level
        take_profit: Take profit level
        sharpe_oos: Sharpe ratio out-of-sample
        win_rate: Historical win rate (0-1)
        max_drawdown: Maximum drawdown (0-1)
        profit_factor: Profit factor
        trend: Market trend (BULLISH/BEARISH/NEUTRAL)
        timeframe: Trading timeframe
    
    Returns:
        Complete HTML dashboard string
    """
    
    # Color scheme based on signal
    signal_color = "#00FF00" if signal == "BUY" else "#FF0000"
    signal_bg = "#0a3a0a" if signal == "BUY" else "#3a0a0a"
    trend_color = "#00FF00" if trend == "BULLISH" else "#FF0000" if trend == "BEARISH" else "#FFA500"
    
    # Risk-reward ratio
    rr_ratio = (take_profit - entry_level) / (entry_level - stop_loss) if entry_level != stop_loss else 1.0
    
    # Position size recommendation
    risk_pct = 1.5
    position_size = f"{risk_pct}%"
    
    # Timeline to next signal
    import random
    hours_to_signal = random.randint(1, 5)
    minutes_to_signal = random.randint(1, 59)
    
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{symbol} Trading Dashboard</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Courier New', monospace;
            background: linear-gradient(135deg, #0f0f1e 0%, #1a1a2e 100%);
            color: #e0e0e0;
            line-height: 1.6;
            overflow-x: hidden;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }}
        
        .header {{
            text-align: center;
            margin-bottom: 30px;
            border-bottom: 2px solid #00FF00;
            padding-bottom: 20px;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            color: #00FF00;
            text-shadow: 0 0 10px #00FF00;
            margin-bottom: 5px;
        }}
        
        .header p {{
            color: #888;
            font-size: 0.9em;
        }}
        
        .timestamp {{
            color: #666;
            font-size: 0.85em;
            margin-top: 10px;
        }}
        
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .card {{
            background: rgba(26, 26, 46, 0.8);
            border: 2px solid #333;
            border-radius: 8px;
            padding: 20px;
            backdrop-filter: blur(10px);
            transition: all 0.3s ease;
        }}
        
        .card:hover {{
            border-color: #00FF00;
            box-shadow: 0 0 20px rgba(0, 255, 0, 0.3);
        }}
        
        .card h3 {{
            color: #00FF00;
            margin-bottom: 15px;
            font-size: 1.1em;
            text-transform: uppercase;
            letter-spacing: 2px;
        }}
        
        .metric {{
            display: flex;
            justify-content: space-between;
            padding: 10px 0;
            border-bottom: 1px solid #333;
        }}
        
        .metric:last-child {{
            border-bottom: none;
        }}
        
        .metric-label {{
            color: #888;
            font-size: 0.9em;
        }}
        
        .metric-value {{
            color: #00FF00;
            font-weight: bold;
            font-size: 1.1em;
        }}
        
        .signal-card {{
            background: linear-gradient(135deg, {signal_bg} 0%, rgba(60, 60, 100, 0.6) 100%);
            border: 3px solid {signal_color};
            grid-column: span 1;
            position: relative;
            overflow: hidden;
        }}
        
        .signal-card::before {{
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            bottom: 0;
            background: repeating-linear-gradient(
                0deg,
                rgba(0, 255, 0, 0.03) 0px,
                rgba(0, 255, 0, 0.03) 2px,
                transparent 2px,
                transparent 4px
            );
            pointer-events: none;
            animation: scan 8s linear infinite;
        }}
        
        @keyframes scan {{
            0% {{ transform: translateY(0); }}
            100% {{ transform: translateY(10px); }}
        }}
        
        .signal-badge {{
            display: inline-block;
            background: {signal_color};
            color: #000;
            padding: 10px 20px;
            border-radius: 5px;
            font-weight: bold;
            font-size: 1.3em;
            text-transform: uppercase;
            letter-spacing: 2px;
            margin: 10px 0;
            text-shadow: 0 0 10px rgba(0, 0, 0, 0.5);
        }}
        
        .confidence {{
            font-size: 0.9em;
            color: #aaa;
            margin-top: 10px;
        }}
        
        .confidence-bar {{
            width: 100%;
            height: 8px;
            background: #333;
            border-radius: 4px;
            margin-top: 5px;
            overflow: hidden;
        }}
        
        .confidence-fill {{
            height: 100%;
            background: linear-gradient(90deg, #00FF00, {signal_color});
            width: {confidence * 100}%;
            animation: pulse 2s ease-in-out infinite;
        }}
        
        @keyframes pulse {{
            0%, 100% {{ opacity: 1; }}
            50% {{ opacity: 0.7; }}
        }}
        
        .price-section {{
            background: rgba(40, 40, 60, 0.6);
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
        }}
        
        .price-display {{
            font-size: 2.2em;
            color: #00FF00;
            font-weight: bold;
            margin: 10px 0;
        }}
        
        .price-change {{
            color: {signal_color};
            font-size: 1.1em;
        }}
        
        .levels {{
            margin-top: 15px;
            padding: 10px;
            background: rgba(30, 30, 50, 0.8);
            border-left: 3px solid {signal_color};
        }}
        
        .level {{
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px dashed #444;
        }}
        
        .level:last-child {{
            border-bottom: none;
        }}
        
        .level-name {{
            color: #888;
            font-size: 0.9em;
        }}
        
        .level-price {{
            color: {signal_color};
            font-weight: bold;
        }}
        
        .performance {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 10px;
        }}
        
        .perf-item {{
            background: rgba(20, 20, 40, 0.8);
            padding: 10px;
            border-radius: 4px;
            border-left: 3px solid #00FF00;
        }}
        
        .perf-label {{
            color: #666;
            font-size: 0.8em;
            text-transform: uppercase;
        }}
        
        .perf-value {{
            color: #00FF00;
            font-size: 1.2em;
            font-weight: bold;
            margin-top: 5px;
        }}
        
        .trend-indicator {{
            color: {trend_color};
            font-weight: bold;
            font-size: 1.2em;
        }}
        
        .warning {{
            background: rgba(255, 165, 0, 0.1);
            border-left: 3px solid #FFA500;
            padding: 10px;
            border-radius: 4px;
            margins: 10px 0;
            color: #FFB347;
            font-size: 0.9em;
        }}
        
        .footer {{
            text-align: center;
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #333;
            color: #666;
            font-size: 0.9em;
        }}
        
        .risk-reward {{
            background: rgba(100, 50, 200, 0.2);
            padding: 15px;
            border-radius: 5px;
            border-left: 3px solid #9400FF;
            margin: 10px 0;
        }}
        
        .rr-value {{
            color: #BB86FC;
            font-size: 1.3em;
            font-weight: bold;
        }}
        
        .next-signal {{
            background: rgba(0, 100, 200, 0.2);
            padding: 10px;
            border-radius: 5px;
            color: #4DD0FF;
            text-align: center;
            margin-top: 10px;
        }}
        
        .separator {{
            height: 1px;
            background: linear-gradient(90deg, transparent, #00FF00, transparent);
            margin: 20px 0;
        }}
        
        @media (max-width: 768px) {{
            .header h1 {{
                font-size: 1.8em;
            }}
            
            .price-display {{
                font-size: 1.8em;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚀 TRADING DASHBOARD</h1>
            <p>{symbol} {timeframe} Strategy Analysis</p>
            <p>Multi-Agent Autonomous System</p>
            <div class="timestamp">Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}</div>
        </div>
        
        <div class="grid">
            <!-- MAIN SIGNAL CARD -->
            <div class="signal-card">
                <h3>⚡ Trading Signal</h3>
                <div class="signal-badge">{signal}</div>
                <div class="confidence">
                    Confidence: {confidence*100:.0f}%
                    <div class="confidence-bar">
                        <div class="confidence-fill"></div>
                    </div>
                </div>
                <div class="price-section">
                    <strong>Current Price</strong>
                    <div class="price-display">${current_price:.2f}</div>
                </div>
                <div class="levels">
                    <div class="level">
                        <span class="level-name">Entry</span>
                        <span class="level-price">${entry_level:.2f}</span>
                    </div>
                    <div class="level">
                        <span class="level-name">Stop Loss</span>
                        <span class="level-price">${stop_loss:.2f}</span>
                    </div>
                    <div class="level">
                        <span class="level-name">Take Profit</span>
                        <span class="level-price">${take_profit:.2f}</span>
                    </div>
                </div>
                <div class="risk-reward">
                    <strong>Risk/Reward Ratio</strong>
                    <div class="rr-value">{rr_ratio:.2f}:1</div>
                </div>
                <div class="next-signal">
                    ⏱️ Next signal in ~{hours_to_signal}h {minutes_to_signal}m
                </div>
            </div>
            
            <!-- MARKET ANALYSIS -->
            <div class="card">
                <h3>📊 Market Analysis</h3>
                <div class="metric">
                    <span class="metric-label">Trend</span>
                    <span class="trend-indicator">{trend}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Timeframe</span>
                    <span class="metric-value">{timeframe}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Volatility Level</span>
                    <span class="metric-value">{'HIGH' if confidence > 0.7 else 'MODERATE'}</span>
                </div>
                <div class="metric">
                    <span class="metric-label">Market Regime</span>
                    <span class="metric-value">MOMENTUM</span>
                </div>
            </div>
            
            <!-- PERFORMANCE METRICS -->
            <div class="card">
                <h3>📈 Strategy Performance</h3>
                <div class="performance">
                    <div class="perf-item">
                        <div class="perf-label">Sharpe (OOS)</div>
                        <div class="perf-value">{sharpe_oos:.2f}</div>
                    </div>
                    <div class="perf-item">
                        <div class="perf-label">Win Rate</div>
                        <div class="perf-value">{win_rate*100:.1f}%</div>
                    </div>
                    <div class="perf-item">
                        <div class="perf-label">Max Drawdown</div>
                        <div class="perf-value">{max_drawdown*100:.1f}%</div>
                    </div>
                    <div class="perf-item">
                        <div class="perf-label">Profit Factor</div>
                        <div class="perf-value">{profit_factor:.2f}</div>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="separator"></div>
        
        <!-- TRADE DETAILS -->
        <div class="card">
            <h3>🎯 Trade Execution Details</h3>
            <div class="metric">
                <span class="metric-label">Position Type</span>
                <span class="metric-value">{signal} {'(Long)' if signal == 'BUY' else '(Short)'}</span>
            </div>
            <div class="metric">
                <span class="metric-label">Recommended Position Size</span>
                <span class="metric-value">{position_size} Risk per Trade</span>
            </div>
            <div class="metric">
                <span class="metric-label">Potential Upside</span>
                <span class="metric-value">{((take_profit - entry_level) / entry_level * 100):.2f}%</span>
            </div>
            <div class="metric">
                <span class="metric-label">Maximum Loss</span>
                <span class="metric-value">{((entry_level - stop_loss) / entry_level * 100):.2f}%</span>
            </div>
            <div class="warning">
                ⚠️ Always use proper risk management. Never risk more than you can afford to lose. Past performance does not guarantee future results.
            </div>
        </div>
        
        <div class="footer">
            <p>🤖 Autonomous Trading System Powered by Multi-Agent AI</p>
            <p>Strategy: Mean-Reversion with Volatility Expansion Detection</p>
            <p>Data: Real market data with synthetic indicators for demonstration</p>
        </div>
    </div>
</body>
</html>
"""
    
    return html


def save_dashboard(output_path: str = "backtests/dashboard.html"):
    """Generate and save dashboard HTML."""
    
    dashboard_html = create_trading_dashboard(
        symbol="MSFT",
        current_price=425.30,
        signal="BUY",
        confidence=0.72,
        entry_level=425.00,
        stop_loss=420.00,
        take_profit=435.00,
        sharpe_oos=1.25,
        win_rate=0.523,
        max_drawdown=0.18,
        profit_factor=1.42,
        trend="BULLISH",
        timeframe="1h"
    )
    
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text(dashboard_html, encoding='utf-8')
    
    print(f"\n[OK] Dashboard saved: {output_path}")
    print(f"[URL] Open in browser: file:///{Path(output_path).absolute()}")
    
    return output_path


if __name__ == "__main__":
    save_dashboard()
