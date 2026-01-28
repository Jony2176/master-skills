# BeLikeTheAlgo - Entry Checklist

> "El trading es 95% esperar" - Benjamin

## Pre-Entry Checklist (10 Points)

Before ANY trade, verify ALL 10 points. **ALL boxes must be checked**.

```
[ ] 1. KILLZONE     - Am I in London (09-11) or NY (14-16) Spain time?
[ ] 2. SWEEP        - Is there a liquidity sweep? (PDH/PDL/Asia/PWH/PWL)
[ ] 3. BIAS         - Is sweep aligned with HTF bias (D1)?
[ ] 4. POI          - Is there an unmitigated POI nearby (FVG/OB)?
[ ] 5. INDUCEMENT   - If using OB, does it have prior liquidity sweep?
[ ] 6. PATTERN      - Is Pattern 1-3 complete? (wait for candle 3 CLOSE)
[ ] 7. DXY          - Is DXY showing inverse correlation (SMT)?
[ ] 8. R:R          - Is ratio >= 1:2 (minimum), ideally 1:3?
[ ] 9. NEWS         - No high-impact news in next 30 minutes?
[ ] 10. RISK        - Is daily loss < 2%? Less than 3 trades today?

ALL BOXES CHECKED = EXECUTE TRADE
ANY BOX UNCHECKED = NO TRADE
```

---

## Detailed Checklist Breakdown

### 1. Killzone Verification

```
VALID TRADING WINDOWS (Spain/Madrid Time):

LONDON KILLZONE:   09:00 - 11:00  [HIGH PRIORITY]
  - Manipulation of Asia range
  - Frankfurt liquidity sweep
  - Highest volume/volatility

NEW YORK KILLZONE: 14:00 - 16:00  [HIGH PRIORITY]
  - Continuation or reversal of London
  - Fresh liquidity from US open
  - Often targets London's high/low

ASIA (optional):   00:00 - 06:00  [LOW PRIORITY - Demo only]
  - Requires --asia flag
  - Uses H1 sweeps (less reliable)
  - For testing/demo accounts only
```

