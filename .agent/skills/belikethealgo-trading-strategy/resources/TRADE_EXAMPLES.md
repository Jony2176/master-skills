# BeLikeTheAlgo - Trade Examples

> Real trade scenarios with ASCII diagrams showing Benjamin's strategy in action.

---

## Example 1: A+ Setup - PDL Sweep with Pattern 1-3

### Context
- **Date:** Monday, London Session
- **Time:** 09:45 Spain
- **Symbol:** EURUSD
- **HTF Bias:** D1 Bullish (higher highs, higher lows)

### Chart Analysis (M15)

```
                                              Current Price
                                                   |
    PDH: 1.0880  -----=-----=-----=-----=-----=----=----
                    |   |   |   |   |
                    |   |   |   |   |
                +---+   +---+   +---+
                |   |   |   |   |   |
                +---+   +---+   +---+
                          |       |       +---+
                          |       |       |   |
                          +---+   +---+   +---+
                                  |   |       |
                                  +---+       |
                                              v
    PDL: 1.0820  -----=-----=-----=-----=-----=---------
                                          |   |
                                          |   | <-- SWEEP!
                                          +---+    Wick below
                                              |    PDL, close
                                              |    above
                                          +---+
                                          |   | <-- Pattern 1-3
                                          +---+    forming
```

### Detailed Pattern 1-3 (M5)

```
                Candle 3 (Confirmation)
                     |
                +----+----+
                |  BULL   |  Body: 15 pips
                |    ^    |  Strong bullish
                |    |    |  displacement
                +----+----+
                     |
                +----+----+
                |   ---   |  Candle 2: 3 pip body
                +----+----+  Indecision/small
                     |
                +----+----+
                |    |    |
                |    |    |  Candle 1: 8 pip body
                |    |    |  Lower wick: 18 pips
                +----+----+  (Rejection)
                     |
                     |
                     v
    PDL ==========[SWEEP]========
                     ^
                     |
             Liquidity taken
```

### Trade Setup

| Parameter | Value | Calculation |
|-----------|-------|-------------|
| Entry | 1.0828 | Close of Candle 3 |
| Stop Loss | 1.0815 | Below sweep low + 2 pip buffer |
| Take Profit | 1.0867 | Structural (previous swing high M15) |
| Risk | 13 pips | 1.0828 - 1.0815 |
| Reward | 39 pips | 1.0867 - 1.0828 |
| R:R | 1:3 | 39/13 |
| Lot Size | 0.77 | $100 risk / (13 pips * $10) |

### Checklist Verification

```
[X] 1. Killzone: London 09:45 
[X] 2. Sweep: PDL swept 
[X] 3. Bias: D1 Bullish, sweep LONG_BIAS = aligned
[X] 4. POI: FVG forming on M5 
[X] 5. Inducement: N/A (using FVG, not OB)
[X] 6. Pattern: 1-3 complete, candle 3 closed 
[X] 7. DXY: DXY swept high, EURUSD swept low (SMT)
[X] 8. R:R: 1:3 >= 1:2 
[X] 9. News: No news next 30 min 
[X] 10. Risk: First trade today, 0% daily loss 

GRADE: A+
ACTION: EXECUTE
```

### Trade Management

```
Timeline:

09:45 - Entry at 1.0828 (0.77 lots)
         |
10:15 - Price at 1.0836 (+8 pips)
         Structure break confirmed
         --> MOVE TO BREAK EVEN
         |
10:45 - Price at 1.0854 (+26 pips)
         1:2 reached (26/13 = 2.0)
         --> CLOSE 50% (0.385 lots) at 1.0854
         |
11:15 - Price at 1.0867 (+39 pips)
         1:3 reached (39/13 = 3.0)
         --> CLOSE 30% (0.231 lots) at 1.0867
         |
11:30 - Price at 1.0875 (+47 pips)
         Runner continues
         |
12:00 - Price hits PDH 1.0880
         --> CLOSE RUNNER (0.154 lots) at 1.0880
         
TOTAL PROFIT: +$360 (on $10,000 account = 3.6%)
```

---

## Example 2: A++ Setup - News Sweep

### Context
- **Date:** Wednesday (NFP Day)
- **Time:** 14:35 Spain (5 min post-NFP)
- **Symbol:** EURUSD
- **News:** NFP released at 14:30

### News Candle Analysis (M1)

