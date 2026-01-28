#!/usr/bin/env python3
"""
Production-ready MT5 Trading Bot Template

Features:
- Proper connection management with context manager
- Structured logging with file rotation
- Graceful shutdown handling
- Risk management checks
- Error recovery and reconnection
- Trade journaling

Usage:
    python base_bot.py --account 12345 --password "xxx" --server "Broker-Server"
"""

import MetaTrader5 as mt5
import pandas as pd
import numpy as np
import logging
import signal
import sys
import time
import argparse
from datetime import datetime, timedelta
from logging.handlers import RotatingFileHandler
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Tuple, List


# =============================================================================
# LOGGING SETUP
# =============================================================================

def setup_logging(name: str, log_file: str = "trading_bot.log") -> logging.Logger:
    """Configure logging with console and file handlers."""
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    
    # Console handler
    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(message)s',
        datefmt='%H:%M:%S'
    ))
    
    # File handler with rotation
    file_handler = RotatingFileHandler(
        log_file, maxBytes=5*1024*1024, backupCount=5
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)s | %(message)s'
    ))
    
    logger.addHandler(console)
    logger.addHandler(file_handler)
    
    return logger


# =============================================================================
# DATA CLASSES
# =============================================================================

@dataclass
class TradeConfig:
    """Trading configuration parameters."""
    symbol: str
    timeframe: int = mt5.TIMEFRAME_H1
    lot_size: float = 0.1
    max_positions: int = 1
    magic: int = 123456
    sl_pips: float = 50
    tp_pips: float = 100
    max_spread: int = 5
    deviation: int = 20
    risk_percent: float = 1.0


@dataclass  
class RiskConfig:
    """Risk management configuration."""
    max_daily_loss_percent: float = 3.0
    max_drawdown_percent: float = 10.0
    min_margin_level: float = 150.0
    max_trades_per_day: int = 10


# =============================================================================
# MT5 CONNECTION MANAGER
# =============================================================================

class MT5Connection:
    """Context manager for MT5 connections with auto-reconnect."""
    
    def __init__(self, login: int, password: str, server: str, 
                 path: str = None, timeout: int = 60000):
        self.login = login
        self.password = password
        self.server = server
        self.path = path
        self.timeout = timeout
        self.logger = logging.getLogger('MT5Connection')
    
    def __enter__(self):
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
        return False
    
    def connect(self) -> bool:
        """Initialize and login to MT5."""
        kwargs = {}
        if self.path:
            kwargs['path'] = self.path
        if self.timeout:
            kwargs['timeout'] = self.timeout
        
        if not mt5.initialize(**kwargs):
            error = mt5.last_error()
            self.logger.error(f"MT5 init failed: {error}")
            raise ConnectionError(f"MT5 initialization failed: {error}")
        
        if not mt5.login(self.login, password=self.password, server=self.server):
            error = mt5.last_error()
            mt5.shutdown()
            self.logger.error(f"MT5 login failed: {error}")
            raise ConnectionError(f"MT5 login failed: {error}")
        
        account = mt5.account_info()
        self.logger.info(f"Connected to {account.server}, Account: {account.login}")
        self.logger.info(f"Balance: {account.balance} {account.currency}")
        
        return True
    
    def disconnect(self):
        """Shutdown MT5 connection."""
        mt5.shutdown()
        self.logger.info("MT5 connection closed")
    
    def is_connected(self) -> bool:
        """Check if terminal is connected."""
        terminal = mt5.terminal_info()
        return terminal is not None and terminal.connected
    
    def reconnect(self, max_attempts: int = 3, delay: int = 5) -> bool:
        """Attempt to reconnect."""
        for attempt in range(max_attempts):
            self.logger.warning(f"Reconnection attempt {attempt + 1}/{max_attempts}")
            try:
                self.disconnect()
                time.sleep(delay)
                self.connect()
                return True
            except Exception as e:
                self.logger.error(f"Reconnection failed: {e}")
                time.sleep(delay)
        return False


