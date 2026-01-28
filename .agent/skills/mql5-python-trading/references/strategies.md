# Trading Strategies Reference

## Trend Following Strategies

### SMA Crossover

```python
import MetaTrader5 as mt5
import pandas as pd

class SMACrossover:
    """Simple Moving Average crossover strategy."""
    
    def __init__(self, symbol, fast=10, slow=20, timeframe=mt5.TIMEFRAME_H1):
        self.symbol = symbol
        self.fast = fast
        self.slow = slow
        self.timeframe = timeframe
    
    def get_signal(self):
        """Returns: 1 (buy), -1 (sell), 0 (hold)"""
        rates = mt5.copy_rates_from_pos(self.symbol, self.timeframe, 0, self.slow + 5)
        df = pd.DataFrame(rates)
        
        df['sma_fast'] = df['close'].rolling(self.fast).mean()
        df['sma_slow'] = df['close'].rolling(self.slow).mean()
        
        # Golden cross (fast crosses above slow)
        if df['sma_fast'].iloc[-1] > df['sma_slow'].iloc[-1] and \
           df['sma_fast'].iloc[-2] <= df['sma_slow'].iloc[-2]:
            return 1
        
        # Death cross (fast crosses below slow)
        if df['sma_fast'].iloc[-1] < df['sma_slow'].iloc[-1] and \
           df['sma_fast'].iloc[-2] >= df['sma_slow'].iloc[-2]:
            return -1
        
        return 0
```

### EMA Crossover with ADX Filter

```python
class EMAWithADX:
    """EMA crossover filtered by ADX trend strength."""
    
    def __init__(self, symbol, fast=12, slow=26, adx_period=14, adx_threshold=25):
        self.symbol = symbol
        self.fast = fast
        self.slow = slow
        self.adx_period = adx_period
        self.adx_threshold = adx_threshold
    
    def calculate_adx(self, df, period=14):
        """Calculate ADX indicator."""
        high = df['high']
        low = df['low']
        close = df['close']
        
        plus_dm = high.diff()
        minus_dm = low.diff().abs()
        
        plus_dm[plus_dm < 0] = 0
        minus_dm[minus_dm < 0] = 0
        
        tr = pd.concat([
            high - low,
            (high - close.shift()).abs(),
            (low - close.shift()).abs()
        ], axis=1).max(axis=1)
        
        atr = tr.rolling(period).mean()
        plus_di = 100 * (plus_dm.rolling(period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(period).mean() / atr)
        
        dx = (abs(plus_di - minus_di) / (plus_di + minus_di)) * 100
        adx = dx.rolling(period).mean()
        
        return adx, plus_di, minus_di
    
    def get_signal(self):
        rates = mt5.copy_rates_from_pos(self.symbol, mt5.TIMEFRAME_H1, 0, 100)
        df = pd.DataFrame(rates)
        
        df['ema_fast'] = df['close'].ewm(span=self.fast).mean()
        df['ema_slow'] = df['close'].ewm(span=self.slow).mean()
        
        adx, plus_di, minus_di = self.calculate_adx(df, self.adx_period)
        
        # Only trade when trend is strong
        if adx.iloc[-1] < self.adx_threshold:
            return 0
        
        if df['ema_fast'].iloc[-1] > df['ema_slow'].iloc[-1] and \
           df['ema_fast'].iloc[-2] <= df['ema_slow'].iloc[-2]:
            return 1
        
        if df['ema_fast'].iloc[-1] < df['ema_slow'].iloc[-1] and \
           df['ema_fast'].iloc[-2] >= df['sma_slow'].iloc[-2]:
            return -1
        
        return 0
```

## Mean Reversion Strategies

### RSI Overbought/Oversold

```python
class RSIStrategy:
    """RSI mean reversion strategy."""
    
    def __init__(self, symbol, period=14, overbought=70, oversold=30):
        self.symbol = symbol
        self.period = period
        self.overbought = overbought
        self.oversold = oversold
    
    def calculate_rsi(self, df, period=14):
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))
    
    def get_signal(self):
        rates = mt5.copy_rates_from_pos(self.symbol, mt5.TIMEFRAME_H1, 0, 50)
        df = pd.DataFrame(rates)
        
        rsi = self.calculate_rsi(df, self.period)
        
        # Buy when oversold and turning up
        if rsi.iloc[-2] < self.oversold and rsi.iloc[-1] > rsi.iloc[-2]:
            return 1
        
        # Sell when overbought and turning down
        if rsi.iloc[-2] > self.overbought and rsi.iloc[-1] < rsi.iloc[-2]:
            return -1
        
        return 0
```

### Bollinger Bands Bounce

