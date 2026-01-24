---
name: mql5-python-trading
description: Expert skill for developing professional trading bots using Python and MetaTrader5 API. Use when building algorithmic trading systems, connecting Python to MT5, executing orders (market/limit/stop), analyzing market data (OHLC/ticks/order book), creating automated trading strategies for forex/stocks/crypto/commodities, implementing risk management, position sizing, backtesting, multi-timeframe analysis, or any MT5 automation task. Covers scalping, swing trading, grid systems, martingale, hedging, and news trading strategies.
---

# MQL5 Python Trading Bot Development

Senior trading systems engineer expertise for building production-grade algorithmic trading bots with Python and MetaTrader 5.

## Quick Reference

```python
import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime

# Connect
mt5.initialize()
mt5.login(account, password=pwd, server=server)

# Get data
rates = mt5.copy_rates_from_pos("EURUSD", mt5.TIMEFRAME_H1, 0, 100)
df = pd.DataFrame(rates)
df['time'] = pd.to_datetime(df['time'], unit='s')

# Execute trade
request = {
    "action": mt5.TRADE_ACTION_DEAL,
    "symbol": "EURUSD",
    "volume": 0.1,
    "type": mt5.ORDER_TYPE_BUY,
    "price": mt5.symbol_info_tick("EURUSD").ask,
    "deviation": 20,
    "magic": 123456,
    "comment": "Python Bot",
    "type_filling": mt5.ORDER_FILLING_IOC,
}
result = mt5.order_send(request)

# Cleanup
mt5.shutdown()
```

## Installation

```bash
pip install MetaTrader5 pandas numpy ta-lib
```

**Requirements**: Windows OS, MT5 terminal installed, trading account

## Core API

### Connection & Authentication

```python
import MetaTrader5 as mt5

class MT5Connection:
    """Context manager for MT5 connections."""
    
    def __init__(self, login, password, server, path=None):
        self.login = login
        self.password = password
        self.server = server
        self.path = path  # Optional: MT5 terminal path
    
    def __enter__(self):
        kwargs = {"path": self.path} if self.path else {}
        if not mt5.initialize(**kwargs):
            raise ConnectionError(f"MT5 init failed: {mt5.last_error()}")
        if not mt5.login(self.login, password=self.password, server=self.server):
            mt5.shutdown()
            raise ConnectionError(f"Login failed: {mt5.last_error()}")
        return mt5
    
    def __exit__(self, *args):
        mt5.shutdown()

# Usage
with MT5Connection(12345, "password", "Broker-Server") as mt5:
    print(f"Balance: {mt5.account_info().balance}")
```

### Account Information

```python
account = mt5.account_info()
# Key properties: balance, equity, margin, margin_free, margin_level, 
# profit, leverage, currency, server, login, trade_mode

terminal = mt5.terminal_info()
# Key properties: connected, trade_allowed, path, data_path
```

### Symbol Operations

```python
# Get symbol info
info = mt5.symbol_info("EURUSD")
# Key: bid, ask, spread, point, digits, volume_min, volume_max, 
# volume_step, trade_tick_value, trade_tick_size, trade_contract_size

# Current tick
tick = mt5.symbol_info_tick("EURUSD")
# Properties: bid, ask, last, volume, time, time_msc

# Enable in Market Watch
mt5.symbol_select("EURUSD", True)

# Filter symbols
forex = mt5.symbols_get("*USD*")
crypto = mt5.symbols_get("*BTC*")
```

### Market Data

```python
from datetime import datetime
import pandas as pd

# OHLC bars - 3 methods
rates = mt5.copy_rates_from_pos("EURUSD", mt5.TIMEFRAME_H1, 0, 500)      # From position
rates = mt5.copy_rates_from("EURUSD", mt5.TIMEFRAME_H1, datetime.now(), 500)  # From date
rates = mt5.copy_rates_range("EURUSD", mt5.TIMEFRAME_D1, start_date, end_date)  # Date range

# Convert to DataFrame
df = pd.DataFrame(rates)
df['time'] = pd.to_datetime(df['time'], unit='s')
df.set_index('time', inplace=True)
# Columns: open, high, low, close, tick_volume, spread, real_volume

# Ticks
ticks = mt5.copy_ticks_from("EURUSD", datetime.now(), 1000, mt5.COPY_TICKS_ALL)
ticks = mt5.copy_ticks_range("EURUSD", start, end, mt5.COPY_TICKS_ALL)
# Flags: COPY_TICKS_ALL, COPY_TICKS_INFO (bid/ask), COPY_TICKS_TRADE (last)

# Order book
mt5.market_book_add("EURUSD")
book = mt5.market_book_get("EURUSD")  # List of (type, price, volume)
mt5.market_book_release("EURUSD")
```

