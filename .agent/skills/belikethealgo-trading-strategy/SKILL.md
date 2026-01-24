---
name: belikethealgo-trading-strategy
description: Implements Benjamin's SMC intraday trading strategy for EURUSD/GBPUSD. Use when building trading bots, analyzing forex setups, validating entries with Smart Money Concepts (liquidity sweeps, order blocks, FVGs, pattern 1-3), or managing positions with break-even and partials. Triggers: trading bot, forex strategy, SMC, Smart Money, liquidity sweep, order block, FVG, break even, EURUSD.
---

# BeLikeTheAlgo Trading Strategy

> Complete specification of Benjamin's Smart Money Concepts (SMC) intraday strategy.

## Philosophy (Benjamin's Core Principles)

> "El trading es 95% esperar" - Trading is 95% waiting

### The 12 Golden Rules

| # | Spanish (Original) | English | Implementation |
|---|-------------------|---------|----------------|
| 1 | "Cuando no hay sweep, no hay trade" | No sweep = No trade | MANDATORY: Reject setups without liquidity sweep |
| 2 | "Los stop loss están en los máximos y mínimos" | SL behind structural levels | Place SL behind swing H/L |
| 3 | "Tu arma es el Break Even" | BE is your defensive weapon | Move to BE after impulse/structure break |
| 4 | "Ratio 1:2 mínimo, 1:3 óptimo" | Minimum 1:2 R:R | Reject trades < 1:2 R:R |
| 5 | "Siempre Top-Down" | Always analyze HTF first | D1 → H4 → H1 → M15 → M5 → M1 |
| 6 | "Patrón 1-3 es confirmación" | Wait for candle 3 to close | Never enter before pattern completes |
| 7 | "Kill-zones: Solo London y NY" | Only London/NY sessions | Block trades outside 09-11 / 14-16 ESP |
| 8 | "30 minutos antes de noticia: NO" | Block pre-news | Allow POST-news (sweep opportunity) |
| 9 | "DXY confirmación obligatoria" | EURUSD/DXY must be inverse | Validate SMT divergence |
| 10 | "OB requiere inducement" | OB invalid without prior liquidity | Check for sweep before OB |
| 11 | "Esto me lo tiene que romper con cuerpo" | BOS requires body close | Wick break = sweep, not BOS |
| 12 | "Consigue 2-3% y pide retiro" | Realistic monthly target | Don't overtrade |

---

## Session Filters (Killzones)

### Valid Trading Windows (Spain/Madrid Time)

```
LONDON KILLZONE:   09:00 - 11:00  [HIGH PRIORITY]
NEW YORK KILLZONE: 14:00 - 16:00  [HIGH PRIORITY]
ASIA (optional):   00:00 - 06:00  [LOW PRIORITY - requires --asia flag]
```

### Blocked Periods

