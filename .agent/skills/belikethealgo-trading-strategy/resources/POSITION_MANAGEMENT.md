# BeLikeTheAlgo - Position Management

> "Tu arma es el Break Even" - Benjamin
> "Prefiero que me saque en Break Even a perder dinero"

## Overview

Position management is CRITICAL in Benjamin's strategy. A good entry with poor management = LOSS. This document covers all aspects of managing positions after entry.

---

## Stop Loss Placement

### Types of Stop Loss

| Type | Location | When to Use | Risk Level |
|------|----------|-------------|------------|
| **Conservative (Default)** | Behind structural swing H/L | Any setup | Higher SL |
| **Aggressive** | Behind confirmation candle (Candle 1) | Strong trends only | Lower SL |
| **Dynamic** | Reaction candle if SL > 8 pips | Reduce oversized SL | Optimized |

### Conservative SL (Default)

```
For LONG positions:
  SL = Swing Low - Buffer (1-2 pips)
  
  Example:
       Current Price: 1.0850
              Entry: 1.0848
          Swing Low: 1.0820
             Buffer: 2 pips
                 SL: 1.0818
           Risk: 30 pips

For SHORT positions:
  SL = Swing High + Buffer (1-2 pips)
  
  Example:
       Current Price: 1.0850
              Entry: 1.0852
         Swing High: 1.0880
             Buffer: 2 pips
                 SL: 1.0882
           Risk: 30 pips
```

### Dynamic SL Reduction

When the conservative SL is > 8 pips, look for a reaction candle:

```
DYNAMIC SL ALGORITHM:

if stop_loss_pips > 8:
    # Find reaction candle (Candle 1 of Pattern 1-3)
    reaction_candle = find_pattern_candle_1()
    
    if reaction_candle:
        # Use the extreme of the reaction candle
        if direction == "LONG":
            new_sl = reaction_candle.low - buffer(0.5 pips)
        else:  # SHORT
            new_sl = reaction_candle.high + buffer(0.5 pips)
        
        # Only use if it improves risk
        if new_sl_pips < structural_sl_pips and new_sl_pips >= 3.0:
            use(new_sl)
```

**Benjamin's Quote:** "Estas pasando de arriesgar un 0.5 a arriesgar un 0.2"

```
VISUAL EXAMPLE:

Original SL (Structural):          Dynamic SL (Reaction Candle):

     Entry: 1.0850                      Entry: 1.0850
         |                                  |
         |                                  |
         |  <-- 12 pips                     |  <-- 5 pips
         |                                  v
         v                              SL: 1.0845 (behind candle 1)
     SL: 1.0838 (structural)
                                    
Risk reduced by ~58%!
```

---

## Take Profit Strategy

### TP Priority (Benjamin's Hybrid Approach)

**Priority 1: STRUCTURAL (Primary Method)**
> "El TP se coloca en el minimo/maximo estructural anterior visible en 15 minutos"

- For LONG: Target previous swing high (M15/H1)
- For SHORT: Target previous swing low (M15/H1)

**Priority 2: EXTERNAL LIQUIDITY**
| Priority | Level | Description |
|----------|-------|-------------|
| 1 | PWH/PWL | Strongest targets |
| 2 | PDH/PDL | Daily structure |
| 3 | Asia H/L | Session range |

**Priority 3: R:R BASED (Fallback)**
| Mode | Target R:R |
|------|------------|
| Normal | 1:3 |
| Aggressive | 1:4 |
| Minimum | 1:2 |

### TP Calculation Algorithm

```python
def calculate_tp(entry, sl, direction, structural_levels, liquidity_levels):
    risk = abs(entry - sl)
    
    # Priority 1: Structural
    for level in structural_levels:
        if valid_direction(level, direction):
            rr = calculate_rr(entry, level, risk)
            if rr >= 2.0:
                return level, "STRUCTURAL"
    
    # Priority 2: External Liquidity
    for level in liquidity_levels:  # Sorted by priority
        if valid_direction(level, direction):
            rr = calculate_rr(entry, level, risk)
            if rr >= 2.0:
                return level, "LIQUIDITY"
    
    # Priority 3: R:R based
    target_rr = 4.0 if aggressive_mode else 3.0
    tp = entry + (risk * target_rr * direction_multiplier)
    return tp, "RR_BASED"
```

---

## Break Even Rules

> "Tu arma es el Break Even" - This is your DEFENSIVE weapon

### When to Move to Break Even