# =============================================================================
# RISK MANAGER
# =============================================================================

class RiskManager:
    """Handle all risk management checks."""
    
    def __init__(self, config: RiskConfig, magic: int = None):
        self.config = config
        self.magic = magic
        self.logger = logging.getLogger('RiskManager')
        self.start_balance = mt5.account_info().balance
        self.daily_trades = 0
        self.last_trade_date = None
    
    def reset_daily_counters(self):
        """Reset daily counters if new day."""
        today = datetime.now().date()
        if self.last_trade_date != today:
            self.daily_trades = 0
            self.last_trade_date = today
    
    def can_trade(self) -> Tuple[bool, str]:
        """Check all risk conditions before trading."""
        self.reset_daily_counters()
        
        # Check margin level
        account = mt5.account_info()
        if account.margin_level > 0 and account.margin_level < self.config.min_margin_level:
            return False, f"Margin level too low: {account.margin_level:.1f}%"
        
        # Check daily loss
        daily_pnl = self._get_daily_pnl()
        max_loss = account.balance * (self.config.max_daily_loss_percent / 100)
        if daily_pnl < -max_loss:
            return False, f"Daily loss limit reached: {daily_pnl:.2f}"
        
        # Check drawdown
        drawdown = self._get_drawdown()
        if drawdown > self.config.max_drawdown_percent:
            return False, f"Max drawdown reached: {drawdown:.1f}%"
        
        # Check daily trade limit
        if self.daily_trades >= self.config.max_trades_per_day:
            return False, f"Daily trade limit reached: {self.daily_trades}"
        
        return True, "OK"
    
    def _get_daily_pnl(self) -> float:
        """Calculate today's P&L."""
        start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        deals = mt5.history_deals_get(start, datetime.now())
        
        if not deals:
            return 0
        
        if self.magic:
            deals = [d for d in deals if d.magic == self.magic]
        
        return sum(d.profit + d.commission + d.swap for d in deals)
    
    def _get_drawdown(self) -> float:
        """Calculate current drawdown percentage."""
        account = mt5.account_info()
        peak = max(self.start_balance, account.balance)
        if peak == 0:
            return 0
        return (peak - account.equity) / peak * 100
    
    def record_trade(self):
        """Record a trade for daily counting."""
        self.daily_trades += 1


# =============================================================================
# BASE STRATEGY (Abstract)
# =============================================================================

class BaseStrategy(ABC):
    """Abstract base class for trading strategies."""
    
    def __init__(self, config: TradeConfig):
        self.config = config
        self.logger = logging.getLogger(self.__class__.__name__)
    
    @abstractmethod
    def get_signal(self) -> int:
        """
        Generate trading signal.
        Returns: 1 (buy), -1 (sell), 0 (hold)
        """
        pass
    
    def get_data(self, bars: int = 100) -> pd.DataFrame:
        """Fetch OHLC data as DataFrame."""
        rates = mt5.copy_rates_from_pos(
            self.config.symbol, 
            self.config.timeframe, 
            0, 
            bars
        )
        if rates is None:
            return pd.DataFrame()
        
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        df.set_index('time', inplace=True)
        return df


# =============================================================================
# EXAMPLE STRATEGY: SMA CROSSOVER
# =============================================================================

class SMACrossoverStrategy(BaseStrategy):
    """Simple Moving Average crossover strategy."""
    
    def __init__(self, config: TradeConfig, fast: int = 10, slow: int = 20):
        super().__init__(config)
        self.fast = fast
        self.slow = slow
    
    def get_signal(self) -> int:
        df = self.get_data(self.slow + 10)
        if df.empty:
            return 0
        
        df['sma_fast'] = df['close'].rolling(self.fast).mean()
        df['sma_slow'] = df['close'].rolling(self.slow).mean()
        
        # Golden cross
        if (df['sma_fast'].iloc[-1] > df['sma_slow'].iloc[-1] and 
            df['sma_fast'].iloc[-2] <= df['sma_slow'].iloc[-2]):
            self.logger.info("BUY signal: Golden cross detected")
            return 1
        
        # Death cross
        if (df['sma_fast'].iloc[-1] < df['sma_slow'].iloc[-1] and 
            df['sma_fast'].iloc[-2] >= df['sma_slow'].iloc[-2]):
            self.logger.info("SELL signal: Death cross detected")
            return -1
        
        return 0


