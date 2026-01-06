#!/usr/bin/env python3
"""
Simple Web Frontend for Cryptocurrency Trading Bot
Demo version without complex dependencies
"""

import json
import time
from pathlib import Path
from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = 'trading_bot_secret_key'
socketio = SocketIO(app, cors_allowed_origins="*")

# Demo data
demo_data = {
    'ticker': {
        'symbol': 'BTC/USDT',
        'price': 89884.00,
        'change': 1.07,
        'volume': 16912.38
    },
    'portfolio': {
        'usdt_balance': 10000.00,
        'btc_balance': 0.111,
        'daily_pnl': 2.5,
        'open_orders': 0
    },
    'strategy': {
        'name': 'SMA Crossover',
        'fast_sma': 89500.00,
        'slow_sma': 89200.00,
        'rsi': 55.5,
        'position': 'NONE',
        'last_signal': 'NONE'
    },
    'risk': {
        'max_position': 2.0,
        'stop_loss': 5.0,
        'daily_limit': 10.0,
        'active_positions': 0
    }
}

bot_running = False

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/api/status')
def get_status():
    return jsonify({
        'bot_running': bot_running,
        'portfolio': demo_data['portfolio'],
        'strategy': demo_data['strategy'],
        'risk_metrics': demo_data['risk']
    })

@app.route('/api/ticker')
def get_ticker():
    # Simulate price changes
    import random
    demo_data['ticker']['price'] += random.uniform(-100, 100)
    demo_data['ticker']['change'] += random.uniform(-0.5, 0.5)
    return jsonify(demo_data['ticker'])

@app.route('/api/start', methods=['POST'])
def start_bot():
    global bot_running
    bot_running = True
    socketio.emit('bot_status', {'running': True})
    return jsonify({'status': 'Bot started'})

@app.route('/api/stop', methods=['POST'])
def stop_bot():
    global bot_running
    bot_running = False
    socketio.emit('bot_status', {'running': False})
    return jsonify({'status': 'Bot stopped'})

@socketio.on('connect')
def handle_connect():
    emit('bot_status', {'running': bot_running})
    # Send initial data
    emit('market_data', {
        'ticker': demo_data['ticker'],
        'strategy': demo_data['strategy'],
        'signal_details': {
            'fast_sma': demo_data['strategy']['fast_sma'],
            'slow_sma': demo_data['strategy']['slow_sma'],
            'rsi': demo_data['strategy']['rsi']
        },
        'risk_metrics': demo_data['risk']
    })

@socketio.on('disconnect')
def handle_disconnect():
    pass

# Simulate real-time data updates
def background_thread():
    """Simulate real-time data updates"""
    import random
    while True:
        time.sleep(2)
        
        # Update price
        price_change = random.uniform(-50, 50)
        demo_data['ticker']['price'] += price_change
        demo_data['ticker']['change'] += random.uniform(-0.1, 0.1)
        
        # Update indicators
        demo_data['strategy']['fast_sma'] += random.uniform(-20, 20)
        demo_data['strategy']['slow_sma'] += random.uniform(-20, 20)
        demo_data['strategy']['rsi'] += random.uniform(-2, 2)
        demo_data['strategy']['rsi'] = max(0, min(100, demo_data['strategy']['rsi']))
        
        # Generate random signals
        signals = ['buy', 'sell', None]
        signal = random.choice(signals)
        
        socketio.emit('market_data', {
            'ticker': demo_data['ticker'],
            'signal': signal,
            'signal_details': {
                'fast_sma': demo_data['strategy']['fast_sma'],
                'slow_sma': demo_data['strategy']['slow_sma'],
                'rsi': demo_data['strategy']['rsi'],
                'reason': f'Demo signal: {signal}' if signal else 'No signal'
            },
            'strategy': demo_data['strategy'],
            'risk_metrics': demo_data['risk']
        })

if __name__ == "__main__":
    import threading
    thread = threading.Thread(target=background_thread)
    thread.daemon = True
    thread.start()
    
    print("🚀 Starting Simple Trading Bot Dashboard")
    print("📊 Open http://localhost:5001 in your browser")
    socketio.run(app, host='0.0.0.0', port=5001, debug=False)
