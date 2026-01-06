from typing import Dict, Optional
from loguru import logger


class RiskManager:
    """Risk management module for trading safety"""
    
    def __init__(self, max_position_size_percent: float = 2.0, global_stop_loss_percent: float = 5.0):
        self.max_position_size_percent = max_position_size_percent
        self.global_stop_loss_percent = global_stop_loss_percent
        self.current_positions = {}
        self.daily_loss_limit = 10.0  # 10% daily loss limit
        self.daily_pnl = 0.0
        
    def calculate_position_size(self, balance: float, current_price: float) -> float:
        """Calculate safe position size based on risk parameters"""
        max_risk_amount = balance * (self.max_position_size_percent / 100)
        position_size = max_risk_amount / current_price
        
        logger.info(f"Calculated position size: {position_size:.6f} (max risk: ${max_risk_amount:.2f})")
        return position_size
    
    def validate_trade(self, symbol: str, side: str, amount: float, current_price: float, balance: float) -> bool:
        """Validate if trade meets risk management criteria"""
        
        # Check position size limit
        position_value = amount * current_price
        max_allowed = balance * (self.max_position_size_percent / 100)
        
        if position_value > max_allowed:
            logger.warning(f"Trade rejected: Position size ${position_value:.2f} exceeds max ${max_allowed:.2f}")
            return False
        
        # Check daily loss limit
        if self.daily_pnl < -self.daily_loss_limit:
            logger.warning(f"Trade rejected: Daily loss limit exceeded (${self.daily_pnl:.2f})")
            return False
        
        # Check global stop loss
        if symbol in self.current_positions:
            entry_price = self.current_positions[symbol]['entry_price']
            side = self.current_positions[symbol]['side']
            
            if side == 'long':
                loss_percent = ((current_price - entry_price) / entry_price) * 100
            else:
                loss_percent = ((entry_price - current_price) / entry_price) * 100
            
            if loss_percent > self.global_stop_loss_percent:
                logger.warning(f"Stop loss triggered for {symbol}: {loss_percent:.2f}% loss")
                return False
        
        logger.info(f"Trade validated for {symbol} {side} {amount}")
        return True
    
    def update_position(self, symbol: str, side: str, amount: float, entry_price: float):
        """Update position tracking"""
        self.current_positions[symbol] = {
            'side': side,
            'amount': amount,
            'entry_price': entry_price
        }
        logger.info(f"Position updated: {symbol} {side} {amount} @ ${entry_price}")
    
    def close_position(self, symbol: str, exit_price: float):
        """Close position and update PnL"""
        if symbol not in self.current_positions:
            return
        
        position = self.current_positions[symbol]
        entry_price = position['entry_price']
        amount = position['amount']
        side = position['side']
        
        if side == 'long':
            pnl = (exit_price - entry_price) * amount
        else:
            pnl = (entry_price - exit_price) * amount
        
        pnl_percent = (pnl / (entry_price * amount)) * 100
        self.daily_pnl += pnl_percent
        
        logger.info(f"Position closed: {symbol} | PnL: ${pnl:.2f} ({pnl_percent:.2f}%) | Daily PnL: {self.daily_pnl:.2f}%")
        
        del self.current_positions[symbol]
    
    def get_risk_metrics(self) -> Dict:
        """Get current risk metrics"""
        return {
            'max_position_size_percent': self.max_position_size_percent,
            'global_stop_loss_percent': self.global_stop_loss_percent,
            'daily_pnl': self.daily_pnl,
            'daily_loss_limit': self.daily_loss_limit,
            'active_positions': len(self.current_positions),
            'positions': self.current_positions.copy()
        }
