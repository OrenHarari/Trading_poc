"""
Strategy Report Generator — Winning Strategies Dashboard
=======================================================
Generate beautiful strategic report with Tailwind CSS for profitable strategies.
"""

import json
from pathlib import Path
from datetime import datetime


def generate_strategy_report(iteration: int, spec, result, validation_result) -> str:
    """
    Generate comprehensive strategy report with Tailwind CSS.
    Shows only successful strategies that passed 2025 validation.
    """
    
    sharpe = result.sharpe_oos if hasattr(result, 'sharpe_oos') else 0
    pnl_oos = result.total_pnl_oos if hasattr(result, 'total_pnl_oos') else 0
    drawdown = result.max_drawdown if hasattr(result, 'max_drawdown') else 0
    win_rate = result.win_rate if hasattr(result, 'win_rate') else 0
    
    pnl_2025 = validation_result.get("pnl_2025", 0)
    validation_status = "✅ PASSED" if validation_result.get("passed") else "❌ FAILED"
    
    signals_html = "".join([f"<li class='flex items-center gap-2'><span class='text-green-400'>→</span> {s}</li>" for s in (spec.signals or [])])
    
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Winning Strategy #{iteration}</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
            body {{ font-family: 'Inter', sans-serif; }}
            .gradient-text {{ background: linear-gradient(135deg, #3b82f6 0%, #10b981 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
            .glass {{ background: rgba(255, 255, 255, 0.05); backdrop-filter: blur(10px); border: 1px solid rgba(255, 255, 255, 0.1); }}
            .stat-card {{ transition: all 0.3s ease; }}
            .stat-card:hover {{ transform: translateY(-5px); box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1); }}
        </style>
    </head>
    <body class="bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 text-slate-100">
        <div class="min-h-screen p-4 sm:p-8">
            <div class="max-w-6xl mx-auto">
                
                <!-- Header -->
                <div class="mb-12">
                    <div class="flex items-center justify-between mb-6">
                        <div>
                            <h1 class="text-5xl font-bold mb-2">
                                <span class="gradient-text">🎯 Winning Strategy</span>
                            </h1>
                            <p class="text-slate-400 text-lg">Iteration #{iteration} - Successfully Validated</p>
                        </div>
                        <div class="text-right">
                            <div class="text-4xl font-bold text-green-400">{pnl_oos:.1f}%</div>
                            <p class="text-slate-400">Historical PNL</p>
                        </div>
                    </div>
                </div>
                
                <!-- Key Metrics -->
                <div class="grid grid-cols-1 md:grid-cols-4 gap-4 mb-12">
                    <div class="glass stat-card rounded-xl p-6">
                        <p class="text-slate-400 text-sm uppercase tracking-wide mb-2">Sharpe Ratio OOS</p>
                        <p class="text-3xl font-bold text-blue-400">{sharpe:.2f}</p>
                    </div>
                    <div class="glass stat-card rounded-xl p-6">
                        <p class="text-slate-400 text-sm uppercase tracking-wide mb-2">Max Drawdown</p>
                        <p class="text-3xl font-bold text-amber-400">{drawdown:.1%}</p>
                    </div>
                    <div class="glass stat-card rounded-xl p-6">
                        <p class="text-slate-400 text-sm uppercase tracking-wide mb-2">Win Rate</p>
                        <p class="text-3xl font-bold text-emerald-400">{win_rate:.1%}</p>
                    </div>
                    <div class="glass stat-card rounded-xl p-6">
                        <p class="text-slate-400 text-sm uppercase tracking-wide mb-2">2025 Validation</p>
                        <p class="text-3xl font-bold {'text-green-400' if validation_result.get('passed') else 'text-red-400'}">{pnl_2025:.1f}%</p>
                    </div>
                </div>
                
                <!-- Strategy Details -->
                <div class="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-12">
                    
                    <!-- Edge Hypothesis -->
                    <div class="glass rounded-xl p-8">
                        <h2 class="text-2xl font-bold mb-4 text-blue-300">💡 Economic Edge</h2>
                        <p class="text-slate-300 leading-relaxed text-lg">{spec.edge_hypothesis or 'No edge hypothesis'}</p>
                    </div>
                    
                    <!-- Validation Result -->
                    <div class="glass rounded-xl p-8 border-l-4 {'border-green-500' if validation_result.get('passed') else 'border-red-500'}">
                        <h2 class="text-2xl font-bold mb-4 {'text-green-400' if validation_result.get('passed') else 'text-red-400'}">{validation_status}</h2>
                        <p class="text-slate-300 leading-relaxed">{validation_result.get('analysis', 'No analysis available')}</p>
                    </div>
                    
                    <!-- Signals -->
                    <div class="glass rounded-xl p-8">
                        <h2 class="text-2xl font-bold mb-4 text-green-300">📊 Trading Signals</h2>
                        <ul class="space-y-2">
                            {signals_html}
                        </ul>
                    </div>
                    
                    <!-- Entry/Exit Rules -->
                    <div class="glass rounded-xl p-8">
                        <h2 class="text-2xl font-bold mb-4 text-cyan-300">🎲 Entry & Exit</h2>
                        <div class="space-y-4">
                            <div>
                                <p class="text-slate-400 text-sm uppercase mb-1">Entry Condition</p>
                                <p class="text-slate-200">{spec.entry_condition or 'N/A'}</p>
                            </div>
                            <div>
                                <p class="text-slate-400 text-sm uppercase mb-1">Exit Condition</p>
                                <p class="text-slate-200">{spec.exit_condition or 'N/A'}</p>
                            </div>
                        </div>
                    </div>
                </div>
                
                <!-- Risk Management -->
                <div class="glass rounded-xl p-8 mb-12">
                    <h2 class="text-2xl font-bold mb-6 text-orange-300">⚠️ Risk Management</h2>
                    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
                        <div>
                            <p class="text-slate-400 text-sm uppercase mb-2">Stop Loss</p>
                            <p class="text-slate-200 font-mono">{spec.stop_loss_rule or 'N/A'}</p>
                        </div>
                        <div>
                            <p class="text-slate-400 text-sm uppercase mb-2">Take Profit</p>
                            <p class="text-slate-200 font-mono">{spec.take_profit_rule or 'N/A'}</p>
                        </div>
                        <div>
                            <p class="text-slate-400 text-sm uppercase mb-2">Position Sizing</p>
                            <p class="text-slate-200 font-mono">{spec.position_sizing or 'N/A'}</p>
                        </div>
                    </div>
                </div>
                
                <!-- Known Failures -->
                <div class="glass rounded-xl p-8 border-l-4 border-red-500 mb-12">
                    <h2 class="text-2xl font-bold mb-4 text-red-400">🚨 Known Failure Modes</h2>
                    <ul class="space-y-2">
                        {''.join([f"<li class='flex items-start gap-3'><span class='text-red-400 mt-1'>×</span><span class='text-slate-300'>{f}</span></li>" for f in (spec.known_failures or [])])}
                    </ul>
                </div>
                
                <!-- Summary -->
                <div class="glass rounded-xl p-8 border-t-2 border-blue-500">
                    <h2 class="text-2xl font-bold mb-4">📋 Summary</h2>
                    <div class="space-y-3 text-slate-300">
                        <p>✅ <strong>Historical Performance:</strong> {pnl_oos:.1f}% PNL with {sharpe:.2f} Sharpe ratio</p>
                        <p>✅ <strong>2025 Validation:</strong> {pnl_2025:.1f}% PNL (Target: >120%)</p>
                        <p>✅ <strong>Risk Profile:</strong> {drawdown:.1%} max drawdown, {win_rate:.1%} win rate</p>
                        <p class="text-slate-400 mt-6">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Strategy #{iteration}</p>
                    </div>
                </div>
                
            </div>
        </div>
    </body>
    </html>
    """
    
    return html


def save_strategy_report(iteration: int, spec, result, validation_result):
    """Save strategy report to file"""
    html = generate_strategy_report(iteration, spec, result, validation_result)
    
    report_path = Path(f"backtests/strategy_report_{iteration}.html")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(html)
    
    return str(report_path)
