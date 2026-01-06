// Trading Bot Dashboard JavaScript

class TradingDashboard {
    constructor() {
        this.socket = io();
        this.priceChart = null;
        this.priceHistory = [];
        this.maxDataPoints = 50;
        
        this.initializeEventListeners();
        this.initializeChart();
        this.connectSocket();
        this.startPolling();
    }
    
    initializeEventListeners() {
        // Bot control buttons
        document.getElementById('start-btn').addEventListener('click', () => this.startBot());
        document.getElementById('stop-btn').addEventListener('click', () => this.stopBot());
        
        // Trading buttons
        document.getElementById('buy-btn').addEventListener('click', () => this.placeOrder('buy'));
        document.getElementById('sell-btn').addEventListener('click', () => this.placeOrder('sell'));
        
        // Order type change
        document.getElementById('order-type').addEventListener('change', (e) => {
            const limitPriceGroup = document.getElementById('limit-price-group');
            limitPriceGroup.style.display = e.target.value === 'limit' ? 'block' : 'none';
        });
    }
    
    initializeChart() {
        const ctx = document.getElementById('price-chart').getContext('2d');
        this.priceChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Price',
                    data: [],
                    borderColor: '#58a6ff',
                    backgroundColor: 'rgba(88, 166, 255, 0.1)',
                    borderWidth: 2,
                    tension: 0.4,
                    fill: true
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    x: {
                        display: true,
                        grid: {
                            color: '#30363d'
                        },
                        ticks: {
                            color: '#8b949e'
                        }
                    },
                    y: {
                        display: true,
                        grid: {
                            color: '#30363d'
                        },
                        ticks: {
                            color: '#8b949e',
                            callback: function(value) {
                                return '$' + value.toFixed(2);
                            }
                        }
                    }
                }
            }
        });
    }
    
    connectSocket() {
        this.socket.on('connect', () => {
            this.updateConnectionStatus(true);
            console.log('Connected to server');
        });
        
        this.socket.on('disconnect', () => {
            this.updateConnectionStatus(false);
            console.log('Disconnected from server');
        });
        
        this.socket.on('bot_status', (data) => {
            this.updateBotStatus(data.running);
        });
        
        this.socket.on('market_data', (data) => {
            this.updateMarketData(data);
        });
        
        this.socket.on('trade_executed', (data) => {
            this.addTradeToHistory(data);
        });
    }
    
    updateConnectionStatus(connected) {
        const statusElement = document.getElementById('connection-status');
        if (connected) {
            statusElement.className = 'badge bg-success me-3';
            statusElement.innerHTML = '<i class="fas fa-circle"></i> Connected';
        } else {
            statusElement.className = 'badge bg-danger me-3';
            statusElement.innerHTML = '<i class="fas fa-circle"></i> Disconnected';
        }
    }
    
    updateBotStatus(running) {
        const startBtn = document.getElementById('start-btn');
        const stopBtn = document.getElementById('stop-btn');
        const statusElement = document.getElementById('bot-status');
        
        if (running) {
            startBtn.disabled = true;
            stopBtn.disabled = false;
            statusElement.textContent = 'RUNNING';
            statusElement.className = 'fw-bold status-running';
        } else {
            startBtn.disabled = false;
            stopBtn.disabled = true;
            statusElement.textContent = 'STOPPED';
            statusElement.className = 'fw-bold status-stopped';
        }
    }
    
    updateMarketData(data) {
        // Update price display
        const ticker = data.ticker;
        document.getElementById('current-price').textContent = `$${ticker.price.toFixed(2)}`;
        
        // Update price change
        const changeElement = document.getElementById('price-change');
        const change = ticker.change || 0;
        changeElement.textContent = `${change >= 0 ? '+' : ''}${change.toFixed(2)}%`;
        changeElement.className = `h3 ${change >= 0 ? 'text-success' : 'text-danger'}`;
        
        // Update volume
        document.getElementById('volume').textContent = `${ticker.volume.toFixed(2)} BTC`;
        
        // Update chart
        this.updatePriceChart(ticker.price);
        
        // Update strategy info
        if (data.strategy) {
            document.getElementById('strategy-name').textContent = data.strategy.name.split(' ')[0];
            document.getElementById('current-position').textContent = (data.strategy.current_position || 'NONE').toUpperCase();
            document.getElementById('last-signal').textContent = (data.strategy.last_signal || 'NONE').toUpperCase();
        }
        
        // Update indicators
        if (data.signal_details) {
            document.getElementById('fast-sma').textContent = `$${data.signal_details.fast_sma.toFixed(2)}`;
            document.getElementById('slow-sma').textContent = `$${data.signal_details.slow_sma.toFixed(2)}`;
            document.getElementById('rsi-value').textContent = data.signal_details.rsi.toFixed(2);
            
            // Add signal to log
            if (data.signal) {
                this.addSignalToLog(data.signal, data.signal_details);
            }
        }
        
        // Update risk metrics
        if (data.risk_metrics) {
            document.getElementById('daily-pnl').textContent = `${data.risk_metrics.daily_pnl >= 0 ? '+' : ''}${data.risk_metrics.daily_pnl.toFixed(2)}%`;
            document.getElementById('daily-pnl').className = `h4 ${data.risk_metrics.daily_pnl >= 0 ? 'text-success' : 'text-danger'}`;
            document.getElementById('active-positions').textContent = data.risk_metrics.active_positions;
        }
    }
    
    updatePriceChart(price) {
        const now = new Date().toLocaleTimeString();
        
        // Add new data point
        this.priceHistory.push({
            time: now,
            price: price
        });
        
        // Keep only last N points
        if (this.priceHistory.length > this.maxDataPoints) {
            this.priceHistory.shift();
        }
        
        // Update chart
        this.priceChart.data.labels = this.priceHistory.map(p => p.time);
        this.priceChart.data.datasets[0].data = this.priceHistory.map(p => p.price);
        this.priceChart.update('none'); // Update without animation for performance
    }
    
    addSignalToLog(signal, details) {
        const signalLog = document.getElementById('signal-log');
        const signalItem = document.createElement('div');
        signalItem.className = `signal-item signal-${signal}`;
        
        const time = new Date().toLocaleTimeString();
        const reason = details.reason || 'No reason';
        
        signalItem.innerHTML = `
            <div class="signal-time">${time}</div>
            <div class="signal-text">${signal.toUpperCase()}: ${reason}</div>
        `;
        
        // Add to top of log
        signalLog.insertBefore(signalItem, signalLog.firstChild);
        
        // Keep only last 10 signals
        while (signalLog.children.length > 10) {
            signalLog.removeChild(signalLog.lastChild);
        }
        
        // Remove "No signals yet" message if present
        const noSignals = signalLog.querySelector('.text-muted');
        if (noSignals) {
            noSignals.remove();
        }
    }
    
    addTradeToHistory(trade) {
        const tbody = document.getElementById('trade-history');
        
        // Remove "No trades yet" message if present
        const noTrades = tbody.querySelector('.text-center');
        if (noTrades) {
            noTrades.remove();
        }
        
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${new Date(trade.time).toLocaleString()}</td>
            <td>${trade.symbol}</td>
            <td>${trade.type}</td>
            <td><span class="badge bg-${trade.side === 'buy' ? 'success' : 'danger'}">${trade.side.toUpperCase()}</span></td>
            <td>${trade.amount}</td>
            <td>$${trade.price.toFixed(2)}</td>
            <td>$${trade.total.toFixed(2)}</td>
            <td><span class="badge bg-info">${trade.status}</span></td>
        `;
        
        tbody.insertBefore(row, tbody.firstChild);
        
        // Keep only last 20 trades
        while (tbody.children.length > 20) {
            tbody.removeChild(tbody.lastChild);
        }
    }
    
    async startBot() {
        try {
            const response = await fetch('/api/start', { method: 'POST' });
            const data = await response.json();
            
            if (response.ok) {
                this.showNotification('Bot started successfully', 'success');
            } else {
                this.showNotification(`Failed to start bot: ${data.error}`, 'danger');
            }
        } catch (error) {
            this.showNotification(`Error starting bot: ${error.message}`, 'danger');
        }
    }
    
    async stopBot() {
        try {
            const response = await fetch('/api/stop', { method: 'POST' });
            const data = await response.json();
            
            if (response.ok) {
                this.showNotification('Bot stopped successfully', 'warning');
            } else {
                this.showNotification(`Failed to stop bot: ${data.error}`, 'danger');
            }
        } catch (error) {
            this.showNotification(`Error stopping bot: ${error.message}`, 'danger');
        }
    }
    
    async placeOrder(side) {
        const orderType = document.getElementById('order-type').value;
        const amount = parseFloat(document.getElementById('trade-amount').value);
        
        if (!amount || amount <= 0) {
            this.showNotification('Please enter a valid amount', 'danger');
            return;
        }
        
        let price = null;
        if (orderType === 'limit') {
            price = parseFloat(document.getElementById('limit-price').value);
            if (!price || price <= 0) {
                this.showNotification('Please enter a valid limit price', 'danger');
                return;
            }
        }
        
        try {
            const orderData = {
                side: side,
                type: orderType,
                amount: amount,
                price: price
            };
            
            // This would connect to the actual order execution
            // For demo purposes, we'll just show a notification
            this.showNotification(`${side.toUpperCase()} order placed: ${amount} USDT ${orderType}`, 'info');
            
            // Add to history (demo)
            this.addTradeToHistory({
                time: new Date().toISOString(),
                symbol: 'BTC/USDT',
                type: orderType,
                side: side,
                amount: amount / (price || 90000), // Convert to BTC amount
                price: price || 90000,
                total: amount,
                status: 'FILLED'
            });
            
        } catch (error) {
            this.showNotification(`Error placing order: ${error.message}`, 'danger');
        }
    }
    
    showNotification(message, type) {
        // Create toast notification
        const toast = document.createElement('div');
        toast.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
        toast.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
        toast.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        document.body.appendChild(toast);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (toast.parentNode) {
                toast.parentNode.removeChild(toast);
            }
        }, 5000);
    }
    
    startPolling() {
        // Poll for status updates every 5 seconds
        setInterval(async () => {
            try {
                const response = await fetch('/api/status');
                const data = await response.json();
                
                if (response.ok) {
                    this.updateStatusData(data);
                }
            } catch (error) {
                console.error('Error polling status:', error);
            }
        }, 5000);
        
        // Poll for ticker data every 2 seconds
        setInterval(async () => {
            try {
                const response = await fetch('/api/ticker');
                const data = await response.json();
                
                if (response.ok) {
                    // Update just the price for more frequent updates
                    document.getElementById('current-price').textContent = `$${data.last.toFixed(2)}`;
                    this.updatePriceChart(data.last);
                }
            } catch (error) {
                console.error('Error polling ticker:', error);
            }
        }, 2000);
    }
    
    updateStatusData(data) {
        // Update portfolio data
        if (data.portfolio) {
            const balance = data.portfolio.balance || {};
            const usdtBalance = balance.USDT?.total || 0;
            const btcBalance = balance.BTC?.total || 0;
            
            document.getElementById('usdt-balance').textContent = `$${usdtBalance.toFixed(2)}`;
            document.getElementById('btc-balance').textContent = `${btcBalance.toFixed(4)} BTC`;
            document.getElementById('open-orders').textContent = data.portfolio.open_orders || 0;
        }
        
        // Update risk metrics
        if (data.risk_metrics) {
            document.getElementById('max-position').textContent = `${data.risk_metrics.max_position_size_percent}%`;
            document.getElementById('stop-loss').textContent = `${data.risk_metrics.global_stop_loss_percent}%`;
            document.getElementById('daily-limit').textContent = `${data.risk_metrics.daily_loss_limit}%`;
        }
    }
}

// Initialize dashboard when page loads
document.addEventListener('DOMContentLoaded', () => {
    new TradingDashboard();
});
