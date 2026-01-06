# Cryptocurrency Trading Bot

A modular cryptocurrency trading bot built with Python, CCXT, and safety-first principles.

## 🚀 Features

- **Paper Trading Mode**: Safe testing without real money (enabled by default)
- **Risk Management**: Built-in position sizing and stop-loss controls
- **Modular Architecture**: Clean separation of concerns
- **Multiple Exchanges**: Support for Binance, Coinbase, Kraken via CCXT
- **Technical Analysis**: SMA Crossover strategy with RSI confirmation
- **Comprehensive Logging**: Detailed execution tracking with Loguru

## 📁 Project Structure

```
crypto-trading-bot/
├── main.py                 # Bot entry point
├── requirements.txt        # Python dependencies
├── config/
│   └── settings.yaml      # Configuration file
├── engine/
│   ├── exchange_client.py # Exchange API wrapper
│   └── executor.py        # Order execution engine
├── strategies/
│   └── sma_crossover.py   # SMA Crossover strategy
├── utils/
│   ├── logging.py         # Logging configuration
│   └── risk_manager.py    # Risk management module
└── README.md              # This file
```

## 🛠️ Installation

1. **Clone and navigate to the project:**
```bash
cd crypto-trading-bot
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## ⚙️ Configuration

Edit `config/settings.yaml` to configure your bot:

```yaml
# Exchange Settings
exchange:
  name: "binance"  # Options: binance, coinbase, kraken
  sandbox: true    # Paper trading mode (set to false for live trading)
  api_key: ""      # Your API key
  secret: ""       # Your API secret
  password: ""     # Required for some exchanges

# Trading Parameters
trading:
  symbol: "BTC/USDT"
  timeframe: "1h"
  max_position_size_percent: 2.0  # Max 2% of balance per trade
  global_stop_loss_percent: 5.0   # Global stop loss
```

## 🚨 IMPORTANT SAFETY NOTES

1. **Paper Trading Mode**: The bot starts in sandbox mode by default for safety
2. **Risk Limits**: Default configuration limits trades to 2% of balance
3. **API Keys**: Never share your API keys or commit them to version control
4. **Test First**: Always test with paper trading before using real money

## 🏃‍♂️ Quick Start

1. **Configure API keys** in `config/settings.yaml` (even for paper trading)
2. **Test connection:**
```bash
python main.py
```

The bot will:
- Test the exchange connection
- Fetch BTC/USDT current price
- Display account balance
- Start the trading loop in paper trading mode

## 📊 Strategy

The default strategy is **SMA Crossover with RSI confirmation**:

- **Buy Signal**: Fast SMA crosses above Slow SMA AND RSI < 70
- **Sell Signal**: Fast SMA crosses below Slow SMA AND RSI > 30
- **Exit Conditions**: RSI overbought/oversold levels

## 🛡️ Risk Management

- **Position Sizing**: Maximum 2% of total balance per trade
- **Global Stop Loss**: Automatic position closure at 5% loss
- **Daily Loss Limit**: Bot stops trading after 10% daily loss
- **Paper Trading**: Safe testing environment without real money

## 📈 Monitoring

The bot provides real-time status updates:
- Current position and balance
- Daily P&L tracking
- Open orders and risk metrics
- Strategy signals and execution details

## 🔧 Customization

### Adding New Strategies

Create a new strategy file in `strategies/`:

```python
# strategies/my_strategy.py
class MyStrategy:
    def __init__(self, param1, param2):
        # Initialize strategy parameters
        pass
    
    def prepare_data(self, ohlcv_data):
        # Prepare data and calculate indicators
        pass
    
    def generate_signal(self, df):
        # Generate buy/sell signals
        return signal, details
```

### Supported Exchanges

- Binance (default)
- Coinbase Pro
- Kraken
- And 100+ more via CCXT

## 📝 Logging

Comprehensive logging with Loguru:
- Console output with colors
- File logging with rotation
- Trade execution details
- Error tracking and debugging

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly in paper trading mode
5. Submit a pull request

## ⚠️ Disclaimer

**This is educational software. Trading cryptocurrencies involves substantial risk of loss.**

- Always test with paper trading first
- Never invest more than you can afford to lose
- The authors are not responsible for any financial losses
- Use at your own risk

## 📄 License

MIT License - feel free to use and modify for your own trading needs.

---

**Happy Trading! 🚀**
