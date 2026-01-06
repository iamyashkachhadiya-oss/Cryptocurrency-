import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple
from loguru import logger


class SMACrossoverStrategy:
    """Simple Moving Average Crossover Strategy with RSI confirmation"""
    
    def __init__(self, fast_period: int = 10, slow_period: int = 20, 
                 rsi_period: int = 14, rsi_overbought: int = 70, rsi_oversold: int = 30):
        self.fast_period = fast_period
        self.slow_period = slow_period
        self.rsi_period = rsi_period
        self.rsi_overbought = rsi_overbought
        self.rsi_oversold = rsi_oversold
        
        self.position = None  # 'long', 'short', or None
        self.last_signal = None
        
        logger.info(f"SMA Crossover strategy initialized: Fast={fast_period}, Slow={slow_period}, RSI={rsi_period}")
    
    def calculate_sma(self, data: pd.Series, period: int) -> pd.Series:
        """Calculate Simple Moving Average"""
        return data.rolling(window=period).mean()
    
    def calculate_rsi(self, data: pd.Series, period: int = 14) -> pd.Series:
        """Calculate Relative Strength Index"""
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def prepare_data(self, ohlcv_data: list) -> pd.DataFrame:
        """Convert OHLCV data to pandas DataFrame and add indicators"""
        try:
            # Convert to DataFrame
            df = pd.DataFrame(ohlcv_data, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            
            # Calculate SMAs
            df[f'sma_{self.fast_period}'] = self.calculate_sma(df['close'], self.fast_period)
            df[f'sma_{self.slow_period}'] = self.calculate_sma(df['close'], self.slow_period)
            
            # Calculate RSI
            df['rsi'] = self.calculate_rsi(df['close'], self.rsi_period)
            
            # Generate signals
            df['signal'] = 0
            df.loc[df[f'sma_{self.fast_period}'] > df[f'sma_{self.slow_period}'], 'signal'] = 1
            df.loc[df[f'sma_{self.fast_period}'] < df[f'sma_{self.slow_period}'], 'signal'] = -1
            
            # Calculate crossovers
            df['crossover'] = df['signal'].diff()
            
            # Drop NaN values
            df.dropna(inplace=True)
            
            logger.info(f"Data prepared: {len(df)} candles with indicators")
            return df
            
        except Exception as e:
            logger.error(f"Failed to prepare data: {e}")
            raise
    
    def generate_signal(self, df: pd.DataFrame) -> Tuple[Optional[str], Dict]:
        """Generate trading signal based on strategy rules"""
        try:
            if len(df) < 2:
                return None, {}
            
            latest = df.iloc[-1]
            previous = df.iloc[-2]
            
            # Get current values
            fast_sma = latest[f'sma_{self.fast_period}']
            slow_sma = latest[f'sma_{self.slow_period}']
            rsi = latest['rsi']
            close_price = latest['close']
            crossover = latest['crossover']
            
            # Signal details for logging
            signal_details = {
                'close_price': close_price,
                'fast_sma': fast_sma,
                'slow_sma': slow_sma,
                'rsi': rsi,
                'crossover': crossover,
                'fast_above_slow': fast_sma > slow_sma
            }
            
            # Generate signals
            signal = None
            
            # Buy signal: Fast SMA crosses above Slow SMA AND RSI not overbought
            if crossover == 2 and rsi < self.rsi_overbought:  # 2 means changed from -1 or 0 to 1
                signal = 'buy'
                signal_details['reason'] = f"SMA crossover bullish (Fast: {fast_sma:.2f} > Slow: {slow_sma:.2f}), RSI: {rsi:.2f}"
            
            # Sell signal: Fast SMA crosses below Slow SMA AND RSI not oversold
            elif crossover == -2 and rsi > self.rsi_oversold:  # -2 means changed from 1 or 0 to -1
                signal = 'sell'
                signal_details['reason'] = f"SMA crossover bearish (Fast: {fast_sma:.2f} < Slow: {slow_sma:.2f}), RSI: {rsi:.2f}"
            
            # Additional conditions for position management
            elif self.position == 'long' and rsi > self.rsi_overbought:
                signal = 'sell'
                signal_details['reason'] = f"RSI overbought exit ({rsi:.2f} > {self.rsi_overbought})"
            
            elif self.position == 'short' and rsi < self.rsi_oversold:
                signal = 'buy'
                signal_details['reason'] = f"RSI oversold exit ({rsi:.2f} < {self.rsi_oversold})"
            
            if signal:
                logger.info(f"Signal generated: {signal.upper()} | {signal_details['reason']}")
                self.last_signal = signal
            else:
                logger.debug(f"No signal | Fast SMA: {fast_sma:.2f}, Slow SMA: {slow_sma:.2f}, RSI: {rsi:.2f}")
            
            return signal, signal_details
            
        except Exception as e:
            logger.error(f"Failed to generate signal: {e}")
            return None, {}
    
    def update_position(self, position: Optional[str]):
        """Update current position"""
        self.position = position
        logger.info(f"Position updated: {position}")
    
    def get_strategy_info(self) -> Dict:
        """Get strategy information"""
        return {
            'name': 'SMA Crossover with RSI',
            'parameters': {
                'fast_period': self.fast_period,
                'slow_period': self.slow_period,
                'rsi_period': self.rsi_period,
                'rsi_overbought': self.rsi_overbought,
                'rsi_oversold': self.rsi_oversold
            },
            'current_position': self.position,
            'last_signal': self.last_signal
        }
    
    def validate_signal(self, signal: str, df: pd.DataFrame) -> bool:
        """Validate signal against additional conditions"""
        if signal not in ['buy', 'sell']:
            return False
        
        if len(df) < self.slow_period:
            logger.warning("Insufficient data for signal validation")
            return False
        
        latest = df.iloc[-1]
        
        # Additional validation rules
        if signal == 'buy':
            # Don't buy if RSI is extremely overbought
            if latest['rsi'] > 85:
                logger.warning("RSI extremely overbought, skipping buy signal")
                return False
        
        elif signal == 'sell':
            # Don't sell if RSI is extremely oversold
            if latest['rsi'] < 15:
                logger.warning("RSI extremely oversold, skipping sell signal")
                return False
        
        return True