**BLOCKED PERIODS:**
- 30 minutes BEFORE high-impact news (USD/EUR)
- Friday after 16:00 (weekend gap risk)
- Bank holidays (no institutional flow)
- Outside killzones = "Tierra de nadie" (no man's land)

---

### 2. Sweep Verification

```
SWEEP DETECTION ALGORITHM:

For HIGH sweep (SHORT bias):
  Previous candle HIGH < Level
  AND Current candle HIGH > Level
  AND Current candle CLOSE < Level (key!)

For LOW sweep (LONG bias):
  Previous candle LOW > Level
  AND Current candle LOW < Level
  AND Current candle CLOSE > Level (key!)
```

**Liquidity Priority (Benjamin's hierarchy):**

| Priority | Level | Description |
|----------|-------|-------------|
| 1 | PWH/PWL | Previous Week High/Low - Strongest liquidity |
| 2 | PDH/PDL | Previous Day High/Low - Daily structure |
| 3 | Asia H/L | Overnight range - Manipulation target |
| 4 | Frankfurt H/L | Pre-London range |
| 5 | EQH/EQL | Equal Highs/Lows - Stop clusters |
| 6 | Trendlines | Diagonal liquidity |

**CRITICAL:** "Cuando no hay sweep, no hay trade" - No sweep = No trade

---

### 3. Bias Alignment

```
HTF ANALYSIS FLOW:

D1/W1  --> OVERALL BIAS
  |
  v
H4     --> Zone identification + POI
  |
  v
H1     --> Entry zone refinement
```

**Bias Rules:**
- D1 BULLISH = Look for LONG setups only
- D1 BEARISH = Look for SHORT setups only
- D1 RANGING = Wait for direction

**Aggressive Mode Exception:**
- Counter-trend allowed IF sweep is from higher timeframe level (PWH/PWL)
- Must have clear confirmation on M5
- Use reduced risk (0.5%)

---

### 4. POI Validation

**Types of POI (Priority Order):**

1. **Rejection Block** (Highest)
   - Wick that liquidates previous wick and rejects
   - Must be unmitigated
   
2. **Fair Value Gap (FVG)**
   - Gap between candle 1 high and candle 3 low
   - Must be "clean" (unfilled)
   
3. **Order Block** (Requires Inducement!)
   - Last opposite candle before impulse
   - **INVALID without prior liquidity sweep**

```
POI MITIGATION CHECK:

UNMITIGATED = Price has NOT touched the zone since formation
MITIGATED = Price has already reacted to the zone (don't use)

Check M15/H1 for recent POIs that haven't been tested.
```

---

### 5. Inducement for Order Blocks

```
VALID ORDER BLOCK (with inducement):

     $$$  <-- Liquidity Pool (stops)
      |
   [Sweep]  <-- INDUCEMENT: Price takes liquidity FIRST
      |
   +--+--+
   | OB  |  <-- Order Block: Valid because sweep happened
   +--+--+
      |
      v
   [Strong Impulse Away]


INVALID ORDER BLOCK (no inducement):

   +--+--+
   | OB  |  <-- NO prior sweep = INVALID (don't use!)
   +--+--+
      |
      v
   [Impulse]
```

**Rule:** "OB requiere liquidez previa" - OB needs prior liquidity sweep

---

### 6. Pattern 1-3 Confirmation

```
BULLISH PATTERN 1-3:

                    Candle 3 (CONFIRMATION)
                         |
                    +----+----+
                    |    ^    |  <-- Strong bullish close
                    |    |    |      Body > 50% of range
                    +----+----+
                         |
                    +----+----+
                    |         |  <-- Candle 2: Small body
                    +----+----+      (Indecision/Reaction)
                         |
                    +----+----+
                    |    |    |
                    |    |    |  <-- Candle 1: Long lower wick
                    +----+----+      Wick > 1.5x body
                         |
                         v
                   [Liquidity Swept]
```

**Pattern Validation:**
- Candle 1: Rejection wick > 1.5x body size
- Candle 2: Small body (< 60% of candle 1)
- Candle 3: Strong displacement body (> 1.2x candle 2)

**CRITICAL:** Wait for candle 3 to CLOSE before entering!

---

### 7. DXY Correlation (SMT Divergence)

```
EURUSD LONG valid when:
    EURUSD sweeps LOW  +  DXY sweeps HIGH
    (Both reverse at same time = HIGH PROBABILITY)

EURUSD SHORT valid when:
    EURUSD sweeps HIGH  +  DXY sweeps LOW

VISUAL:

EURUSD:                    DXY:
                            
    |                          /\
    |                         /  \
    |   /                    /    \
    \  /                    /      \
     \/  <-- Sweeps LOW    HIGH swept -->
     
Both sweep at same time = SMT DIVERGENCE = EXECUTE
```

---

### 8. Risk:Reward Calculation

```
MINIMUM R:R Requirements:

| Scenario | Minimum | Optimal | Action |
|----------|---------|---------|--------|
| Standard | 1:2     | 1:3     | Execute if >= 1:2 |
| Aggressive| 1:3    | 1:4     | Execute if >= 1:3 |

R:R CALCULATION:

Risk = Entry - Stop Loss
Reward = Take Profit - Entry

R:R = Reward / Risk

Example:
  Entry: 1.0850
  SL: 1.0830 (20 pips risk)
  TP: 1.0910 (60 pips reward)
  R:R = 60/20 = 3.0 = 1:3 OK!
```

**REJECT trades with R:R < 1:2**

---

### 9. News Filter

```
NEWS BLOCKING RULES:

BEFORE NEWS (30 minutes):
  - BLOCK new entries
  - Manage existing positions:
    * Move to BE if possible
    * Consider closing if in profit
    * Reduce position size

DURING NEWS:
  - DO NOT ENTER
  - Wait for spike/sweep

AFTER NEWS (5-30 minutes):
  - OPTIMAL ENTRY WINDOW!
  - Look for news sweep (vela > 100 pips)
  - A++ setup if news candle sweeps liquidity
```

**News Sweep Setup (A++):**
```
Before News:          During News:         After News:

    ___                   ^                    ___
   |   |                 /|\               /| |   |
   |   |                / | \             / | |   |
   |   |               /  |  \           /  | |   |
   |___|              /   |   \         /   | |___|
                     v    |    v       v    |
                    SPIKE (>100 pips)    REBOUND

Entry: On rebound, OPPOSITE direction of spike
Confidence: 98% if > 100 pips sweep
```

---

### 10. Risk Management Check

```
DAILY LIMITS:

| Check | Limit | Action if Exceeded |
|-------|-------|-------------------|
| Trades today | 3 max | STOP trading |
| Daily loss | 2% max | STOP trading |
| Consecutive losses | 2 max | Wait next session |

RISK PER TRADE:

| Level | % | Account Restriction |
|-------|---|---------------------|
| Ultraconservative | 0.25% | Any |
| Conservative | 0.5% | Any |
| Normal (default) | 1.0% | Any |
| Moderate | 2.0% | Any |
| Aggressive | 10.0% | ONLY < $1000 balance |
```

---

## Quick Reference Card

```
+--------------------------------------------------+
|          BELIKETHEALGO ENTRY CHECKLIST           |
+--------------------------------------------------+
| 1. [ ] Killzone? (London 09-11 / NY 14-16)       |
| 2. [ ] Sweep? (PWH/PWL > PDH/PDL > Asia)         |
| 3. [ ] Bias aligned? (D1 direction)              |
| 4. [ ] POI nearby? (FVG/RejBlock/OB unmitigated) |
| 5. [ ] OB has inducement? (if using OB)          |
| 6. [ ] Pattern 1-3 complete? (wait candle close) |
| 7. [ ] DXY inverse? (SMT divergence)             |
| 8. [ ] R:R >= 1:2? (prefer 1:3)                  |
| 9. [ ] No news 30min? (or post-news window)      |
| 10.[ ] Daily risk OK? (<2% loss, <3 trades)      |
+--------------------------------------------------+
| ALL 10 CHECKED = EXECUTE                         |
| ANY MISSING = NO TRADE                           |
+--------------------------------------------------+
```

---

## Setup Grading Summary

| Grade | Requirements | Confidence | Action |
|-------|--------------|------------|--------|
| A++ | Sweep + HTF POI + Pattern 1-3 + DXY + News Spike | 95-98% | Execute immediately |
| A+ | Sweep + POI + Pattern 1-3 + DXY | 85-95% | Execute |
| A | Sweep + POI + Pattern 1-3 | 75-85% | Execute with caution |
| B | Sweep + BOS (no pattern) | 60-75% | Wait for better setup |
| C | No sweep | <60% | **NO TRADE** |

---

## Remember Benjamin's Words

> "Cuando no hay sweep, no hay trade"
> "El trading es 95% esperar"
> "Tu arma es el Break Even"
> "Consigue un 2-3% y pide el retiro"