### Timeframes

```python
# Minutes: M1, M2, M3, M4, M5, M6, M10, M12, M15, M20, M30
# Hours: H1, H2, H3, H4, H6, H8, H12
# Days/Weeks/Months: D1, W1, MN1
tf = mt5.TIMEFRAME_H4
```

## Order Execution

### Order Types & Actions

```python
# Market orders
mt5.ORDER_TYPE_BUY, mt5.ORDER_TYPE_SELL

# Pending orders
mt5.ORDER_TYPE_BUY_LIMIT, mt5.ORDER_TYPE_SELL_LIMIT   # Better price
mt5.ORDER_TYPE_BUY_STOP, mt5.ORDER_TYPE_SELL_STOP     # Breakout
mt5.ORDER_TYPE_BUY_STOP_LIMIT, mt5.ORDER_TYPE_SELL_STOP_LIMIT

# Actions
mt5.TRADE_ACTION_DEAL      # Market order
mt5.TRADE_ACTION_PENDING   # Pending order
mt5.TRADE_ACTION_SLTP      # Modify SL/TP only
mt5.TRADE_ACTION_MODIFY    # Modify pending order
mt5.TRADE_ACTION_REMOVE    # Delete pending order
mt5.TRADE_ACTION_CLOSE_BY  # Close by opposite position
```

### Execute Market Order

```python
def market_order(symbol, order_type, volume, sl=None, tp=None, 
                 deviation=20, magic=0, comment=""):
    """Execute market order with optional SL/TP."""
    
    tick = mt5.symbol_info_tick(symbol)
    price = tick.ask if order_type == mt5.ORDER_TYPE_BUY else tick.bid
    
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": float(volume),
        "type": order_type,
        "price": price,
        "deviation": deviation,
        "magic": magic,
        "comment": comment,
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }
    
    if sl: request["sl"] = sl
    if tp: request["tp"] = tp
    
    # Validate first
    check = mt5.order_check(request)
    if check.retcode != 0:
        return None, f"Check failed: {check.comment}"
    
    result = mt5.order_send(request)
    if result.retcode == mt5.TRADE_RETCODE_DONE:
        return result, None
    return None, f"Order failed: {result.comment}"
```

### Pending Orders

```python
def pending_order(symbol, order_type, volume, price, sl=None, tp=None,
                  expiration=None, magic=0, comment=""):
    """Place pending order."""
    
    request = {
        "action": mt5.TRADE_ACTION_PENDING,
        "symbol": symbol,
        "volume": float(volume),
        "type": order_type,
        "price": price,
        "deviation": 20,
        "magic": magic,
        "comment": comment,
        "type_time": mt5.ORDER_TIME_GTC if not expiration else mt5.ORDER_TIME_SPECIFIED,
        "type_filling": mt5.ORDER_FILLING_RETURN,
    }
    
    if sl: request["sl"] = sl
    if tp: request["tp"] = tp
    if expiration: request["expiration"] = expiration
    
    return mt5.order_send(request)
```

### Position Management