```
    Before NFP:            During NFP:           After NFP:
    
    +---+                      ^
    |   |                     /|\
    |   |                    / | \
    |   |                   /  |  \
    +---+                  /   |   \        +---+
                          v    |    v       |   |
                               |            +---+
                          SPIKE: 120 pips    |
                          (A++ if >100)      |
                                             v
                                         REBOUND
    
    Asia High: 1.0850  -----=-----=-----=-----=---
                               ^
                               |
                          SWEPT by spike
                               |
                               v
    Asia Low: 1.0780   -----=-----=-----=-----=---
```

### News Sweep Detection

```
NEWS CANDLE ANALYSIS:

Time: 14:30 (NFP release)
Open:  1.0820
High:  1.0875 <-- Swept Asia High (1.0850)
Low:   1.0795
Close: 1.0810

Range: 80 pips
Swept: Asia High
Rebound: Closed back below Asia High

SETUP GRADE: A++ (sweep > 50 pips + level swept + rebound)
CONFIDENCE: 98%
DIRECTION: SHORT_BIAS (swept high, closed back down)
```

### Trade Setup

| Parameter | Value | Calculation |
|-----------|-------|-------------|
| Entry | 1.0840 | Pullback to Asia High zone |
| Stop Loss | 1.0878 | Above news candle high + 3 pips |
| Take Profit | 1.0726 | 1:3 R:R target |
| Risk | 38 pips | 1.0878 - 1.0840 |
| Reward | 114 pips | 1.0840 - 1.0726 |
| R:R | 1:3 | 114/38 |

### Chart Visualization

```
                News Spike High
    1.0878  -------[SL]-------
                     |
    1.0875  -----=---+---=-----  <-- Wick high
                     |
    1.0850  ----Asia-High----  <-- SWEPT
                     |
    1.0840  ----[ENTRY]-----  <-- Pullback entry
                     |
                     |
                    \|/
                     v
    1.0780  ----Asia-Low-----
                     |
                     |
    1.0726  ------[TP]------  <-- 1:3 target
```

### Trade Outcome

```
14:35 - Entry SHORT at 1.0840
14:50 - Price at 1.0820 (+20 pips)
        News momentum continuing down
        --> MOVE TO BE
        
15:15 - Price at 1.0764 (+76 pips)
        1:2 reached
        --> CLOSE 50%
        
15:45 - Price at 1.0726 (+114 pips)
        1:3 reached - TP HIT
        --> CLOSE remaining 50%
        
RESULT: Full TP hit, +$380 profit
```

---

## Example 3: B Setup - Sweep without Pattern (NO TRADE)

### Context
- **Time:** 15:30 Spain, NY Session
- **Symbol:** EURUSD
- **HTF Bias:** D1 Bearish

### Analysis

```
                                      Current
    PDH: 1.0920  -----=-----=-----=----|----=---
                                       |
                +---+           +---+  |
                |   |           |   |  +---+
                +---+           +---+  |   | <-- Swept PDH
                      +---+            +---+
                      |   |                |
                      +---+                |
                                           |
    PDL: 1.0850  -----=-----=-----=-----=---+---

SWEEP: Yes, PDH swept (SHORT_BIAS)
PATTERN 1-3: NO - Missing clear rejection candle
BOS: Yes, broke structure down
```

### Checklist

```
[X] 1. Killzone: NY 15:30 
[X] 2. Sweep: PDH swept 
[X] 3. Bias: D1 Bearish, SHORT_BIAS = aligned 
[X] 4. POI: Small FVG on M5 
[ ] 5. Inducement: N/A
[ ] 6. Pattern: NO Pattern 1-3 <-- FAIL
[X] 7. DXY: Inverse confirmed 
[X] 8. R:R: Would be 1:2.5 
[X] 9. News: Clear 
[X] 10. Risk: OK 

GRADE: B (Sweep + BOS but no pattern)
ACTION: WAIT - Do not enter without pattern confirmation
```

### Why We Don't Trade

```
Benjamin's Rule: "Patron 1-3 es confirmacion"

Without the 3-candle confirmation pattern:
- No clear rejection (candle 1 missing long wick)
- No indecision (candle 2 not small enough)
- No displacement (candle 3 not strong enough)

Result: WAIT for proper pattern formation
        or skip this opportunity
```

---

## Example 4: Aggressive Mode - Counter-Trend with PWL Sweep

