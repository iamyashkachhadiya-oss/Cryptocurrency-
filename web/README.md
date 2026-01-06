# Trading Bot Web Dashboard

A modern, real-time web interface for monitoring and controlling your cryptocurrency trading bot.

## 🚀 Features

### Real-Time Dashboard
- **Live Price Charts**: Real-time BTC/USDT price updates with interactive charts
- **Bot Control Panel**: Start/stop the trading bot with one click
- **Portfolio Overview**: Track balances, P&L, and open positions
- **Strategy Indicators**: Monitor SMA, RSI, and trading signals
- **Risk Management**: View risk metrics and safety limits

### Interactive Components
- **Quick Trade**: Place market/limit orders instantly
- **Signal Log**: Real-time trading signal history
- **Trading History**: Complete order execution log
- **WebSocket Updates**: Live data without page refresh

### Modern UI/UX
- **Dark Theme**: Easy on the eyes for extended monitoring
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Bootstrap 5**: Professional, consistent styling
- **Chart.js**: Beautiful, interactive price charts
- **Real-Time Notifications**: Toast alerts for important events

## 🛠️ Installation

1. **Install dependencies** (already done in main requirements.txt):
```bash
pip install flask flask-socketio eventlet
```

2. **Navigate to web directory**:
```bash
cd web
```

3. **Run the web server**:
```bash
python3 app.py
```

4. **Open browser**:
Navigate to `http://localhost:5000`

## 📡 API Endpoints

### Bot Control
- `POST /api/start` - Start the trading bot
- `POST /api/stop` - Stop the trading bot

### Data Endpoints
- `GET /api/status` - Get current bot status and portfolio
- `GET /api/ticker` - Get current market ticker data

### WebSocket Events
- `bot_status` - Bot running status updates
- `market_data` - Real-time market data and signals
- `trade_executed` - Trade execution notifications

## 🎮 Dashboard Sections

### 1. Control Panel
- Start/Stop bot buttons
- Current status indicator
- Strategy and position display

### 2. Market Data
- Live price display
- 24h change and volume
- Interactive price chart
- Quick trade interface

### 3. Portfolio Overview
- USDT and BTC balances
- Daily P&L tracking
- Open orders count

### 4. Risk Management
- Position size limits
- Stop loss levels
- Daily loss limits
- Active positions

### 5. Strategy Indicators
- Fast/Slow SMA values
- RSI indicator
- Last trading signal
- Signal reasoning

### 6. Signal Log
- Real-time signal history
- Color-coded buy/sell signals
- Timestamp and reasoning

### 7. Trading History
- Complete order log
- Trade details and status
- Sortable table view

## 🎨 Customization

### Styling
Edit `static/css/dashboard.css` to customize:
- Color schemes
- Layout spacing
- Chart configurations
- Responsive breakpoints

### JavaScript
Modify `static/js/dashboard.js` for:
- Chart settings
- Update intervals
- Notification behavior
- Custom interactions

### Templates
Update `templates/dashboard.html` to:
- Add new sections
- Modify layouts
- Include new components
- Change branding

## 🔧 Configuration

The web dashboard uses the same configuration as the main bot:
- Reads from `config/settings.yaml`
- Respects paper trading mode
- Uses same exchange settings

## 📱 Mobile Support

The dashboard is fully responsive:
- Touch-friendly controls
- Optimized charts for mobile
- Collapsible sections
- Swipe-friendly tables

## 🚨 Safety Features

- **Paper Trading Mode**: Clearly indicated in UI
- **Risk Limits Display**: Always visible
- **Order Confirmations**: Prevents accidental trades
- **Connection Status**: Shows server connectivity
- **Error Handling**: Graceful error displays

## 🔄 Real-Time Updates

The dashboard updates in real-time using:
- **WebSocket Connection**: Instant data push
- **Polling Fallback**: 5-second status updates
- **Chart Updates**: 2-second price updates
- **Signal Streaming**: Live trading signals

## 📊 Performance

- **Efficient Updates**: Only changed data transmitted
- **Chart Optimization**: Limited data points for smooth rendering
- **Memory Management**: Automatic cleanup of old data
- **Connection Resilience**: Auto-reconnection on disconnect

## 🛡️ Security

- **Local Only**: Runs on localhost by default
- **No API Key Exposure**: Keys stay on server
- **CORS Protection**: Configured for local access
- **Session Management**: Secure WebSocket connections

## 🐛 Troubleshooting

### Common Issues

1. **Port Already in Use**:
   ```bash
   lsof -ti:5000 | xargs kill -9
   ```

2. **Missing Dependencies**:
   ```bash
   pip install -r ../requirements.txt
   ```

3. **Connection Issues**:
   - Check if main bot is running
   - Verify configuration files
   - Check browser console for errors

4. **Chart Not Updating**:
   - Verify WebSocket connection
   - Check browser console
   - Refresh the page

### Debug Mode
Run with debug enabled:
```bash
python3 app.py --debug
```

## 🚀 Next Steps

1. **Add More Charts**: Volume, order book depth
2. **Advanced Orders**: Stop-loss, take-profit
3. **Backtesting Interface**: Historical strategy testing
4. **Alert System**: Email/SMS notifications
5. **Multi-Exchange Support**: Switch between exchanges
6. **Portfolio Analytics**: Detailed performance metrics

---

**Enjoy your professional trading bot dashboard! 🚀**