| Trigger | Action | Reason |
|---------|--------|--------|
| Structure break in favor | Move SL to entry | Lock in safety |
| Strong impulse (+5 pips in aggressive) | Move SL to entry | Quick protection |
| Liquidity swept in our direction | Move SL to entry | Target partially achieved |
| 1R profit reached | Move SL to entry | Standard protection |

### BE Decision Logic

```python
def should_move_to_breakeven(entry, current_price, stop_loss, direction,
                              has_structure_break, aggressive_mode,
                              liquidity_swept, liquidity_level):
    
    # Calculate current profit
    if direction == "LONG":
        profit_pips = (current_price - entry) * 10000
        risk_pips = (entry - stop_loss) * 10000
    else:
        profit_pips = (entry - current_price) * 10000
        risk_pips = (stop_loss - entry) * 10000
    
    profit_ratio = profit_pips / risk_pips
    
    # TRIGGER 1: Liquidity swept (IMMEDIATE BE)
    if liquidity_swept and profit_pips > 0:
        return True, "LIQUIDITY_SWEPT"
    
    # TRIGGER 2: Aggressive mode (+5 pips or structure break)
    if aggressive_mode:
        if profit_pips >= 5.0:
            return True, "AGGRESSIVE_5PIPS"
        if has_structure_break:
            return True, "AGGRESSIVE_STRUCTURE"
    
    # TRIGGER 3: Normal mode (structure break + 0.5R)
    if has_structure_break and profit_ratio >= 0.5:
        return True, "STRUCTURE_BREAK"
    
    # TRIGGER 4: 1R reached
    if profit_ratio >= 1.0:
        return True, "1R_REACHED"
    
    return False, "WAITING"
```

### Visual BE Triggers

```
BREAK EVEN TRIGGER - Structure Break:

        Entry
          |
    +-----+-----+
    |     |     |  Structure broken here
    |     |     |  with BODY close
    |     v     |
    |   MOVE    |
    |   TO BE   |
    +-----+-----+
          |
          v
    Continue running


BREAK EVEN TRIGGER - Liquidity Swept:

       Liquidity Level
          ===
           |
    +------+------+
    | Sweep here  |  Price took liquidity
    +------+------+
           |
      MOVE TO BE immediately
           |
           v
    Lock in safety
```

---

## Partial Close Strategy

### Scaled Partials (Benjamin Optimized)

| R:R Reached | Action | Position Remaining |
|-------------|--------|-------------------|
| **1:2** | Close 50% | 50% |
| **1:3** | Close 30% (of original) | 20% |
| **Runner** | Let 20% run to external liquidity | 0% |

### Partial Close Algorithm

```python
def calculate_scaled_partials(entry, current_price, stop_loss, lot_size,
                               direction, partials_taken):
    
    # Calculate current R:R
    if direction == "LONG":
        risk = entry - stop_loss
        profit = current_price - entry
    else:
        risk = stop_loss - entry
        profit = entry - current_price
    
    current_rr = profit / risk
    
    # PARTIAL 1: 50% at 1:2
    if "1:2" not in partials_taken and current_rr >= 2.0:
        return {
            "close": True,
            "level": "1:2",
            "percentage": 50,
            "lots": lot_size * 0.50
        }
    
    # PARTIAL 2: 30% at 1:3
    if "1:2" in partials_taken and "1:3" not in partials_taken and current_rr >= 3.0:
        remaining = lot_size * 0.50  # After first partial
        return {
            "close": True,
            "level": "1:3",
            "percentage": 30,  # of original
            "lots": remaining * 0.60  # 60% of remaining = 30% of original
        }
    
    # RUNNER: 20% remaining
    if "1:2" in partials_taken and "1:3" in partials_taken:
        return {
            "close": False,
            "level": "RUNNER",
            "percentage": 20,
            "lots": lot_size * 0.20,
            "message": "Let runner go to external liquidity"
        }
    
    return {"close": False, "waiting": True}
```

### Visual Partial Close

```
Initial: 1.0 lot

          Entry
            |
            |
            v
    +-------+-------+  At 1:2 (20 pips profit on 10 pip risk)
    | CLOSE 0.50    |  Close 50% = 0.50 lots
    | Remaining:    |  Remaining: 0.50 lots
    | 0.50 lots     |
    +-------+-------+
            |
            v
    +-------+-------+  At 1:3 (30 pips profit)
    | CLOSE 0.30    |  Close 30% of original = 0.30 lots
    | Remaining:    |  Remaining: 0.20 lots
    | 0.20 lots     |
    +-------+-------+
            |
            v
    +-------+-------+  RUNNER
    | Let 0.20 run  |  20% runs to external liquidity
    | to PWH/PWL    |  or trailing stop
    +-------+-------+
            |
            v
        Full TP or
        Trail Stop
```