- 30 minutes BEFORE high-impact news (USD/EUR)
- Friday after 16:00 (weekend risk)
- Bank holidays (no institutional flow)
- Outside killzones = "Tierra de nadie" (no man's land)

### Session Logic

```python
def can_trade(current_time_spain):
    if is_within(current_time_spain, "09:00", "11:00"):
        return True, "LONDON"
    if is_within(current_time_spain, "14:00", "16:00"):
        return True, "NEW_YORK"
    if asia_mode and is_within(current_time_spain, "00:00", "06:00"):
        return True, "ASIA"
    return False, "BLOCKED"
```

---

## Multi-Timeframe Analysis (Top-Down)

### Hierarchy

```
D1/W1  --> BIAS (Bullish/Bearish overall direction)
  |
  v
H4/H1  --> POI Zones (Unmitigated FVG, OB, External Liquidity)
  |
  v
M15    --> Liquidity Levels (PDH/PDL, Asia Range, Sweeps detection)
  |
  v
M5/M1  --> Entry Execution (Pattern 1-3, BOS confirmation)
```

### HTF Rules (H4/H1)

- **Purpose**: Define BIAS direction and locate POIs
- **POI Requirement**: Must be UNMITIGATED (price hasn't touched it)
- **If POI is mitigated**: Reduce confidence by 15-20%

### LTF Rules (M5/M1)

- **Purpose**: Entry execution ONLY
- **Pattern 1-3**: Required for confirmation
- **BOS validation**: Must close with BODY, not wick
  - Wick break = Liquidity sweep (potential reversal)
  - Body close = Structure break (continuation)

---

## Liquidity Levels (Priority Order)

| Priority | Level | Abbreviation | Description |
|----------|-------|--------------|-------------|
| 1 | Previous Week High/Low | PWH/PWL | Highest priority external liquidity |
| 2 | Previous Day High/Low | PDH/PDL | Daily structure levels |
| 3 | Asia Session High/Low | Asia H/L | Overnight range manipulation |
| 4 | Frankfurt High/Low | Frankfurt H/L | Pre-London range |
| 5 | Equal Highs/Lows | EQH/EQL | Liquidity pools (stop clusters) |
| 6 | Trendline Liquidity | TL | Diagonal liquidity |

### Liquidity Detection Logic

```
SWEEP DETECTED when:
  - Previous candle HIGH < Level AND Current candle HIGH > Level
  - AND Current candle CLOSES below Level (for high sweep)
  
  OR
  
  - Previous candle LOW > Level AND Current candle LOW < Level  
  - AND Current candle CLOSES above Level (for low sweep)
```

---

## Points of Interest (POI) - Priority Hierarchy

### 1. Rejection Block (Highest Priority)

```
Definition: Wick that liquidates previous wick and rejects

         |
    -----+-----  Previous High
         |
      +--+--+
      |     |    <-- Rejection Block: This wick swept above
      +--+--+        and closed back inside
         |
```

- Must be unmitigated
- Highest probability reversal zone
- Entry: At the rejection wick level

### 2. Fair Value Gap / Imbalance (FVG)

```
BULLISH FVG:
                    +---+
                    |   | Candle 3
              GAP   +---+
              ===   
        +---+       
        |   | Candle 1
        +---+

Condition: Candle 3 LOW > Candle 1 HIGH
```

- Gap between candle 1 high and candle 3 low
- Must be "clean" (price hasn't filled it)
- Entry: Inside the FVG zone

### 3. Order Block (Requires Inducement!)

```
VALID ORDER BLOCK (with inducement):

     $$$  <-- Liquidity Pool
      |
   [Sweep]  <-- INDUCEMENT: Price takes liquidity
      |
   +--+--+
   | OB  |  <-- Order Block: Last opposite candle
   +--+--+
      |
      v
   [Strong Impulse Away]


INVALID ORDER BLOCK (no inducement):

   +--+--+
   | OB  |  <-- NO prior liquidity sweep = INVALID
   +--+--+
      |
      v
   [Impulse]
```

**CRITICAL**: Order Block is INVALID without prior inducement (liquidity sweep)

---

## Entry Model (The Setup Sequence)

### Required Steps

```
1. SWEEP      --> Price takes liquidity (PDH/PDL, Asia, PWH/PWL)
      |
      v
2. POI        --> Price touches unmitigated zone (FVG, OB, Rejection Block)
      |
      v
3. PATTERN    --> 1-3 candle pattern confirms direction
      |
      v
4. EXECUTE    --> Enter on candle 3 close OR pullback to created FVG
```

### Pattern 1-3 (Confirmation Pattern)

```
BULLISH PATTERN 1-3:

                    Candle 3 (CONFIRMATION)
                         |
                    +----+----+
                    |    ^    |  <-- Strong bullish close
                    |    |    |      (Displacement)
                    +----+----+
                         |
                    +----+----+
                    |         |  <-- Candle 2: Small body
                    +----+----+      (Indecision/Reaction)
                         |
                    +----+----+
                    |    |    |
                    |    |    |  <-- Candle 1: Long lower wick
                    +----+----+      (Rejection/Sweep)
                         |
                         v
                   [Liquidity Swept]
                   
ENTRY: At close of Candle 3 or pullback to FVG created by Candle 3
SL: Below Candle 1 low (the sweep level)
```

```
BEARISH PATTERN 1-3:

                   [Liquidity Swept]
                         ^
                         |
                    +----+----+
                    |    |    |  <-- Candle 1: Long upper wick
                    |    |    |      (Rejection/Sweep)
                    +----+----+
                         |
                    +----+----+
                    |         |  <-- Candle 2: Small body
                    +----+----+      (Indecision/Reaction)
                         |
                    +----+----+
                    |    |    |  <-- Strong bearish close
                    |    v    |      (Displacement)
                    +----+----+
                         |
                    Candle 3 (CONFIRMATION)

ENTRY: At close of Candle 3 or pullback to FVG created by Candle 3
SL: Above Candle 1 high (the sweep level)
```

---

## Position Management

### Stop Loss Placement

| Type | Location | When to Use | Risk |
|------|----------|-------------|------|
| Conservative | Behind structural swing H/L | Default - any setup | Higher |
| Aggressive | Behind confirmation candle (Candle 1) | Strong trends only | Lower |
| Dynamic | Find reaction candle if SL > 8 pips | Reduce oversized SL | Optimized |

### Dynamic SL Reduction

```python
if stop_loss_pips > 8:
    # Find reaction candle (the Candle 1 of pattern 1-3)
    reaction_candle = find_pattern_candle_1()
    if reaction_candle:
        new_sl = reaction_candle.extreme + buffer
        if new_sl_pips < original_sl_pips:
            use(new_sl)  # Reduced risk
```

### Take Profit (Hybrid Approach)

**Priority 1: STRUCTURAL (Benjamin's primary method)**

> "El TP se coloca en el mínimo/máximo estructural anterior visible en 15 minutos"

- For LONG: Target = Previous High, PWH, PDH (external liquidity above)
- For SHORT: Target = Previous Low, PWL, PDL (external liquidity below)
- Define TP level using M15/H1 swing points

**Priority 2: EXTERNAL LIQUIDITY**

- PWH/PWL > PDH/PDL > Asia H/L (in priority order)

**Priority 3: R:R BASED (fallback)**

| Mode | Target R:R |
|------|------------|
| Normal | 1:3 |
| Aggressive | 1:4 |
| Minimum acceptable | 1:2 |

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
    for level in liquidity_levels:
        if valid_direction(level, direction):
            rr = calculate_rr(entry, level, risk)
            if rr >= 2.0:
                return level, "LIQUIDITY"
    
    # Priority 3: R:R based
    target_rr = 4.0 if aggressive_mode else 3.0
    tp = entry + (risk * target_rr * direction_multiplier)
    return tp, "RR_BASED"
```

### Break Even Rules

| Trigger | Action | Reason |
|---------|--------|--------|
| Structure break in favor | Move SL to entry | "Tu arma es el Break Even" |
| Strong impulse (+5 pips in aggressive) | Move SL to entry | Lock in gains |
| Liquidity swept in our direction | Move SL to entry | Target achieved partially |
| 1R profit reached | Move SL to entry | Standard protection |

### Partial Closes (Scaled Exits)

| R:R Reached | Action | Position Remaining |
|-------------|--------|-------------------|
| 1:2 | Close 50% | 50% |
| 1:3 | Close 30% (of original) | 20% |
| Runner | Let 20% run to external liquidity | 0% |

```
Initial: 1.0 lot

At 1:2 --> Close 0.50 lot (50%), remaining 0.50 lot
At 1:3 --> Close 0.30 lot (30%), remaining 0.20 lot  
Runner --> Let 0.20 lot (20%) run until external liquidity or reversal
```

---

## Risk Management

### Risk Levels Per Trade

| Level | Percentage | Account Restriction |
|-------|------------|---------------------|
| ultraconservative | 0.25% | Any account |
| conservative | 0.5% | Any account |
| normal (DEFAULT) | 1.0% | Any account |
| moderate | 2.0% | Any account |
| aggressive | 10.0% | **ONLY accounts < $1000** |

**CRITICAL**: 10% risk is AUTO-BLOCKED if account balance >= $1000

### Daily Limits

- Maximum 3 trades per day
- Maximum 2% daily loss --> Stop trading for the day
- After 2 consecutive losses --> Wait for next session

### Lot Size Calculation

```python
def calculate_lot_size(balance, risk_percent, sl_pips, pip_value=10):
    risk_amount = balance * (risk_percent / 100)
    lot_size = risk_amount / (sl_pips * pip_value)
    return max(0.01, round(lot_size, 2))
```

---

## DXY Correlation (SMT Divergence)

### Required Confirmation for EURUSD

```
EURUSD LONG valid when:
    EURUSD sweeps LOW  +  DXY sweeps HIGH
    (Inverse correlation confirmed)

EURUSD SHORT valid when:
    EURUSD sweeps HIGH  +  DXY sweeps LOW
    (Inverse correlation confirmed)
```

### Visual Example

```
VALID LONG SETUP (SMT Divergence):

EURUSD:                    DXY:
                           
    |                          /\
    |                         /  \
    |   /                    /    \
    \  /                    /      \
     \/  <-- Sweeps LOW    HIGH swept -->
     
Both sweep at same time = HIGH PROBABILITY REVERSAL
```

---

## News Filter Rules

### Pre-News (30 minutes before)

- **BLOCK** all new entries
- Manage existing positions:
  - Consider closing if in profit
  - Move to BE if possible
  - Reduce position size

### Post-News (After release)

- **ALLOW** entries - this is when sweeps happen!
- Look for extreme candles:
  - M1 candle > 50 pips = A+ setup
  - M1 candle > 100 pips = A++ setup (98% confidence)
- Wait 5-10 minutes for rebound confirmation

```
NEWS SWEEP SETUP (A++):

Before News:          During News:         After News:
                      
    ___                   ^                    ___
   |   |                 /|\               /| |   |
   |   |                / | \             / | |   |
   |   |               /  |  \           /  | |   |
   |___|              /   |   \         /   | |___|
                     v    |    v       v    |
                    SPIKE (>100 pips)    REBOUND
                    
Entry: On rebound after spike, in direction opposite to spike
```

---

## Pre-Entry Checklist

```
[ ] 1. KILLZONE: Is it London (09-11) or NY (14-16)?
[ ] 2. SWEEP: Is there a liquidity sweep? (PDH/PDL/Asia/PWH/PWL)
[ ] 3. BIAS: Is sweep aligned with HTF bias?
[ ] 4. POI: Is there an unmitigated POI nearby?
[ ] 5. INDUCEMENT: If using OB, does it have prior liquidity sweep?
[ ] 6. PATTERN: Is Pattern 1-3 complete? (wait for candle 3 CLOSE)
[ ] 7. DXY: Is DXY showing inverse correlation?
[ ] 8. R:R: Is ratio >= 1:2?
[ ] 9. NEWS: No high-impact news in next 30 minutes?
[ ] 10. RISK: Is daily loss < 2%? Less than 3 trades today?

ALL BOXES CHECKED = EXECUTE TRADE
ANY BOX UNCHECKED = NO TRADE
```

---

## Setup Grading

| Grade | Requirements | Confidence | Action |
|-------|--------------|------------|--------|
| A++ | Sweep + HTF POI + Pattern 1-3 + DXY + News Spike | 95-98% | Execute immediately |
| A+ | Sweep + POI + Pattern 1-3 + DXY | 85-95% | Execute |
| A | Sweep + POI + Pattern 1-3 | 75-85% | Execute with caution |
| B | Sweep + BOS (no pattern) | 60-75% | Wait for better setup |
| C | No sweep | <60% | NO TRADE |

---

## Resources

- [Detailed Entry Checklist](resources/ENTRY_CHECKLIST.md)
- [Position Management Rules](resources/POSITION_MANAGEMENT.md)
- [Real Trade Examples with ASCII](resources/TRADE_EXAMPLES.md)