# =============================================================================
# ORDER EXECUTOR
# =============================================================================

class OrderExecutor:
    """Handle order execution and position management."""
    
    def __init__(self, config: TradeConfig):
        self.config = config
        self.logger = logging.getLogger('OrderExecutor')
    
    def check_spread(self) -> bool:
        """Verify spread is acceptable."""
        info = mt5.symbol_info(self.config.symbol)
        if info.spread > self.config.max_spread:
            self.logger.warning(f"Spread too high: {info.spread}")
            return False
        return True
    
    def get_position(self) -> Optional[object]:
        """Get current position for this symbol/magic."""
        positions = mt5.positions_get(symbol=self.config.symbol)
        if positions:
            for pos in positions:
                if pos.magic == self.config.magic:
                    return pos
        return None
    
    def open_trade(self, direction: int) -> Tuple[bool, str]:
        """Open a new trade."""
        if not self.check_spread():
            return False, "Spread too high"
        
        symbol_info = mt5.symbol_info(self.config.symbol)
        if not symbol_info.visible:
            mt5.symbol_select(self.config.symbol, True)
        
        tick = mt5.symbol_info_tick(self.config.symbol)
        pip = symbol_info.point * 10
        
        if direction == 1:
            order_type = mt5.ORDER_TYPE_BUY
            price = tick.ask
            sl = price - (self.config.sl_pips * pip)
            tp = price + (self.config.tp_pips * pip)
        else:
            order_type = mt5.ORDER_TYPE_SELL
            price = tick.bid
            sl = price + (self.config.sl_pips * pip)
            tp = price - (self.config.tp_pips * pip)
        
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": self.config.symbol,
            "volume": self.config.lot_size,
            "type": order_type,
            "price": price,
            "sl": round(sl, symbol_info.digits),
            "tp": round(tp, symbol_info.digits),
            "deviation": self.config.deviation,
            "magic": self.config.magic,
            "comment": "PythonBot",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        # Validate
        check = mt5.order_check(request)
        if check.retcode != 0:
            return False, f"Order check failed: {check.comment}"
        
        # Execute
        result = mt5.order_send(request)
        
        if result.retcode == mt5.TRADE_RETCODE_DONE:
            self.logger.info(
                f"{'BUY' if direction == 1 else 'SELL'} executed: "
                f"Price={price:.5f}, SL={sl:.5f}, TP={tp:.5f}"
            )
            return True, f"Order #{result.order} executed"
        
        return False, f"Order failed: {result.comment}"
    
    def close_position(self, position) -> Tuple[bool, str]:
        """Close an existing position."""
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
            "deviation": self.config.deviation,
            "magic": self.config.magic,
            "comment": "Close",
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        
        result = mt5.order_send(request)
        
        if result.retcode == mt5.TRADE_RETCODE_DONE:
            self.logger.info(f"Position #{position.ticket} closed at {price:.5f}")
            return True, f"Position closed, Profit: {position.profit:.2f}"
        
        return False, f"Close failed: {result.comment}"


# =============================================================================
# TRADING BOT
# =============================================================================