### Context
- **Mode:** Aggressive (--aggressive flag)
- **Time:** 10:15 Spain, London
- **Symbol:** EURUSD
- **HTF Bias:** D1 Bearish (BUT we're trading LONG)

### Why Counter-Trend is Allowed

```
AGGRESSIVE MODE RULES:

1. PWL/PWH sweep = HIGH PRIORITY LIQUIDITY
2. Counter-trend allowed IF:
   - Sweep is from weekly level (PWL/PWH)
   - Clear Pattern 1-3 on M5
   - Use reduced risk (0.5% instead of 1%)

In this case:
- D1 is BEARISH (normally we'd only SHORT)
- BUT PWL was swept (massive liquidity)
- Pattern 1-3 confirmed on M5
- This is a potential reversal setup
```

### Chart Analysis

```
    PWH: 1.0950  -----=-----=-----=-----=-----=---
                      |
                +-----+-----+
                |     |     |     D1 Lower Highs
                +-----+-----+     D1 Lower Lows
                            |     (BEARISH)
                      +-----+-----+
                      |     |     |
                      +-----+-----+
                                  |
    PWL: 1.0800  -----=-----=-----+----=-----=---
                                  |
                              +---+---+
                              |   |   | <-- SWEEP PWL
                              |   v   |    (weekly liquidity)
                              +---+---+
                                  |
                              [Pattern 1-3 forming]
```

### Trade Setup (Counter-Trend)

| Parameter | Value | Notes |
|-----------|-------|-------|
| Entry | 1.0812 | After Pattern 1-3 |
| Stop Loss | 1.0795 | Below sweep low |
| Take Profit | 1.0880 | 1:4 (aggressive mode) |
| Risk | 17 pips | |
| Reward | 68 pips | |
| R:R | 1:4 | Aggressive target |
| Risk % | 0.5% | REDUCED for counter-trend |

### Important Notes

```
COUNTER-TREND RULES:

1. ONLY take if sweep is PWH/PWL (weekly level)
2. MUST have Pattern 1-3 confirmation
3. REDUCE RISK to 0.5%
4. BE AGGRESSIVE with BE (move to BE at +5 pips)
5. Target 1:4 minimum (compensates for lower probability)
```

---

## Example 5: C Setup - No Sweep (ABSOLUTE NO TRADE)

### Context
- **Time:** 10:00 Spain, London
- **Symbol:** EURUSD

### Analysis

```
    PDH: 1.0900  -----=-----=-----=-----=-----=---
                      |           |
                +-----+     +-----+-----+
                |     |     |     |     |
                +-----+     +-----+-----+
                                        |
                                  +-----+-----+
                                  |     |     |
                                  +-----+-----+
                                              |
    PDL: 1.0850  -----=-----=-----=-----=-----+--
                                              |
                                         Current
                                         Price

NO SWEEP DETECTED:
- Price approaching PDL but hasn't swept it
- No wick below PDL
- No liquidity taken
```

### Checklist

```
[X] 1. Killzone: London 10:00 
[ ] 2. Sweep: NO SWEEP <-- CRITICAL FAIL
[ ] 3. Bias: N/A (no sweep to align)
[?] 4. POI: Some FVGs visible
[ ] 5. Inducement: N/A
[ ] 6. Pattern: No pattern forming
[?] 7. DXY: N/A
[?] 8. R:R: Can't calculate
[X] 9. News: Clear
[X] 10. Risk: OK

GRADE: C (No sweep)
ACTION: ABSOLUTE NO TRADE
```

### Benjamin's Rule

```
"CUANDO NO HAY SWEEP, NO HAY TRADE"

This is NON-NEGOTIABLE. Even if:
- Perfect killzone
- Clear bias
- Nice looking candles
- Good R:R potential

WITHOUT A SWEEP = NO TRADE

Wait for:
- Price to sweep PDL/PDH
- OR sweep Asia range
- OR sweep PWL/PWH
```

---

## Summary: Setup Grades

| Grade | Requirements | Confidence | Action |
|-------|--------------|------------|--------|
| **A++** | Sweep + HTF POI + Pattern + DXY + News Spike | 95-98% | Execute immediately |
| **A+** | Sweep + POI + Pattern + DXY | 85-95% | Execute |
| **A** | Sweep + POI + Pattern | 75-85% | Execute with caution |
| **B** | Sweep + BOS (no pattern) | 60-75% | **WAIT** for pattern |
| **C** | No sweep | <60% | **NO TRADE** |

---

## Key Takeaways

1. **Sweep is MANDATORY** - No exceptions (except aggressive continuation)
2. **Pattern 1-3 is confirmation** - Wait for candle 3 to CLOSE
3. **Break Even is your weapon** - Use it aggressively
4. **Partials secure profit** - 50% at 1:2, 30% at 1:3, 20% runner
5. **News = Opportunity** - Post-news sweeps are A++ setups
6. **Daily limits** - Max 3 trades, max 2% loss

> "El trading es 95% esperar" - The best trade is often the one you DON'T take.