```python
class BollingerBands:
    """Bollinger Bands mean reversion strategy."""
    
    def __init__(self, symbol, period=20, std_dev=2):
        self.symbol = symbol
        self.period = period
        self.std_dev = std_dev
    
    def get_signal(self):
        rates = mt5.copy_rates_from_pos(self.symbol, mt5.TIMEFRAME_H1, 0, 50)
        df = pd.DataFrame(rates)
        
        df['sma'] = df['close'].rolling(self.period).mean()
        df['std'] = df['close'].rolling(self.period).std()
        df['upper'] = df['sma'] + (df['std'] * self.std_dev)
        df['lower'] = df['sma'] - (df['std'] * self.std_dev)
        
        close = df['close'].iloc[-1]
        lower = df['lower'].iloc[-1]
        upper = df['upper'].iloc[-1]
        
        # Buy at lower band
        if close <= lower:
            return 1
        
        # Sell at upper band
        if close >= upper:
            return -1
        
        return 0
```

## Breakout Strategies

### Donchian Channel Breakout

```python
class DonchianBreakout:
    """Donchian channel breakout strategy."""
    
    def __init__(self, symbol, period=20):
        self.symbol = symbol
        self.period = period
    
    def get_signal(self):
        rates = mt5.copy_rates_from_pos(self.symbol, mt5.TIMEFRAME_H4, 0, self.period + 5)
        df = pd.DataFrame(rates)
        
        df['upper'] = df['high'].rolling(self.period).max()
        df['lower'] = df['low'].rolling(self.period).min()
        
        close = df['close'].iloc[-1]
        prev_upper = df['upper'].iloc[-2]
        prev_lower = df['lower'].iloc[-2]
        
        # Breakout above channel
        if close > prev_upper:
            return 1
        
        # Breakout below channel
        if close < prev_lower:
            return -1
        
        return 0
```

### Support/Resistance Breakout

```python
class SRBreakout:
    """Support/Resistance level breakout."""
    
    def __init__(self, symbol, lookback=50, threshold_pips=10):
        self.symbol = symbol
        self.lookback = lookback
        self.threshold = threshold_pips
    
    def find_levels(self, df):
        """Find support and resistance levels."""
        highs = df['high'].rolling(5, center=True).max()
        lows = df['low'].rolling(5, center=True).min()
        
        resistance = df[df['high'] == highs]['high'].nlargest(3).mean()
        support = df[df['low'] == lows]['low'].nsmallest(3).mean()
        
        return support, resistance
    
    def get_signal(self):
        rates = mt5.copy_rates_from_pos(self.symbol, mt5.TIMEFRAME_H1, 0, self.lookback)
        df = pd.DataFrame(rates)
        
        symbol_info = mt5.symbol_info(self.symbol)
        pip = symbol_info.point * 10
        
        support, resistance = self.find_levels(df[:-1])  # Exclude current bar
        close = df['close'].iloc[-1]
        
        # Breakout above resistance
        if close > resistance + (self.threshold * pip):
            return 1
        
        # Breakout below support
        if close < support - (self.threshold * pip):
            return -1
        
        return 0
```

## Grid Trading

```python
class GridBot:
    """Grid trading bot - profits from ranging markets."""
    
    def __init__(self, symbol, grid_size_pips=20, levels=5, lot_per_level=0.1):
        self.symbol = symbol
        self.grid_size = grid_size_pips
        self.levels = levels
        self.lot = lot_per_level
        self.magic = 777777
    
    def setup_grid(self, base_price=None):
        """Set up grid of pending orders."""
        if base_price is None:
            base_price = mt5.symbol_info_tick(self.symbol).bid
        
        symbol_info = mt5.symbol_info(self.symbol)
        pip = symbol_info.point * 10
        
        orders = []
        
        for i in range(1, self.levels + 1):
            # Buy limits below price
            buy_price = base_price - (i * self.grid_size * pip)
            orders.append(self._place_pending(
                mt5.ORDER_TYPE_BUY_LIMIT, buy_price,
                tp=buy_price + (self.grid_size * pip)
            ))
            
            # Sell limits above price
            sell_price = base_price + (i * self.grid_size * pip)
            orders.append(self._place_pending(
                mt5.ORDER_TYPE_SELL_LIMIT, sell_price,
                tp=sell_price - (self.grid_size * pip)
            ))
        
        return orders
    
    def _place_pending(self, order_type, price, tp):
        request = {
            "action": mt5.TRADE_ACTION_PENDING,
            "symbol": self.symbol,
            "volume": self.lot,
            "type": order_type,
            "price": round(price, 5),
            "tp": round(tp, 5),
            "magic": self.magic,
            "comment": "Grid",
            "type_filling": mt5.ORDER_FILLING_RETURN,
        }
        return mt5.order_send(request)
    
    def manage_grid(self):
        """Replace filled orders to maintain grid."""
        positions = mt5.positions_get(symbol=self.symbol)
        
        for pos in positions or []:
            if pos.magic == self.magic and pos.tp == 0:
                # TP was hit, grid level completed
                # Place new order at same level
                pass
```