class TradingBot:
    """Main trading bot orchestrator."""
    
    def __init__(self, connection: MT5Connection, strategy: BaseStrategy,
                 trade_config: TradeConfig, risk_config: RiskConfig):
        self.connection = connection
        self.strategy = strategy
        self.trade_config = trade_config
        self.risk_manager = RiskManager(risk_config, trade_config.magic)
        self.executor = OrderExecutor(trade_config)
        self.logger = logging.getLogger('TradingBot')
        self.running = False
    
    def start(self, check_interval: int = 60):
        """Start the trading loop."""
        self.running = True
        self.logger.info(f"Bot started on {self.trade_config.symbol}")
        
        while self.running:
            try:
                self._tick()
                time.sleep(check_interval)
            except KeyboardInterrupt:
                self.logger.info("Shutdown requested")
                self.stop()
            except Exception as e:
                self.logger.exception(f"Error in main loop: {e}")
                if not self.connection.is_connected():
                    if not self.connection.reconnect():
                        self.logger.critical("Failed to reconnect, stopping bot")
                        self.stop()
                time.sleep(check_interval)
    
    def stop(self):
        """Stop the trading loop."""
        self.running = False
        self.logger.info("Bot stopped")
    
    def _tick(self):
        """Single iteration of the trading loop."""
        # Check risk
        can_trade, reason = self.risk_manager.can_trade()
        if not can_trade:
            self.logger.warning(f"Trading blocked: {reason}")
            return
        
        # Get current position
        position = self.executor.get_position()
        
        # Get signal
        signal = self.strategy.get_signal()
        
        if signal == 0:
            return
        
        # Execute based on signal and current position
        if position is None:
            # No position, open new one
            if len(mt5.positions_get(symbol=self.trade_config.symbol) or []) < self.trade_config.max_positions:
                success, msg = self.executor.open_trade(signal)
                if success:
                    self.risk_manager.record_trade()
                self.logger.info(msg)
        else:
            # Have position, check if signal is opposite
            if (signal == 1 and position.type == 1) or (signal == -1 and position.type == 0):
                success, msg = self.executor.close_position(position)
                self.logger.info(msg)
                if success:
                    success, msg = self.executor.open_trade(signal)
                    if success:
                        self.risk_manager.record_trade()
                    self.logger.info(msg)


# =============================================================================
# SIGNAL HANDLERS
# =============================================================================

def create_signal_handler(bot: TradingBot):
    """Create signal handler for graceful shutdown."""
    def handler(signum, frame):
        logging.info(f"Received signal {signum}, shutting down...")
        bot.stop()
    return handler


# =============================================================================
# MAIN
# =============================================================================

def main():
    parser = argparse.ArgumentParser(description='MT5 Trading Bot')
    parser.add_argument('--account', type=int, required=True, help='Account number')
    parser.add_argument('--password', type=str, required=True, help='Account password')
    parser.add_argument('--server', type=str, required=True, help='Broker server')
    parser.add_argument('--symbol', type=str, default='EURUSD', help='Trading symbol')
    parser.add_argument('--lot', type=float, default=0.1, help='Lot size')
    parser.add_argument('--interval', type=int, default=60, help='Check interval in seconds')
    
    args = parser.parse_args()
    
    # Setup logging
    logger = setup_logging('TradingBot')
    logger.info("=" * 50)
    logger.info("MT5 Trading Bot Starting")
    logger.info("=" * 50)
    
    # Configurations
    trade_config = TradeConfig(
        symbol=args.symbol,
        lot_size=args.lot,
        magic=123456,
    )
    
    risk_config = RiskConfig()
    
    # Connect and run
    try:
        with MT5Connection(args.account, args.password, args.server) as conn:
            strategy = SMACrossoverStrategy(trade_config)
            bot = TradingBot(conn, strategy, trade_config, risk_config)
            
            # Setup signal handlers
            signal.signal(signal.SIGINT, create_signal_handler(bot))
            signal.signal(signal.SIGTERM, create_signal_handler(bot))
            
            # Start trading
            bot.start(check_interval=args.interval)
            
    except Exception as e:
        logger.exception(f"Fatal error: {e}")
        sys.exit(1)
    
    logger.info("Bot terminated")


if __name__ == "__main__":
    main()
