from flask import Flask, render_template, request, jsonify
import json, os
from ia_algorithm import run_full_analysis
import plotly.graph_objects as go, plotly
app = Flask(__name__)
@app.route('/')
def home():
    slogan = os.getenv('SITE_SLOGAN', 'IA5 – Quantum Trading Intelligence')
    env_whatsapp = os.getenv('WHATSAPP_LINK', 'https://wa.me/573163044110?text=Hola+IA5')
    return render_template('index.html', slogan=slogan, env_whatsapp=env_whatsapp)
@app.route('/analyze')
def analyze():
    return render_template('analyze.html')
@app.route('/contact')
def contact():
    return render_template('contact.html')
@app.route('/run_analysis', methods=['POST'])
def run_analysis_route():
    data = request.json
    pair = data.get('pair')
    timeframe = data.get('timeframe')
    limit = int(data.get('limit', 1000))
    risk_profile = data.get('risk_profile', 'Moderado')
    result = run_full_analysis(pair, timeframe, limit, risk_profile)
    if "error" in result:
        return jsonify(result), 500
    fig = go.Figure()
    plot_df = result['chart_data']
    fig.add_trace(go.Candlestick(
        x=[item['timestamp'] for item in plot_df],
        open=[item['open'] for item in plot_df],
        high=[item['high'] for item in plot_df],
        low=[item['low'] for item in plot_df],
        close=[item['close'] for item in plot_df],
        increasing_line_color='#FFD700', decreasing_line_color='#8B0000'
    ))
    if result.get('sl_price'):
        fig.add_hline(y=result['sl_price'], line=dict(color='red', width=1.5, dash='dash'))
    if result.get('tp_price'):
        fig.add_hline(y=result['tp_price'], line=dict(color='lime', width=1.5, dash='dash'))
    fig.update_layout(title=f"Análisis de {pair}", template='plotly_dark',
                      paper_bgcolor='#0a0a0a', plot_bgcolor='#1a1a1a', font=dict(color='#E0E0E0'),
                      xaxis_rangeslider_visible=False)
    graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)
    return jsonify({"result": result, "graph": graphJSON})
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=int(os.getenv('PORT', 5000)))
