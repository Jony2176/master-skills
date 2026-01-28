# Advanced Trading Techniques

## Multi-Timeframe Analysis

```python
import MetaTrader5 as mt5
import pandas as pd

class MTFAnalysis:
    """Multi-timeframe trend confirmation."""
    
    def __init__(self, symbol):
        self.symbol = symbol
        self.timeframes = [
            mt5.TIMEFRAME_D1,   # Primary trend
            mt5.TIMEFRAME_H4,   # Secondary trend
            mt5.TIMEFRAME_H1,   # Entry timing
        ]
    
    def get_trend(self, timeframe, period=20):
        """Get trend direction for a timeframe."""
        rates = mt5.copy_rates_from_pos(self.symbol, timeframe, 0, period + 5)
        df = pd.DataFrame(rates)
        
        sma = df['close'].rolling(period).mean()
        close = df['close'].iloc[-1]
        
        if close > sma.iloc[-1] and sma.iloc[-1] > sma.iloc[-5]:
            return 1  # Uptrend
        elif close < sma.iloc[-1] and sma.iloc[-1] < sma.iloc[-5]:
            return -1  # Downtrend
        return 0  # Sideways
    
    def get_aligned_signal(self):
        """Only trade when all timeframes align."""
        trends = [self.get_trend(tf) for tf in self.timeframes]
        
        # All bullish
        if all(t == 1 for t in trends):
            return 1
        
        # All bearish
        if all(t == -1 for t in trends):
            return -1
        
        return 0  # No alignment
    
    def get_confluence_score(self):
        """Score from -3 to +3 based on trend alignment."""
        return sum(self.get_trend(tf) for tf in self.timeframes)
```

## Trailing Stop Management

```python
class TrailingStopManager:
    """Advanced trailing stop techniques."""
    
    def __init__(self, symbol):
        self.symbol = symbol
        self.pip = mt5.symbol_info(symbol).point * 10
    
    def fixed_trail(self, position, trail_pips):
        """Simple fixed pip trailing stop."""
        tick = mt5.symbol_info_tick(self.symbol)
        
        if position.type == 0:  # Buy
            new_sl = tick.bid - (trail_pips * self.pip)
            if new_sl > position.sl and new_sl < tick.bid:
                return self._modify_sl(position, new_sl)
        else:  # Sell
            new_sl = tick.ask + (trail_pips * self.pip)
            if new_sl < position.sl and new_sl > tick.ask:
                return self._modify_sl(position, new_sl)
        return None
    
    def atr_trail(self, position, atr_mult=2, period=14):
        """ATR-based trailing stop."""
        rates = mt5.copy_rates_from_pos(self.symbol, mt5.TIMEFRAME_H1, 0, period + 1)
        df = pd.DataFrame(rates)
        
        tr = pd.concat([
            df['high'] - df['low'],
            (df['high'] - df['close'].shift()).abs(),
            (df['low'] - df['close'].shift()).abs()
        ], axis=1).max(axis=1)
        atr = tr.rolling(period).mean().iloc[-1]
        
        trail_distance = atr * atr_mult
        tick = mt5.symbol_info_tick(self.symbol)
        
        if position.type == 0:  # Buy
            new_sl = tick.bid - trail_distance
            if new_sl > position.sl:
                return self._modify_sl(position, new_sl)
        else:  # Sell
            new_sl = tick.ask + trail_distance
            if new_sl < position.sl or position.sl == 0:
                return self._modify_sl(position, new_sl)
        return None
    
    def breakeven_plus(self, position, trigger_pips=20, lock_pips=5):
        """Move to breakeven + X pips after Y pips profit."""
        tick = mt5.symbol_info_tick(self.symbol)
        
        if position.type == 0:  # Buy
            profit_pips = (tick.bid - position.price_open) / self.pip
            if profit_pips >= trigger_pips:
                new_sl = position.price_open + (lock_pips * self.pip)
                if new_sl > position.sl:
                    return self._modify_sl(position, new_sl)
        else:  # Sell
            profit_pips = (position.price_open - tick.ask) / self.pip
            if profit_pips >= trigger_pips:
                new_sl = position.price_open - (lock_pips * self.pip)
                if new_sl < position.sl or position.sl == 0:
                    return self._modify_sl(position, new_sl)
        return None
    
    def step_trail(self, position, step_pips=10, trail_pips=15):
        """Step trailing - only moves in increments."""
        tick = mt5.symbol_info_tick(self.symbol)
        
        if position.type == 0:  # Buy
            profit_pips = (tick.bid - position.price_open) / self.pip
            steps = int(profit_pips / step_pips)
            if steps > 0:
                new_sl = position.price_open + ((steps - 1) * step_pips * self.pip)
                new_sl = max(new_sl, tick.bid - (trail_pips * self.pip))
                if new_sl > position.sl:
                    return self._modify_sl(position, new_sl)
        return None
    
    def _modify_sl(self, position, new_sl):
        request = {
            "action": mt5.TRADE_ACTION_SLTP,
            "symbol": self.symbol,
            "position": position.ticket,
            "sl": round(new_sl, 5),
            "tp": position.tp,
        }
        return mt5.order_send(request)
```