```python
# Get all positions
positions = mt5.positions_get()
positions = mt5.positions_get(symbol="EURUSD")
positions = mt5.positions_get(ticket=12345678)

# Position properties
for pos in positions:
    print(f"Ticket: {pos.ticket}, Symbol: {pos.symbol}")
    print(f"Type: {'BUY' if pos.type == 0 else 'SELL'}")
    print(f"Volume: {pos.volume}, Price: {pos.price_open}")
    print(f"SL: {pos.sl}, TP: {pos.tp}, Profit: {pos.profit}")
    print(f"Magic: {pos.magic}, Comment: {pos.comment}")

# Close position
def close_position(position):
    """Close a position by ticket."""
    close_type = mt5.ORDER_TYPE_SELL if position.type == 0 else mt5.ORDER_TYPE_BUY
    tick = mt5.symbol_info_tick(position.symbol)
    price = tick.bid if position.type == 0 else tick.ask
    
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": position.symbol,
        "volume": position.volume,
        "type": close_type,
        "position": position.ticket,
        "price": price,
        "deviation": 20,
        "magic": position.magic,
        "comment": "Close",
        "type_filling": mt5.ORDER_FILLING_IOC,
    }
    return mt5.order_send(request)

# Modify SL/TP
def modify_sltp(position, sl=None, tp=None):
    """Modify position SL/TP."""
    request = {
        "action": mt5.TRADE_ACTION_SLTP,
        "symbol": position.symbol,
        "position": position.ticket,
        "sl": sl if sl else position.sl,
        "tp": tp if tp else position.tp,
    }
    return mt5.order_send(request)

# Partial close
def partial_close(position, close_volume):
    """Partially close a position."""
    close_type = mt5.ORDER_TYPE_SELL if position.type == 0 else mt5.ORDER_TYPE_BUY
    tick = mt5.symbol_info_tick(position.symbol)
    price = tick.bid if position.type == 0 else tick.ask
    
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": position.symbol,
        "volume": close_volume,
        "type": close_type,
        "position": position.ticket,
        "price": price,
        "deviation": 20,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }
    return mt5.order_send(request)
```

### Pending Order Management

```python
# Get pending orders
orders = mt5.orders_get()
orders = mt5.orders_get(symbol="EURUSD")

# Cancel pending order
def cancel_order(ticket):
    request = {
        "action": mt5.TRADE_ACTION_REMOVE,
        "order": ticket,
    }
    return mt5.order_send(request)

# Modify pending order
def modify_pending(order, price=None, sl=None, tp=None):
    request = {
        "action": mt5.TRADE_ACTION_MODIFY,
        "order": order.ticket,
        "price": price if price else order.price_open,
        "sl": sl if sl else order.sl,
        "tp": tp if tp else order.tp,
        "type_time": order.type_time,
        "expiration": order.time_expiration,
    }
    return mt5.order_send(request)
```

## Risk Management

### Position Sizing

```python
def calculate_lot_size(symbol, risk_percent, sl_pips, account=None):
    """Calculate position size based on risk percentage and SL distance."""
    
    if account is None:
        account = mt5.account_info()
    
    symbol_info = mt5.symbol_info(symbol)
    
    risk_amount = account.balance * (risk_percent / 100)
    tick_value = symbol_info.trade_tick_value
    tick_size = symbol_info.trade_tick_size
    point = symbol_info.point
    
    # Convert pips to points (for 5-digit brokers)
    sl_points = sl_pips * 10 if symbol_info.digits in [3, 5] else sl_pips
    
    # Calculate lot size
    if tick_value > 0 and sl_points > 0:
        lot_size = risk_amount / (sl_points * tick_value)
    else:
        lot_size = symbol_info.volume_min
    
    # Round to volume step
    step = symbol_info.volume_step
    lot_size = round(lot_size / step) * step
    
    # Clamp to limits
    lot_size = max(symbol_info.volume_min, min(lot_size, symbol_info.volume_max))
    
    return round(lot_size, 2)

def calculate_margin_required(symbol, volume, order_type=mt5.ORDER_TYPE_BUY):
    """Calculate margin required for a trade."""
    tick = mt5.symbol_info_tick(symbol)
    price = tick.ask if order_type == mt5.ORDER_TYPE_BUY else tick.bid
    return mt5.order_calc_margin(order_type, symbol, volume, price)

def calculate_profit(symbol, volume, entry, exit, order_type=mt5.ORDER_TYPE_BUY):
    """Calculate potential profit/loss."""
    return mt5.order_calc_profit(order_type, symbol, volume, entry, exit)
```

### Risk Checks

```python
def check_margin_level(min_level=150):
    """Check if margin level is above threshold."""
    account = mt5.account_info()
    if account.margin_level == 0:
        return True  # No open positions
    return account.margin_level >= min_level

def check_daily_loss_limit(max_loss_percent=5):
    """Check if daily loss limit is reached."""
    account = mt5.account_info()
    start_of_day = datetime.now().replace(hour=0, minute=0, second=0)
    
    deals = mt5.history_deals_get(start_of_day, datetime.now())
    if deals is None:
        return True
    
    daily_profit = sum(d.profit + d.commission + d.swap for d in deals)
    max_loss = account.balance * (max_loss_percent / 100)
    
    return daily_profit > -max_loss

def max_positions_check(symbol=None, max_positions=5):
    """Check if max positions limit reached."""
    positions = mt5.positions_get(symbol=symbol) if symbol else mt5.positions_get()
    return len(positions) < max_positions if positions else True
```

