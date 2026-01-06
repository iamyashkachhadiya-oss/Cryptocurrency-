#!/usr/bin/env python3
"""
Cryptocurrency Trading Bot - Main Entry Point
Paper Trading Mode Enabled by Default
"""

import time
import yaml
import signal
import sys
from pathlib import Path
from typing import Dict, Optional

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from utils.logging import setup_logging
from engine.exchange_client import ExchangeClient
from engine.executor import OrderExecutor
from utils.risk_manager import RiskManager
from strategies.sma_crossover import SMACrossoverStrategy


class TradingBot:
    """Main trading bot class"""
    
    def __init__(self, config_path: str = "config/settings.yaml"):
        self.config_path = config_path
        self.config = self._load_config()
        self.logger = setup_logging(config_path)
        
        # Initialize components
        self.exchange_client = None
        self.executor = None
        self.risk_manager = None
        self.strategy = None
        
        # Bot state
        self.running = False
        self.current_position = None
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        self._initialize_components()
    
    def _load_config(self) -> Dict:
        """Load configuration from YAML file"""
        try:
            with open(self.config_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"Failed to load config: {e}")
            sys.exit(1)
    
    def _initialize_components(self):
        """Initialize all bot components"""
        try:
            # Initialize exchange client
            self.exchange_client = ExchangeClient(self.config_path)
            
            # Initialize risk manager
            trading_config = self.config.get('trading', {})
            self.risk_manager = RiskManager(
                max_position_size_percent=trading_config.get('max_position_size_percent', 2.0),
                global_stop_loss_percent=trading_config.get('global_stop_loss_percent', 5.0)
            )
            
            # Initialize executor
            self.executor = OrderExecutor(self.exchange_client, self.risk_manager)
            
            # Initialize strategy
            strategy_config = self.config.get('strategy', {})
            strategy_params = strategy_config.get('parameters', {})
            self.strategy = SMACrossoverStrategy(
                fast_period=strategy_params.get('fast_period', 10),
                slow_period=strategy_params.get('slow_period', 20),
                rsi_period=strategy_params.get('rsi_period', 14),
                rsi_overbought=strategy_params.get('rsi_overbought', 70),
                rsi_oversold=strategy_params.get('rsi_oversold', 30)
            )
            
            self.logger.info("All components initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize components: {e}")
            sys.exit(1)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        self.logger.info(f"Received signal {signum}, shutting down gracefully...")
        self.running = False
    
    def get_market_data(self) -> Optional[Dict]:
        """Fetch latest market data"""
        try:
            trading_config = self.config.get('trading', {})
            symbol = trading_config.get('symbol', 'BTC/USDT')
            timeframe = trading_config.get('timeframe', '1h')
            
            # Get OHLCV data
            ohlcv = self.exchange_client.get_ohlcv(symbol, timeframe, limit=100)
            
            # Get ticker
            ticker = self.exchange_client.get_ticker(symbol)
            
            return {
                'symbol': symbol,
                'timeframe': timeframe,
                'ohlcv': ohlcv,
                'ticker': ticker
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get market data: {e}")
            return None
    
    def execute_strategy(self, market_data: Dict) -> bool:
        """Execute trading strategy"""
        try:
            # Prepare data for strategy
            df = self.strategy.prepare_data(market_data['ohlcv'])
            
            # Generate signal
            signal, signal_details = self.strategy.generate_signal(df)
            
            if not signal:
                return True  # No action needed
            
            # Validate signal
            if not self.strategy.validate_signal(signal, df):
                self.logger.info(f"Signal {signal} rejected by validation")
                return True
            
            # Execute signal
            symbol = market_data['symbol']
            success = self._execute_signal(signal, symbol, signal_details)
            
            return success
            
        except Exception as e:
            self.logger.error(f"Failed to execute strategy: {e}")
            return False
    
    def _execute_signal(self, signal: str, symbol: str, signal_details: Dict) -> bool:
        """Execute trading signal"""
        try:
            if signal == 'buy':
                if self.current_position == 'long':
                    self.logger.info("Already in long position, skipping buy signal")
                    return True
                
                # Close short position if exists
                if self.current_position == 'short':
                    self.executor.close_position(symbol)
                
                # Execute buy order
                order = self.executor.execute_market_order(symbol, 'buy')
                self.current_position = 'long'
                self.strategy.update_position('long')
                
                self.logger.info(f"BUY order executed: {order['id']}")
                
            elif signal == 'sell':
                if self.current_position == 'short':
                    self.logger.info("Already in short position, skipping sell signal")
                    return True
                
                # Close long position if exists
                if self.current_position == 'long':
                    self.executor.close_position(symbol)
                
                # Execute sell order
                order = self.executor.execute_market_order(symbol, 'sell')
                self.current_position = 'short'
                self.strategy.update_position('short')
                
                self.logger.info(f"SELL order executed: {order['id']}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to execute signal {signal}: {e}")
            return False
    
    def print_status(self):
        """Print bot status"""
        try:
            # Get portfolio status
            portfolio = self.executor.get_portfolio_status()
            
            # Get strategy info
            strategy_info = self.strategy.get_strategy_info()
            
            # Get exchange info
            exchange_info = self.exchange_client.get_exchange_info()
            
            print("\n" + "="*60)
            print(f"🤖 TRADING BOT STATUS")
            print("="*60)
            print(f"Exchange: {exchange_info['name']} ({'PAPER TRADING' if exchange_info['sandbox'] else 'LIVE'})")
            print(f"Strategy: {strategy_info['name']}")
            print(f"Current Position: {self.current_position or 'NONE'}")
            print(f"Open Orders: {portfolio.get('open_orders', 0)}")
            
            if portfolio.get('balance'):
                usdt_balance = portfolio['balance'].get('USDT', {}).get('total', 0)
                print(f"USDT Balance: ${usdt_balance:.2f}")
            
            risk_metrics = portfolio.get('risk_metrics', {})
            print(f"Daily PnL: {risk_metrics.get('daily_pnl', 0):.2f}%")
            print(f"Active Positions: {risk_metrics.get('active_positions', 0)}")
            print("="*60)
            
        except Exception as e:
            self.logger.error(f"Failed to print status: {e}")
    
    def run(self):
        """Main bot loop"""
        self.logger.info("Starting trading bot...")
        self.running = True
        
        bot_config = self.config.get('bot', {})
        sleep_interval = bot_config.get('sleep_interval', 60)
        
        # Print initial status
        self.print_status()
        
        try:
            while self.running:
                self.logger.info("=== Bot Cycle Start ===")
                
                # Get market data
                market_data = self.get_market_data()
                if not market_data:
                    self.logger.warning("Failed to get market data, skipping cycle")
                    time.sleep(sleep_interval)
                    continue
                
                # Execute strategy
                success = self.execute_strategy(market_data)
                if not success:
                    self.logger.error("Strategy execution failed")
                
                # Print status every 5 cycles
                if hasattr(self, 'cycle_count'):
                    self.cycle_count += 1
                else:
                    self.cycle_count = 1
                
                if self.cycle_count % 5 == 0:
                    self.print_status()
                
                self.logger.info(f"=== Bot Cycle End (waiting {sleep_interval}s) ===")
                time.sleep(sleep_interval)
                
        except KeyboardInterrupt:
            self.logger.info("Bot stopped by user")
        except Exception as e:
            self.logger.error(f"Bot crashed: {e}")
        finally:
            self.logger.info("Trading bot shutdown complete")
    
    def test_connection(self):
        """Test exchange connection and fetch BTC/USDT price"""
        try:
            self.logger.info("Testing exchange connection...")
            
            # Get BTC/USDT ticker
            ticker = self.exchange_client.get_ticker('BTC/USDT')
            
            print(f"\n✅ Connection successful!")
            print(f"BTC/USDT Price: ${ticker['last']:.2f}")
            print(f"24h Change: {ticker.get('percentage', 0):.2f}%")
            print(f"24h Volume: {ticker.get('baseVolume', 0):.2f} BTC")
            
            # Try to get balance (handle missing API keys gracefully)
            try:
                balance = self.exchange_client.get_balance()
                usdt_balance = balance.get('USDT', {}).get('total', 0)
                print(f"USDT Balance: ${usdt_balance:.2f}")
            except Exception as e:
                print(f"USDT Balance: Not available (API keys not configured)")
                print(f"Note: This is normal for paper trading without API keys")
            
            print(f"Mode: {'PAPER TRADING' if self.exchange_client.is_paper_trading() else 'LIVE TRADING'}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Connection test failed: {e}")
            print(f"\n❌ Connection failed: {e}")
            return False


def main():
    """Main entry point"""
    print("🚀 Cryptocurrency Trading Bot")
    print("="*50)
    
    # Check if config exists
    config_path = "config/settings.yaml"
    if not Path(config_path).exists():
        print(f"❌ Configuration file not found: {config_path}")
        print("Please create the configuration file first.")
        sys.exit(1)
    
    # Initialize bot
    bot = TradingBot(config_path)
    
    # Test connection first
    if not bot.test_connection():
        print("\n❌ Please check your configuration and try again.")
        sys.exit(1)
    
    print(f"\n✅ Bot ready! Starting in {'PAPER TRADING' if bot.exchange_client.is_paper_trading() else 'LIVE TRADING'} mode")
    print("Press Ctrl+C to stop the bot")
    
    # Run bot
    bot.run()


if __name__ == "__main__":
    main()
