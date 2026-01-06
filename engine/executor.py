from typing import Dict, Optional
from loguru import logger
from engine.exchange_client import ExchangeClient
from utils.risk_manager import RiskManager


class OrderExecutor:
    """Order execution engine with risk management"""
    
    def __init__(self, exchange_client: ExchangeClient, risk_manager: RiskManager):
        self.exchange_client = exchange_client
        self.risk_manager = risk_manager
        self.open_orders = {}
        
    def execute_market_order(self, symbol: str, side: str, amount: Optional[float] = None, 
                           balance: Optional[float] = None) -> Dict:
        """Execute market order with risk validation"""
        try:
            # Get current price
            ticker = self.exchange_client.get_ticker(symbol)
            current_price = ticker['last']
            
            # Calculate position size if not provided
            if amount is None:
                if balance is None:
                    balance_info = self.exchange_client.get_balance()
                    balance = balance_info.get('USDT', {}).get('total', 0)
                
                amount = self.risk_manager.calculate_position_size(balance, current_price)
            
            # Validate trade with risk manager
            if not self.risk_manager.validate_trade(symbol, side, amount, current_price, balance):
                raise ValueError("Trade rejected by risk manager")
            
            # Execute order
            order = self.exchange_client.create_order(symbol, 'market', side, amount)
            
            # Track order
            self.open_orders[order['id']] = {
                'symbol': symbol,
                'side': side,
                'amount': amount,
                'order_type': 'market',
                'status': order['status']
            }
            
            # Update position tracking
            if order['status'] == 'closed':
                self.risk_manager.update_position(symbol, side, amount, current_price)
            
            logger.info(f"Market order executed: {order['id']} | {side} {amount} {symbol}")
            return order
            
        except Exception as e:
            logger.error(f"Failed to execute market order: {e}")
            raise
    
    def execute_limit_order(self, symbol: str, side: str, amount: float, price: float,
                          balance: Optional[float] = None) -> Dict:
        """Execute limit order with risk validation"""
        try:
            # Validate trade with risk manager
            if balance is None:
                balance_info = self.exchange_client.get_balance()
                balance = balance_info.get('USDT', {}).get('total', 0)
            
            if not self.risk_manager.validate_trade(symbol, side, amount, price, balance):
                raise ValueError("Trade rejected by risk manager")
            
            # Execute order
            order = self.exchange_client.create_order(symbol, 'limit', side, amount, price)
            
            # Track order
            self.open_orders[order['id']] = {
                'symbol': symbol,
                'side': side,
                'amount': amount,
                'price': price,
                'order_type': 'limit',
                'status': order['status']
            }
            
            logger.info(f"Limit order placed: {order['id']} | {side} {amount} {symbol} @ ${price}")
            return order
            
        except Exception as e:
            logger.error(f"Failed to execute limit order: {e}")
            raise
    
    def cancel_order(self, order_id: str, symbol: str) -> bool:
        """Cancel open order"""
        try:
            if order_id not in self.open_orders:
                logger.warning(f"Order {order_id} not found in tracking")
                return False
            
            result = self.exchange_client.cancel_order(order_id, symbol)
            
            # Remove from tracking
            del self.open_orders[order_id]
            
            logger.info(f"Order cancelled: {order_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to cancel order {order_id}: {e}")
            return False
    
    def check_order_status(self, order_id: str, symbol: str) -> Dict:
        """Check and update order status"""
        try:
            if order_id not in self.open_orders:
                logger.warning(f"Order {order_id} not found in tracking")
                return {}
            
            order = self.exchange_client.get_order_status(order_id, symbol)
            
            # Update tracking
            self.open_orders[order_id]['status'] = order['status']
            
            # If order filled, update position
            if order['status'] == 'closed' and order_id in self.open_orders:
                order_info = self.open_orders[order_id]
                self.risk_manager.update_position(
                    order_info['symbol'], 
                    order_info['side'], 
                    order_info['amount'], 
                    order.get('price', 0)
                )
            
            return order
            
        except Exception as e:
            logger.error(f"Failed to check order status: {e}")
            return {}
    
    def close_position(self, symbol: str, side: Optional[str] = None) -> Dict:
        """Close position for symbol"""
        try:
            # Get current ticker
            ticker = self.exchange_client.get_ticker(symbol)
            current_price = ticker['last']
            
            # Get current positions from risk manager
            risk_metrics = self.risk_manager.get_risk_metrics()
            positions = risk_metrics['positions']
            
            if symbol not in positions:
                logger.warning(f"No position found for {symbol}")
                return {}
            
            position = positions[symbol]
            position_side = position['side']
            position_amount = position['amount']
            
            # Determine closing side
            close_side = 'sell' if position_side == 'long' else 'buy'
            
            # If side specified, verify it matches
            if side and side != close_side:
                logger.warning(f"Specified side {side} doesn't match position side {position_side}")
            
            # Execute closing order
            order = self.execute_market_order(symbol, close_side, position_amount)
            
            # Update risk manager
            self.risk_manager.close_position(symbol, current_price)
            
            logger.info(f"Position closed: {symbol} | {close_side} {position_amount}")
            return order
            
        except Exception as e:
            logger.error(f"Failed to close position: {e}")
            raise
    
    def get_open_orders(self) -> Dict:
        """Get all open orders"""
        return self.open_orders.copy()
    
    def get_portfolio_status(self) -> Dict:
        """Get portfolio and risk status"""
        try:
            balance = self.exchange_client.get_balance()
            risk_metrics = self.risk_manager.get_risk_metrics()
            
            return {
                'balance': balance,
                'risk_metrics': risk_metrics,
                'open_orders': len(self.open_orders),
                'paper_trading': self.exchange_client.is_paper_trading()
            }
        except Exception as e:
            logger.error(f"Failed to get portfolio status: {e}")
            return {}