## Hedging Strategies

```python
class HedgeManager:
    """Hedging and position protection."""
    
    def __init__(self, symbol, magic=999999):
        self.symbol = symbol
        self.magic = magic
    
    def full_hedge(self, position):
        """Open opposite position to lock profit/loss."""
        hedge_type = mt5.ORDER_TYPE_SELL if position.type == 0 else mt5.ORDER_TYPE_BUY
        tick = mt5.symbol_info_tick(self.symbol)
        price = tick.bid if hedge_type == mt5.ORDER_TYPE_SELL else tick.ask
        
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": self.symbol,
            "volume": position.volume,
            "type": hedge_type,
            "price": price,
            "magic": self.magic,
            "comment": f"Hedge {position.ticket}",
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        return mt5.order_send(request)
    
    def partial_hedge(self, position, hedge_percent=50):
        """Hedge only a portion of the position."""
        hedge_volume = position.volume * (hedge_percent / 100)
        hedge_volume = round(hedge_volume, 2)
        
        symbol_info = mt5.symbol_info(self.symbol)
        hedge_volume = max(hedge_volume, symbol_info.volume_min)
        
        hedge_type = mt5.ORDER_TYPE_SELL if position.type == 0 else mt5.ORDER_TYPE_BUY
        tick = mt5.symbol_info_tick(self.symbol)
        price = tick.bid if hedge_type == mt5.ORDER_TYPE_SELL else tick.ask
        
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": self.symbol,
            "volume": hedge_volume,
            "type": hedge_type,
            "price": price,
            "magic": self.magic,
            "comment": f"Partial hedge",
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        return mt5.order_send(request)
    
    def close_hedge_pair(self):
        """Close hedged positions together."""
        positions = mt5.positions_get(symbol=self.symbol)
        if not positions or len(positions) < 2:
            return None
        
        buys = [p for p in positions if p.type == 0]
        sells = [p for p in positions if p.type == 1]
        
        if buys and sells:
            # Close smallest pair
            buy = min(buys, key=lambda x: x.volume)
            sell = min(sells, key=lambda x: x.volume)
            
            close_volume = min(buy.volume, sell.volume)
            
            # Close by opposite position
            request = {
                "action": mt5.TRADE_ACTION_CLOSE_BY,
                "position": buy.ticket,
                "position_by": sell.ticket,
            }
            return mt5.order_send(request)
        return None
```

## Session-Based Trading

```python
from datetime import datetime, time
import pytz

class SessionFilter:
    """Trade only during specific market sessions."""
    
    SESSIONS = {
        'tokyo': (time(0, 0), time(9, 0)),    # 00:00-09:00 UTC
        'london': (time(8, 0), time(17, 0)),  # 08:00-17:00 UTC
        'new_york': (time(13, 0), time(22, 0)),  # 13:00-22:00 UTC
        'overlap_eu_us': (time(13, 0), time(17, 0)),  # London + NY overlap
    }
    
    def __init__(self, allowed_sessions=None):
        self.allowed = allowed_sessions or ['london', 'new_york']
    
    def is_session_active(self, session_name):
        """Check if a specific session is active."""
        if session_name not in self.SESSIONS:
            return False
        
        now = datetime.now(pytz.UTC).time()
        start, end = self.SESSIONS[session_name]
        
        if start <= end:
            return start <= now <= end
        else:  # Session spans midnight
            return now >= start or now <= end
    
    def can_trade(self):
        """Check if any allowed session is active."""
        return any(self.is_session_active(s) for s in self.allowed)
    
    def get_active_sessions(self):
        """Get list of currently active sessions."""
        return [s for s in self.SESSIONS if self.is_session_active(s)]

class HighImpactNewsFilter:
    """Avoid trading during high-impact news."""
    
    def __init__(self, buffer_minutes=30):
        self.buffer = buffer_minutes
        self.news_times = []  # Load from calendar API
    
    def is_news_period(self):
        """Check if within news buffer period."""
        now = datetime.now(pytz.UTC)
        
        for news_time in self.news_times:
            diff = abs((now - news_time).total_seconds() / 60)
            if diff <= self.buffer:
                return True
        return False
    
    def add_news_event(self, event_time):
        """Add a news event to avoid."""
        self.news_times.append(event_time)
```