## Martingale (Use with Caution)

```python
class MartingaleBot:
    """Martingale strategy - doubles lot size after loss.
    WARNING: High risk strategy, use small initial lots and strict limits.
    """
    
    def __init__(self, symbol, base_lot=0.01, max_multiplier=8, 
                 tp_pips=20, sl_pips=20):
        self.symbol = symbol
        self.base_lot = base_lot
        self.max_mult = max_multiplier
        self.tp_pips = tp_pips
        self.sl_pips = sl_pips
        self.current_mult = 1
        self.magic = 888888
    
    def get_current_lot(self):
        return self.base_lot * self.current_mult
    
    def on_trade_closed(self, profit):
        """Call after trade closes."""
        if profit > 0:
            self.current_mult = 1  # Reset on win
        else:
            self.current_mult = min(self.current_mult * 2, self.max_mult)
    
    def open_trade(self, direction):
        symbol_info = mt5.symbol_info(self.symbol)
        pip = symbol_info.point * 10
        tick = mt5.symbol_info_tick(self.symbol)
        
        if direction == 1:
            price = tick.ask
            sl = price - (self.sl_pips * pip)
            tp = price + (self.tp_pips * pip)
            order_type = mt5.ORDER_TYPE_BUY
        else:
            price = tick.bid
            sl = price + (self.sl_pips * pip)
            tp = price - (self.tp_pips * pip)
            order_type = mt5.ORDER_TYPE_SELL
        
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": self.symbol,
            "volume": self.get_current_lot(),
            "type": order_type,
            "price": price,
            "sl": sl,
            "tp": tp,
            "magic": self.magic,
            "deviation": 20,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        return mt5.order_send(request)
```

## Scalping Strategy

```python
class Scalper:
    """Quick scalping strategy on M1/M5 timeframes."""
    
    def __init__(self, symbol, tp_pips=5, sl_pips=3, max_spread=2):
        self.symbol = symbol
        self.tp_pips = tp_pips
        self.sl_pips = sl_pips
        self.max_spread = max_spread
    
    def check_spread(self):
        """Only trade when spread is low."""
        info = mt5.symbol_info(self.symbol)
        return info.spread <= self.max_spread
    
    def get_signal(self):
        """Fast momentum scalping signal."""
        if not self.check_spread():
            return 0
        
        rates = mt5.copy_rates_from_pos(self.symbol, mt5.TIMEFRAME_M1, 0, 10)
        df = pd.DataFrame(rates)
        
        # 3-bar momentum
        momentum = df['close'].iloc[-1] - df['close'].iloc[-4]
        avg_range = (df['high'] - df['low']).mean()
        
        # Strong up move
        if momentum > avg_range * 1.5:
            return 1
        
        # Strong down move
        if momentum < -avg_range * 1.5:
            return -1
        
        return 0
```

## MACD Strategy

```python
class MACDStrategy:
    """MACD crossover with histogram confirmation."""
    
    def __init__(self, symbol, fast=12, slow=26, signal=9):
        self.symbol = symbol
        self.fast = fast
        self.slow = slow
        self.signal_period = signal
    
    def calculate_macd(self, df):
        ema_fast = df['close'].ewm(span=self.fast).mean()
        ema_slow = df['close'].ewm(span=self.slow).mean()
        macd = ema_fast - ema_slow
        signal = macd.ewm(span=self.signal_period).mean()
        histogram = macd - signal
        return macd, signal, histogram
    
    def get_signal(self):
        rates = mt5.copy_rates_from_pos(self.symbol, mt5.TIMEFRAME_H1, 0, 50)
        df = pd.DataFrame(rates)
        
        macd, signal, hist = self.calculate_macd(df)
        
        # Bullish crossover with positive histogram
        if macd.iloc[-1] > signal.iloc[-1] and \
           macd.iloc[-2] <= signal.iloc[-2] and \
           hist.iloc[-1] > 0:
            return 1
        
        # Bearish crossover with negative histogram
        if macd.iloc[-1] < signal.iloc[-1] and \
           macd.iloc[-2] >= signal.iloc[-2] and \
           hist.iloc[-1] < 0:
            return -1
        
        return 0
```

## Strategy Selection Guide

| Strategy | Market Condition | Timeframe | Risk Level |
|----------|-----------------|-----------|------------|
| SMA Crossover | Trending | H1-D1 | Low |
| EMA + ADX | Strong trends | H1-H4 | Low |
| RSI | Ranging | M15-H1 | Medium |
| Bollinger Bands | Ranging | M15-H4 | Medium |
| Donchian Breakout | Breakouts | H4-D1 | Medium |
| Grid Trading | Ranging | Any | High |
| Martingale | Any | Any | Very High |
| Scalping | High volatility | M1-M5 | High |
| MACD | Trending | H1-D1 | Low |
