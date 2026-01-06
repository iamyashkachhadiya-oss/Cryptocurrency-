#!/usr/bin/env python3
"""
Web Frontend for Cryptocurrency Trading Bot
Flask application with real-time dashboard
"""

import sys
import json
import threading
from pathlib import Path
from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from utils.logging import setup_logging
from engine.exchange_client import ExchangeClient
from engine.executor import OrderExecutor
from utils.risk_manager import RiskManager
from strategies.sma_crossover import SMACrossoverStrategy


class WebBot:
    """Web-enabled trading bot"""
    
    def __init__(self):
        # Set correct path for config file
        self.config_path = Path(__file__).parent.parent / "config" / "settings.yaml"
        self.logger = setup_logging(str(self.config_path.parent))
        
        # Bot state
        self.bot_running = False
        self.bot_thread = None
        
        # Initialize components
        self.exchange_client = None
        self.executor = None
        self.risk_manager = None
        self.strategy = None
        
        # Initialize Flask app
        self.app = Flask(__name__)
        self.app.config['SECRET_KEY'] = 'trading_bot_secret_key'
        self.socketio = SocketIO(self.app, cors_allowed_origins="*")
        
        self._setup_routes()
        self._initialize_components()
    
    def _initialize_components(self):
        """Initialize bot components"""
        try:
            # Change to project root for imports
            project_root = Path(__file__).parent.parent
            sys.path.insert(0, str(project_root))
            
            self.exchange_client = ExchangeClient(str(self.config_path))
            
            trading_config = self._load_config().get('trading', {})
            self.risk_manager = RiskManager(
                max_position_size_percent=trading_config.get('max_position_size_percent', 2.0),
                global_stop_loss_percent=trading_config.get('global_stop_loss_percent', 5.0)
            )
            
            self.executor = OrderExecutor(self.exchange_client, self.risk_manager)
            
            strategy_config = self._load_config().get('strategy', {})
            strategy_params = strategy_config.get('parameters', {})
            self.strategy = SMACrossoverStrategy(
                fast_period=strategy_params.get('fast_period', 10),
                slow_period=strategy_params.get('slow_period', 20),
                rsi_period=strategy_params.get('rsi_period', 14),
                rsi_overbought=strategy_params.get('rsi_overbought', 70),
                rsi_oversold=strategy_params.get('rsi_oversold', 30)
            )
            
            self.logger.info("Web bot components initialized")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize components: {e}")
    
    def _load_config(self):
        """Load configuration"""
        import yaml
        try:
            with open(str(self.config_path), 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            self.logger.error(f"Failed to load config: {e}")
            return {}
    
    def _setup_routes(self):
        """Setup Flask routes"""
        
        @self.app.route('/')
        def dashboard():
            return render_template('dashboard.html')
        
        @self.app.route('/api/status')
        def get_status():
            """Get bot status"""
            try:
                status = {
                    'bot_running': self.bot_running,
                    'exchange': self.exchange_client.get_exchange_info() if self.exchange_client else None,
                    'portfolio': self.executor.get_portfolio_status() if self.executor else None,
                    'strategy': self.strategy.get_strategy_info() if self.strategy else None,
                    'risk_metrics': self.risk_manager.get_risk_metrics() if self.risk_manager else None
                }
                return jsonify(status)
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/ticker')
        def get_ticker():
            """Get current ticker"""
            try:
                if not self.exchange_client:
                    return jsonify({'error': 'Exchange client not initialized'}), 500
                
                ticker = self.exchange_client.get_ticker()
                return jsonify(ticker)
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/start', methods=['POST'])
        def start_bot():
            """Start the trading bot"""
            try:
                if not self.bot_running:
                    self.bot_running = True
                    self.bot_thread = threading.Thread(target=self._run_bot)
                    self.bot_thread.daemon = True
                    self.bot_thread.start()
                    
                    self.socketio.emit('bot_status', {'running': True})
                    return jsonify({'status': 'Bot started'})
                else:
                    return jsonify({'status': 'Bot already running'})
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.app.route('/api/stop', methods=['POST'])
        def stop_bot():
            """Stop the trading bot"""
            try:
                self.bot_running = False
                self.socketio.emit('bot_status', {'running': False})
                return jsonify({'status': 'Bot stopped'})
            except Exception as e:
                return jsonify({'error': str(e)}), 500
        
        @self.socketio.on('connect')
        def handle_connect():
            """Handle client connection"""
            emit('bot_status', {'running': self.bot_running})
        
        @self.socketio.on('disconnect')
        def handle_disconnect():
            """Handle client disconnection"""
            pass
    
    def _run_bot(self):
        """Bot trading loop"""
        self.logger.info("Web bot started")
        
        while self.bot_running:
            try:
                # Get market data
                trading_config = self._load_config().get('trading', {})
                symbol = trading_config.get('symbol', 'BTC/USDT')
                timeframe = trading_config.get('timeframe', '1h')
                
                # Get OHLCV data
                ohlcv = self.exchange_client.get_ohlcv(symbol, timeframe, limit=100)
                
                # Get ticker
                ticker = self.exchange_client.get_ticker(symbol)
                
                # Prepare data for strategy
                import pandas as pd
                df = self.strategy.prepare_data(ohlcv)
                
                # Generate signal
                signal, signal_details = self.strategy.generate_signal(df)
                
                # Emit real-time data to frontend
                self.socketio.emit('market_data', {
                    'ticker': {
                        'symbol': symbol,
                        'price': ticker['last'],
                        'change': ticker.get('percentage', 0),
                        'volume': ticker.get('baseVolume', 0)
                    },
                    'signal': signal,
                    'signal_details': signal_details,
                    'strategy': self.strategy.get_strategy_info(),
                    'risk_metrics': self.risk_manager.get_risk_metrics()
                })
                
                # Execute signal if valid
                if signal and self.strategy.validate_signal(signal, df):
                    # For demo purposes, just log the signal
                    self.logger.info(f"Web bot signal: {signal}")
                
                # Sleep before next iteration
                import time
                bot_config = self._load_config().get('bot', {})
                sleep_interval = bot_config.get('sleep_interval', 60)
                time.sleep(sleep_interval)
                
            except Exception as e:
                self.logger.error(f"Web bot error: {e}")
                import time
                time.sleep(10)  # Wait before retrying
        
        self.logger.info("Web bot stopped")
    
    def run(self, host='0.0.0.0', port=5000, debug=False):
        """Run the web application"""
        self.logger.info(f"Starting web server on http://{host}:{port}")
        self.socketio.run(self.app, host=host, port=port, debug=debug)


if __name__ == "__main__":
    web_bot = WebBot()
    web_bot.run(debug=True)
