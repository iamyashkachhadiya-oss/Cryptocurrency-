import ccxt
import yaml
from typing import Dict, Optional, List
from loguru import logger


class ExchangeClient:
    """Exchange client wrapper using CCXT"""
    
    def __init__(self, config_path: str = "config/settings.yaml"):
        self.config = self._load_config(config_path)
        self.exchange_config = self.config.get('exchange', {})
        self.trading_config = self.config.get('trading', {})
        
        self.exchange = None
        self.sandbox = self.exchange_config.get('sandbox', True)
        self.symbol = self.trading_config.get('symbol', 'BTC/USDT')
        
        self._initialize_exchange()
    
    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from YAML file"""
        try:
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            return {}
    
    def _initialize_exchange(self):
        """Initialize CCXT exchange"""
        exchange_name = self.exchange_config.get('name', 'binance').lower()
        
        try:
            # Get exchange class from CCXT
            if hasattr(ccxt, exchange_name):
                exchange_class = getattr(ccxt, exchange_name)
            else:
                logger.error(f"Exchange '{exchange_name}' not supported by CCXT")
                raise ValueError(f"Unsupported exchange: {exchange_name}")
            
            # Initialize exchange with API credentials
            api_key = self.exchange_config.get('api_key', '')
            secret = self.exchange_config.get('secret', '')
            password = self.exchange_config.get('password', '')
            
            self.exchange = exchange_class({
                'apiKey': api_key,
                'secret': secret,
                'password': password,
                'sandbox': self.sandbox,
                'enableRateLimit': True,
            })
            
            # Test connection
            if self.sandbox:
                logger.info(f"Initialized {exchange_name.upper()} in sandbox/paper trading mode")
            else:
                logger.warning(f"Initialized {exchange_name.upper()} in LIVE trading mode")
            
            # Load markets
            self.exchange.load_markets()
            logger.info(f"Loaded {len(self.exchange.markets)} markets")
            
        except Exception as e:
            logger.error(f"Failed to initialize exchange: {e}")
            raise
    
    def get_ticker(self, symbol: Optional[str] = None) -> Dict:
        """Get current ticker price for symbol"""
        symbol = symbol or self.symbol
        
        try:
            ticker = self.exchange.fetch_ticker(symbol)
            logger.info(f"Ticker for {symbol}: ${ticker['last']:.2f}")
            return ticker
        except Exception as e:
            logger.error(f"Failed to fetch ticker for {symbol}: {e}")
            raise
    
    def get_balance(self) -> Dict:
        """Get account balance"""
        try:
            balance = self.exchange.fetch_balance()
            logger.info(f"Total balance: ${balance.get('USDT', {}).get('total', 0):.2f}")
            return balance
        except Exception as e:
            logger.error(f"Failed to fetch balance: {e}")
            raise
    
    def get_ohlcv(self, symbol: Optional[str] = None, timeframe: str = '1h', limit: int = 100) -> List:
        """Get OHLCV data for analysis"""
        symbol = symbol or self.symbol
        
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            logger.info(f"Fetched {len(ohlcv)} candles for {symbol} ({timeframe})")
            return ohlcv
        except Exception as e:
            logger.error(f"Failed to fetch OHLCV for {symbol}: {e}")
            raise
    
    def create_order(self, symbol: str, order_type: str, side: str, amount: float, price: Optional[float] = None) -> Dict:
        """Create order (wrapper for executor)"""
        try:
            if order_type == 'market':
                order = self.exchange.create_market_order(symbol, side, amount)
            elif order_type == 'limit':
                if price is None:
                    raise ValueError("Price required for limit orders")
                order = self.exchange.create_limit_order(symbol, side, amount, price)
            else:
                raise ValueError(f"Unsupported order type: {order_type}")
            
            logger.info(f"Order created: {order['id']} | {side} {amount} {symbol} @ ${order.get('price', 'MARKET')}")
            return order
        except Exception as e:
            logger.error(f"Failed to create order: {e}")
            raise
    
    def get_order_status(self, order_id: str, symbol: str) -> Dict:
        """Get order status"""
        try:
            order = self.exchange.fetch_order(order_id, symbol)
            return order
        except Exception as e:
            logger.error(f"Failed to fetch order status: {e}")
            raise
    
    def cancel_order(self, order_id: str, symbol: str) -> Dict:
        """Cancel order"""
        try:
            result = self.exchange.cancel_order(order_id, symbol)
            logger.info(f"Order cancelled: {order_id}")
            return result
        except Exception as e:
            logger.error(f"Failed to cancel order: {e}")
            raise
    
    def is_paper_trading(self) -> bool:
        """Check if running in paper trading mode"""
        return self.sandbox
    
    def get_exchange_info(self) -> Dict:
        """Get exchange information"""
        return {
            'name': self.exchange.name,
            'sandbox': self.sandbox,
            'has': self.exchange.has,
            'timeframes': list(self.exchange.timeframes.keys()),
            'symbols': len(self.exchange.markets)
        }