## Correlation Trading

```python
class CorrelationTrader:
    """Trade correlated pairs for hedging or confirmation."""
    
    def __init__(self, pair1, pair2):
        self.pair1 = pair1
        self.pair2 = pair2
    
    def calculate_correlation(self, period=100):
        """Calculate correlation between pairs."""
        rates1 = mt5.copy_rates_from_pos(self.pair1, mt5.TIMEFRAME_H1, 0, period)
        rates2 = mt5.copy_rates_from_pos(self.pair2, mt5.TIMEFRAME_H1, 0, period)
        
        df1 = pd.DataFrame(rates1)
        df2 = pd.DataFrame(rates2)
        
        returns1 = df1['close'].pct_change()
        returns2 = df2['close'].pct_change()
        
        return returns1.corr(returns2)
    
    def find_divergence(self, lookback=20):
        """Find divergence between correlated pairs."""
        rates1 = mt5.copy_rates_from_pos(self.pair1, mt5.TIMEFRAME_H1, 0, lookback)
        rates2 = mt5.copy_rates_from_pos(self.pair2, mt5.TIMEFRAME_H1, 0, lookback)
        
        df1 = pd.DataFrame(rates1)
        df2 = pd.DataFrame(rates2)
        
        # Normalize prices to compare
        norm1 = (df1['close'] - df1['close'].mean()) / df1['close'].std()
        norm2 = (df2['close'] - df2['close'].mean()) / df2['close'].std()
        
        spread = norm1 - norm2
        zscore = (spread.iloc[-1] - spread.mean()) / spread.std()
        
        return zscore  # >2 or <-2 indicates divergence
```

## Order Flow Analysis

```python
class OrderFlowAnalyzer:
    """Analyze tick data for order flow insights."""
    
    def __init__(self, symbol):
        self.symbol = symbol
    
    def get_volume_delta(self, minutes=5):
        """Calculate buy vs sell volume."""
        now = datetime.now()
        start = now - timedelta(minutes=minutes)
        
        ticks = mt5.copy_ticks_range(
            self.symbol, start, now, mt5.COPY_TICKS_ALL
        )
        
        if ticks is None or len(ticks) == 0:
            return 0
        
        df = pd.DataFrame(ticks)
        
        # Classify ticks as buy or sell
        df['direction'] = 0
        df.loc[df['last'] >= df['ask'], 'direction'] = 1  # Buy
        df.loc[df['last'] <= df['bid'], 'direction'] = -1  # Sell
        
        buy_volume = df[df['direction'] == 1]['volume'].sum()
        sell_volume = df[df['direction'] == -1]['volume'].sum()
        
        return buy_volume - sell_volume
    
    def get_tick_intensity(self, seconds=60):
        """Calculate tick rate per second."""
        now = datetime.now()
        start = now - timedelta(seconds=seconds)
        
        ticks = mt5.copy_ticks_range(
            self.symbol, start, now, mt5.COPY_TICKS_ALL
        )
        
        if ticks is None:
            return 0
        
        return len(ticks) / seconds
```

## Position Scaling