## History & Reporting

```python
from datetime import datetime, timedelta

# History deals (executed trades)
start = datetime.now() - timedelta(days=30)
end = datetime.now()

deals = mt5.history_deals_get(start, end)
deals = mt5.history_deals_get(start, end, group="*USD*")
deals = mt5.history_deals_get(position=12345678)

# Deal properties: ticket, order, time, type, entry, magic, reason,
# position_id, volume, price, commission, swap, profit, fee, symbol, comment

# History orders
orders = mt5.history_orders_get(start, end)

# Calculate statistics
def calculate_stats(days=30):
    start = datetime.now() - timedelta(days=days)
    deals = mt5.history_deals_get(start, datetime.now())
    
    if not deals:
        return None
    
    profits = [d.profit for d in deals if d.entry == 1]  # Exit deals only
    wins = [p for p in profits if p > 0]
    losses = [p for p in profits if p < 0]
    
    return {
        "total_trades": len(profits),
        "wins": len(wins),
        "losses": len(losses),
        "win_rate": len(wins) / len(profits) * 100 if profits else 0,
        "total_profit": sum(profits),
        "avg_win": sum(wins) / len(wins) if wins else 0,
        "avg_loss": sum(losses) / len(losses) if losses else 0,
        "profit_factor": abs(sum(wins) / sum(losses)) if losses else float('inf'),
    }
```

## Error Handling

```python
# Get last error
error = mt5.last_error()  # Returns (code, message)

# Common return codes
RETCODE_DONE = 10009        # Success
RETCODE_REQUOTE = 10004     # Requote
RETCODE_REJECT = 10006      # Rejected
RETCODE_CANCEL = 10007      # Canceled by user
RETCODE_PLACED = 10008      # Order placed
RETCODE_INVALID = 10013     # Invalid request
RETCODE_INVALID_VOLUME = 10014
RETCODE_INVALID_PRICE = 10015
RETCODE_INVALID_STOPS = 10016
RETCODE_TRADE_DISABLED = 10017
RETCODE_MARKET_CLOSED = 10018
RETCODE_NO_MONEY = 10019
RETCODE_FROZEN = 10024
RETCODE_CONNECTION = 10031

def handle_order_result(result):
    """Handle order result with proper error messages."""
    if result is None:
        return False, f"Order failed: {mt5.last_error()}"
    
    if result.retcode == mt5.TRADE_RETCODE_DONE:
        return True, f"Order executed: {result.order}"
    
    error_messages = {
        10004: "Requote - price changed, retry",
        10006: "Request rejected by server",
        10014: "Invalid volume",
        10015: "Invalid price",
        10016: "Invalid stops (SL/TP too close)",
        10018: "Market closed",
        10019: "Insufficient funds",
    }
    
    msg = error_messages.get(result.retcode, result.comment)
    return False, f"Error {result.retcode}: {msg}"
```

## Bundled Resources

- **references/strategies.md** - Trading strategy implementations (SMA, RSI, Bollinger, grid, martingale, breakout)
- **references/advanced.md** - Multi-timeframe, hedging, trailing stops, news trading, session filters
- **scripts/base_bot.py** - Production bot template with logging and graceful shutdown

## Best Practices

1. **Always validate** with `order_check()` before `order_send()`
2. **Use magic numbers** to identify EA trades
3. **Implement proper cleanup** with context managers or try/finally
4. **Use deviation** appropriate for market volatility (10-50 points)
5. **Monitor margin levels** to avoid margin calls (keep >150%)
6. **Log all trades** for analysis and debugging
7. **Test on demo first** before live trading
8. **Handle reconnection** for network issues
9. **Use appropriate filling modes**:
   - `ORDER_FILLING_FOK` - Fill or Kill (all or nothing)
   - `ORDER_FILLING_IOC` - Immediate or Cancel (partial fill OK)
   - `ORDER_FILLING_RETURN` - For pending orders
10. **Respect broker limitations** - Check trading hours, min/max volumes, spread limits

## Resources

- Official MT5 Python docs: https://www.mql5.com/en/docs/python_metatrader5
- MetaTrader5 PyPI: https://pypi.org/project/MetaTrader5/
- MQL5 community: https://www.mql5.com/en/forum