---

## Account-Based Management

### Risk Per Trade

| Account Status | Close % at 1:3 | Strategy |
|---------------|----------------|----------|
| **DRAWDOWN** (<-2% day) | 100% | Secure all profits |
| **NORMAL** | 75% | Standard partials |
| **PROFIT** (>+2% day) | 50% | More aggressive runners |

### Daily Limits

```
MAX_DAILY_TRADES = 3
MAX_DAILY_LOSS = 2%

if daily_loss >= 2%:
    STOP_TRADING_TODAY()
    
if trades_today >= 3:
    STOP_TRADING_TODAY()
    
if consecutive_losses >= 2:
    WAIT_NEXT_SESSION()
```

---

## Lot Size Calculation

### Formula

```python
def calculate_lot_size(account_balance, risk_percent, sl_pips, pip_value=10):
    """
    pip_value = 10 USD per pip per standard lot for EURUSD
    """
    risk_amount = account_balance * (risk_percent / 100)
    lot_size = risk_amount / (sl_pips * pip_value)
    return max(0.01, round(lot_size, 2))
```

### Examples

```
Account: $10,000
Risk: 1%
SL: 15 pips

risk_amount = 10000 * 0.01 = $100
lot_size = 100 / (15 * 10) = 0.67 lots

---

Account: $5,000
Risk: 0.5%
SL: 10 pips

risk_amount = 5000 * 0.005 = $25
lot_size = 25 / (10 * 10) = 0.25 lots

---

Account: $500
Risk: 10% (only for small accounts!)
SL: 8 pips

risk_amount = 500 * 0.10 = $50
lot_size = 50 / (8 * 10) = 0.625 -> 0.62 lots
```

---

## Position Management Flow

```
ENTRY
  |
  v
Monitor Price
  |
  +--> Check BE triggers
  |      |
  |      +--> Liquidity swept? -> MOVE TO BE
  |      +--> Structure break? -> MOVE TO BE (if profit > 0.5R)
  |      +--> +5 pips (aggressive)? -> MOVE TO BE
  |      +--> 1R reached? -> MOVE TO BE
  |
  +--> Check Partial triggers
  |      |
  |      +--> 1:2 reached? -> CLOSE 50%
  |      +--> 1:3 reached? -> CLOSE 30%
  |      +--> Runner mode -> Trail or let run
  |
  +--> Check Exit triggers
         |
         +--> TP hit? -> EXIT (or partial)
         +--> SL hit? -> EXIT (loss)
         +--> BE hit? -> EXIT (scratch)
         +--> 23:00 Spain? -> FORCE CLOSE ALL
```

---

## Forced Close (23:00 Spain)

> Benjamin's Rule: Close all positions at 23:00 Spain time

```python
def check_forced_close():
    spain_tz = pytz.timezone('Europe/Madrid')
    now_spain = datetime.now(spain_tz)
    
    # Force close between 23:00 and 23:05
    if now_spain.hour == 23 and now_spain.minute < 5:
        return True
    return False
```

**Reason:** Overnight holding = unnecessary risk, swap costs, and gap risk.

---

## Quick Reference

```
+--------------------------------------------------+
|         POSITION MANAGEMENT QUICK GUIDE          |
+--------------------------------------------------+
|                                                  |
| SL PLACEMENT:                                    |
|   Default: Behind swing H/L + 1-2 pip buffer     |
|   Dynamic: Behind reaction candle if SL > 8 pips |
|                                                  |
| TP PRIORITY:                                     |
|   1. Structural (M15/H1 swing points)            |
|   2. External Liquidity (PWH/PWL > PDH/PDL)      |
|   3. R:R Based (1:3 normal, 1:4 aggressive)      |
|                                                  |
| BREAK EVEN TRIGGERS:                             |
|   - Liquidity swept (immediate)                  |
|   - Structure break + 0.5R profit                |
|   - +5 pips in aggressive mode                   |
|   - 1R reached                                   |
|                                                  |
| PARTIALS:                                        |
|   1:2 -> Close 50%                               |
|   1:3 -> Close 30% (of original)                 |
|   Runner -> 20% to external liquidity            |
|                                                  |
| DAILY LIMITS:                                    |
|   Max 3 trades, Max 2% loss, 2 consec losses     |
|                                                  |
+--------------------------------------------------+
```

---

## Remember

> "Prefiero que me saque en Break Even a perder dinero"
> "Tu arma es el Break Even"
> "Consigue un 2-3% y pide el retiro"