```python
class PositionScaler:
    """Scale in and out of positions."""
    
    def __init__(self, symbol, magic=111111):
        self.symbol = symbol
        self.magic = magic
    
    def scale_in(self, direction, base_lot, levels=3, spacing_pips=20):
        """Add to position at predefined levels."""
        symbol_info = mt5.symbol_info(self.symbol)
        pip = symbol_info.point * 10
        tick = mt5.symbol_info_tick(self.symbol)
        
        results = []
        
        for i in range(levels):
            if direction == 1:
                price = tick.ask - (i * spacing_pips * pip)
                order_type = mt5.ORDER_TYPE_BUY_LIMIT
            else:
                price = tick.bid + (i * spacing_pips * pip)
                order_type = mt5.ORDER_TYPE_SELL_LIMIT
            
            # Increase lot size at each level
            lot = base_lot * (i + 1)
            
            request = {
                "action": mt5.TRADE_ACTION_PENDING,
                "symbol": self.symbol,
                "volume": lot,
                "type": order_type,
                "price": round(price, 5),
                "magic": self.magic,
                "comment": f"Scale {i+1}",
                "type_filling": mt5.ORDER_FILLING_RETURN,
            }
            results.append(mt5.order_send(request))
        
        return results
    
    def scale_out(self, position, levels=3):
        """Close position in parts at different profit levels."""
        volume_per_level = position.volume / levels
        symbol_info = mt5.symbol_info(self.symbol)
        volume_per_level = max(
            round(volume_per_level / symbol_info.volume_step) * symbol_info.volume_step,
            symbol_info.volume_min
        )
        
        # Set multiple TPs
        pip = symbol_info.point * 10
        tick = mt5.symbol_info_tick(self.symbol)
        
        results = []
        remaining = position.volume
        
        for i in range(1, levels + 1):
            if remaining <= 0:
                break
            
            close_vol = min(volume_per_level, remaining)
            
            if position.type == 0:  # Buy
                tp = position.price_open + (i * 20 * pip)  # 20 pip intervals
            else:
                tp = position.price_open - (i * 20 * pip)
            
            # Can't set multiple TPs directly, use limit orders instead
            close_type = mt5.ORDER_TYPE_SELL_LIMIT if position.type == 0 else mt5.ORDER_TYPE_BUY_LIMIT
            
            request = {
                "action": mt5.TRADE_ACTION_PENDING,
                "symbol": self.symbol,
                "volume": close_vol,
                "type": close_type,
                "price": round(tp, 5),
                "magic": self.magic,
                "comment": f"ScaleOut {i}",
                "type_filling": mt5.ORDER_FILLING_RETURN,
            }
            results.append(mt5.order_send(request))
            remaining -= close_vol
        
        return results
```

## Performance Monitoring

```python
class PerformanceMonitor:
    """Real-time performance tracking."""
    
    def __init__(self, magic=None):
        self.magic = magic
        self.start_balance = mt5.account_info().balance
    
    def get_daily_pnl(self):
        """Get today's profit/loss."""
        start = datetime.now().replace(hour=0, minute=0, second=0)
        deals = mt5.history_deals_get(start, datetime.now())
        
        if self.magic:
            deals = [d for d in deals if d.magic == self.magic]
        
        return sum(d.profit + d.commission + d.swap for d in deals) if deals else 0
    
    def get_drawdown(self):
        """Calculate current drawdown."""
        account = mt5.account_info()
        peak = max(self.start_balance, account.balance)
        drawdown = (peak - account.equity) / peak * 100
        return drawdown
    
    def get_win_streak(self, days=30):
        """Get current win/loss streak."""
        start = datetime.now() - timedelta(days=days)
        deals = mt5.history_deals_get(start, datetime.now())
        
        if not deals:
            return 0
        
        profits = [d.profit for d in deals if d.entry == 1]
        
        streak = 0
        for p in reversed(profits):
            if streak >= 0 and p > 0:
                streak += 1
            elif streak <= 0 and p < 0:
                streak -= 1
            else:
                break
        
        return streak
    
    def should_stop_trading(self, max_daily_loss_pct=3, max_drawdown_pct=10):
        """Check if trading should stop for risk management."""
        account = mt5.account_info()
        
        daily_pnl = self.get_daily_pnl()
        daily_loss_pct = abs(daily_pnl) / account.balance * 100 if daily_pnl < 0 else 0
        
        if daily_loss_pct >= max_daily_loss_pct:
            return True, "Daily loss limit reached"
        
        if self.get_drawdown() >= max_drawdown_pct:
            return True, "Max drawdown reached"
        
        return False, None
```
