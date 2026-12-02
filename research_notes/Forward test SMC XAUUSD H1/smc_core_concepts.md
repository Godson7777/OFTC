# SMC / ICT Core Building Blocks: Codeable, No-Look-Ahead Definitions (XAUUSD H1 focus)

Source note: ICT's own course material (YouTube mentorships) was not directly retrievable. Most "ICT" definitions below come from secondary educators (LuxAlgo concept library, TradeZella, FXNX, TradingView education posts). The two most concrete, code-level sources are (a) the open-source **LuxAlgo "Smart Money Concepts" Pine script** (read through a public gist copy of the code) and (b) the **joshyattridge/smart-money-concepts** Python library (`smc.py`). Where a rule is the author's own engineering suggestion and not from a source, it sits under "Inferences".

Conventions used: bar `t` is the most recent **closed** candle. "Knowable at" means the first closed bar after which a live algorithm can state the fact without data from later bars.

---

## Q1. What is the most widely accepted precise definition of each concept, and where do sources disagree?

### Takeaway
Only a few concepts have mechanical definitions that most sources agree on: the swing pivot (fractal), the 3-candle FVG, close-based BOS/CHoCH, and the 50% equilibrium and 62–79% OTE bands. Order-block candle selection, displacement, MSS vs CHoCH, breaker vs mitigation block, inducement and the killzone edges are discretionary, and each implementation hard-codes its own choices. A backtest must pin one variant per concept and state it explicitly.

### Cited Findings

**1. Market structure: swing highs/lows (fractals), internal vs swing, HH/HL/LH/LL**
- LuxAlgo SMC: the **swing** structure length defaults to 50 (min 10) via `swings(length)`. The **internal** structure length is hard-coded to 5 (`[itop, ibtm] = swings(5)`) and is not a user input. — [LuxAlgo SMC code copy (gist)](https://gist.github.com/deeppanara/93863bafe965047b9ac36cb01e7c397f)
- LuxAlgo swing test: `os := high[len] > upper ? 0 : low[len] < lower ? 1 : os[1]`. The candidate bar `len` bars back is compared with the highest high / lowest low of the `len` bars after it. A pivot is therefore marked `len` bars back once those bars have printed. — [LuxAlgo SMC code copy](https://gist.github.com/deeppanara/93863bafe965047b9ac36cb01e7c397f)
- LuxAlgo labels new pivots HH or LH (highs) and HL or LL (lows) by comparing each one with the previous pivot of the same type. "Strong/Weak High" depends on trend state: `trend < 0 ? 'Strong High' : 'Weak High'`, and lows mirror this (`trend > 0 ? 'Strong Low' : 'Weak Low'`). Trend is set to -1 after a bearish break and +1 after a bullish break. — [LuxAlgo SMC code copy](https://gist.github.com/deeppanara/93863bafe965047b9ac36cb01e7c397f)
- LuxAlgo's description: internal structure is the faster structure inside larger swings and is drawn with dashed lines. Swing structure uses solid lines for the bigger breakouts and reversals. An optional "Confluence Filter" removes insignificant internal breaks. — [LuxAlgo library page](https://www.luxalgo.com/library/indicator/smart-money-concepts-smc/); [TradingView script page](https://www.tradingview.com/script/CnB3fSph-Smart-Money-Concepts-SMC-LuxAlgo/)
- LuxAlgo confluence filter (off by default): bullish `bull_concordant := high - max(close,open) > min(close, open - low)`, bearish is the reverse comparison. — [LuxAlgo SMC code copy](https://gist.github.com/deeppanara/93863bafe965047b9ac36cb01e7c397f)
- joshyattridge `swing_highs_lows(ohlc, swing_length=50)` doubles `swing_length` internally. A bar is a swing high if it equals `high.shift(-(swing_length//2)).rolling(swing_length).max()`, which uses future bars (`shift(-…)`). Consecutive same-type swings are collapsed so that highs and lows alternate: the higher of two highs and the lower of two lows is kept, and ties drop the later point. The first and last swings may be flipped to force alternation. — [joshyattridge smc.py](https://raw.githubusercontent.com/joshyattridge/smart-money-concepts/master/smartmoneyconcepts/smc.py)

**2. BOS vs CHoCH vs MSS; close vs wick; displacement**
- LuxAlgo: breaks are **close-based** (`ta.crossover(close, top_y)` for bullish, `ta.crossunder(close, btm_y)` for bearish). A break is labeled **CHoCH** if the prior trend was in the opposite direction and **BOS** otherwise. Each swing level can be broken only once (`top_cross` flag). — [LuxAlgo SMC code copy](https://gist.github.com/deeppanara/93863bafe965047b9ac36cb01e7c397f)
- joshyattridge `bos_choch(ohlc, swing_highs_lows, close_break=True)` classifies patterns of the last 4 alternating swings:
  - Bullish BOS: types [-1,1,-1,1] with levels `s1 < s3 < s2 < s4`. Bearish BOS is the mirror (`s1 > s3 > s2 > s4`).
  - Bullish CHoCH: `s4 > s2 > s1 > s3`. Bearish CHoCH: `s4 < s2 < s1 < s3`.
  - The signal is written on the earlier swing (`s2`, using its level). The break candle is the first bar from `i+2` onward whose close (or high/low when `close_break=False`) passes the level. Signals that are never broken are dropped.

  — [joshyattridge smc.py](https://raw.githubusercontent.com/joshyattridge/smart-money-concepts/master/smartmoneyconcepts/smc.py)
- Conceptual consensus: BOS is a break in the trend direction (continuation), and CHoCH is the first break against the trend (early reversal warning). — [LuxAlgo library page](https://www.luxalgo.com/library/indicator/smart-money-concepts-smc/); [TradingView CHoCH idea](https://vn.tradingview.com/chart/GBPUSD/F9sgtuVh-What-Is-a-Change-of-Character-CHoCH-and-How-Can-You-Trade-It)
- MSS (the ICT term) is usually described as a stricter CHoCH: a swing break made **with displacement**. Some educators use MSS and CHoCH interchangeably. — [TradingView MSS ideas](https://www.tradingview.com/ideas/marketstructureshift); [LuxAlgo Displacement](https://www.luxalgo.com/library/concept/displacement/)
- Displacement (LuxAlgo concept page) is a fast, one-sided run of large-bodied, small-wick candles. The page says "There is no fixed threshold" for body size and "No fixed count" for candles. One very large candle or 3–5 strong closes can qualify. An FVG is "strong supporting evidence rather than a strict requirement". A BOS/CHoCH is acted on only when the breaking leg shows displacement. — [LuxAlgo Displacement](https://www.luxalgo.com/library/concept/displacement/)
- Sweep vs break of a level: "a wick through followed by a close back inside is the signature of a sweep", while "repeated closes above the high suggest acceptance and breakout". — [LuxAlgo Buy-side liquidity](https://www.luxalgo.com/library/concept/buy-side-liquidity/)
- TradeZella's breaker-validity rule requires the **candle body to close through** the original order block, not only a wick through it. — [TradeZella key ICT concepts](https://www.tradezella.com/learning-items/key-ict-concepts)

**3. Order Block, mitigation, invalidation, refined OB, breaker, mitigation block**
- Generic definition: a bullish OB is the last bearish (down) candle before a strong up move, and a bearish OB is the last bullish (up) candle before a strong down move. — [TradeZella](https://www.tradezella.com/learning-items/key-ict-concepts); [LuxAlgo Displacement](https://www.luxalgo.com/library/concept/displacement/)
- Variant: a bullish OB is drawn from a down candle **at a confirmed swing low**, and a bearish OB from an up candle at a confirmed swing high. — [TradingView ICT Block script (via search)](https://www.tradingview.com/script/HBQwO2OD-ICT-Block-By-VIBE/)
- LuxAlgo algorithm: when structure breaks, a bullish OB is the bar with the **lowest low** between the broken swing and the break bar, and a bearish OB is the bar with the **highest high**. The candle's colour is not checked. "High-volatility" bars are skipped if `(high-low) >= 2 × threshold`, where threshold = ATR(200) by default or the cumulative mean range `ta.cum(high-low)/n`. — [LuxAlgo SMC code copy](https://gist.github.com/deeppanara/93863bafe965047b9ac36cb01e7c397f)
- LuxAlgo OB **mitigation (touch) is wick-based**: bullish when `low[1] > top and low <= top`, bearish when `high[1] < btm and high >= btm`. **Invalidation (removal) is close-based**: bullish when `close < btm`, bearish when `close > top`. — [LuxAlgo SMC code copy](https://gist.github.com/deeppanara/93863bafe965047b9ac36cb01e7c397f)
- joshyattridge `ob()`:
  - A bullish OB is created when `close[i]` exceeds the most recent unused swing high. The OB candle is the lowest-low candle between that swing and `i` (last occurrence on ties), or candle `i-1` by default. Each swing creates at most one OB.
  - "Mitigation" is when price trades **through** the far side: for a bullish OB, `low < bottom` (or `min(open,close) < bottom` with `close_mitigation=True`). The OB then becomes a **breaker**.
  - The breaker is cleared if price later trades back beyond the opposite side.
  - There is an index asymmetry: bullish OBs record `MitigatedIndex = i-1` and bearish ones record `i`.
  - The library uses "mitigated" to mean "broken", which differs from LuxAlgo, where it means "touched".

  — [joshyattridge smc.py](https://raw.githubusercontent.com/joshyattridge/smart-money-concepts/master/smartmoneyconcepts/smc.py)
- Breaker block: a failed OB that flips role after price breaks through it. Validity (TradeZella): (1) liquidity is cleared first, (2) price makes a higher high (bullish) or lower low (bearish), (3) the body closes through the OB, (4) the breaker is valid only on the first return. — [TradeZella](https://www.tradezella.com/learning-items/key-ict-concepts)
- Breaker vs mitigation block (FXNX):
  - A **breaker** requires a liquidity sweep of the prior extreme ("turtle soup") followed by an MSS.
  - A **mitigation block** forms after a failure swing (a lower high in the bearish case) and an MSS, and "never sweeps the prior structural extreme".
  - A **propulsion block** is a continuation OB that retraces into a parent OB's body or mean threshold.

  — [FXNX](https://fxnx.com/en/blog/breaker-block-vs-mitigation-block-vs-propulsion-block); the same distinction appears in a [TradingView breaker/mitigation post](https://cn.tradingview.com/chart/GBPCAD/3M3OxgVu-ICT-Breaker-Mitigation-Blocks-EXPLAINED)
- Mean Threshold (MT) is the 50% of the OB candle **body** (open to close, wicks ignored). Some sources treat a body close beyond the MT as invalidation, while others allow wicks through it. — [FXNX](https://fxnx.com/en/blog/breaker-block-vs-mitigation-block-vs-propulsion-block)
- "Unmitigated" OB: one price has not yet traded back into. OBs are typically used only on the **first** return. — [TradeZella](https://www.tradezella.com/learning-items/key-ict-concepts)
- "Refined OB": I found no sourced, precise definition. See Gaps.

**4. FVG, iFVG, BPR, Consequent Encroachment**
- FVG is a 3-candle pattern in which the wicks of candle 1 and candle 3 do not overlap. Bullish: `high[c1] < low[c3]`, with the zone from `high[c1]` to `low[c3]`. Bearish: `low[c1] > high[c3]`. Related terms: a **Volume Imbalance** is a body-to-body gap where wicks may overlap, and a **Gap** has no overlap of bodies or wicks. — [TradeZella](https://www.tradezella.com/learning-items/key-ict-concepts)
- joshyattridge `fvg()` uses the same wick rule and also requires candle 2 to be bullish (for a bullish FVG) or bearish. The FVG is stored on the **middle candle**, using `shift(-1)`, which is look-ahead. With `join_consecutive=True`, adjacent same-direction gaps are merged. Mitigation is searched from `i+2`: a bullish FVG is mitigated when `low <= top`, a bearish one when `high >= bottom`. — [joshyattridge smc.py](https://raw.githubusercontent.com/joshyattridge/smart-money-concepts/master/smartmoneyconcepts/smc.py)
- LuxAlgo FVG with "Auto Threshold" (on by default): `threshold = ta.cum(|delta_per|)/n * 2`, where `delta_per = (close[1]-open[1])/open[1]*100`, the percent body of the middle candle. Bullish requires `low > high[2]` and `delta_per > threshold`, so the middle candle's body % must exceed twice its historical average. Bearish is the mirror. — [LuxAlgo SMC code copy](https://gist.github.com/deeppanara/93863bafe965047b9ac36cb01e7c397f)
- **Consequent Encroachment (CE)** is the 50% midpoint of the FVG (or of a wick). — [TradeZella](https://www.tradezella.com/learning-items/key-ict-concepts); [FXNX](https://fxnx.com/en/blog/breaker-block-vs-mitigation-block-vs-propulsion-block)
- **Inversion FVG (iFVG)**: an FVG that price **closes through with a candle body**, after which it flips polarity. A broken bearish FVG becomes bullish support, and a broken bullish FVG becomes bearish resistance. Stricter indicators also require a new opposing gap within N bars and use the overlap of the two gaps as the zone. — [TradingView iFVG ideas](https://www.tradingview.com/ideas/invertedfvg); [Zeiierman iFVG script](https://in.tradingview.com/script/WXQ2HbrS-Inversion-Fair-Value-Gaps-iFVG-Zeiierman/); [TradeZella](https://www.tradezella.com/learning-items/key-ict-concepts)
- **Balanced Price Range (BPR)**: the overlap of two opposing FVGs (a bullish one and a bearish one). — [TradingView iFVG/BPR ideas (via search)](https://www.tradingview.com/ideas/ifvg)

**5. Liquidity: BSL/SSL, EQH/EQL, sweep, stop hunt, inducement**
- **BSL** is resting buy orders above visible highs (short sellers' stops and breakout buy-stops). **SSL** is the counterpart below lows. Any such concentration of orders is a "liquidity pool". — [LuxAlgo BSL](https://www.luxalgo.com/library/concept/buy-side-liquidity/)
- LuxAlgo **EQH/EQL**: pivots from `ta.pivothigh(eq_len, eq_len)` with `eq_len = 3` by default. Two consecutive pivot highs count as equal if `max < min + ATR(200) × eq_threshold`, with `eq_threshold = 0.1` by default (range 0–0.5). — [LuxAlgo SMC code copy](https://gist.github.com/deeppanara/93863bafe965047b9ac36cb01e7c397f)
- joshyattridge `liquidity(range_percent=0.01)`:
  - The tolerance is `(max(high) − min(low)) of the WHOLE dataset × 1%`. This global range is look-ahead and non-stationary.
  - Swing highs within ±tolerance are grouped, and a group needs 2 or more swings. "Swept" is the first later bar with `high >= group high`. `Swept=0` means not swept, which is ambiguous with index 0.

  — [joshyattridge smc.py](https://raw.githubusercontent.com/joshyattridge/smart-money-concepts/master/smartmoneyconcepts/smc.py)
- **Sweep / stop hunt**: a wick through a pool followed by a **close back inside**. Repeated closes beyond the level mean acceptance, i.e. a breakout. "Stop hunt" is the older, looser term. — [LuxAlgo BSL](https://www.luxalgo.com/library/concept/buy-side-liquidity/); [LuxAlgo Inducement](https://www.luxalgo.com/library/concept/inducement/)
- **Inducement (IDM)**: the strict definition is the most recent internal pullback high or low inside the impulse leg, in front of a POI. Under strict models a POI (OB or FVG) is "not ready" until the IDM has been swept. The looser usage covers any minor sweep that traps traders before a reversal. LuxAlgo says this filter "is a convention, not a universal rule" and that IDM labels are easiest to assign in hindsight. — [LuxAlgo Inducement](https://www.luxalgo.com/library/concept/inducement/)

**6. Premium/Discount, Equilibrium, Dealing range, OTE**
- Dealing range: from the swing low to the swing high of the current leg. The 50% level is **equilibrium**, above it is **premium**, and below it is **discount**. Longs are preferred in discount and shorts in premium. — [LuxAlgo OTE](https://www.luxalgo.com/library/concept/optimal-trade-entry/); [TradingView ICT Premium Discount](https://id.tradingview.com/script/ZgQJXdEw-ICT-Premium-Discount/)
- LuxAlgo SMC draws **narrow edge zones**, not halves. Premium is from `top` down to `0.95·top + 0.05·bottom`. Equilibrium is `0.525·top + 0.475·bottom` to `0.525·bottom + 0.475·top`. Discount is from `0.95·bottom + 0.05·top` to `bottom`. Here top and bottom are trailing swing extremes. — [LuxAlgo SMC code copy](https://gist.github.com/deeppanara/93863bafe965047b9ac36cb01e7c397f)
- **OTE** is the 62%–79% retracement of the impulse leg, with 70.5% as the "sweet spot". 70.5% is simply the midpoint, and no evidence of a statistical edge was found. Classical fib tools show 61.8% and 78.6%. For longs, the fib is drawn from swing low to swing high. Being in OTE or discount does not validate a trade without structure. — [LuxAlgo OTE](https://www.luxalgo.com/library/concept/optimal-trade-entry/); [Audacity Capital OTE](https://audacity.capital/trading-guides/optimal-trade-entry/); [FXNX ICT Fib](https://fxnx.com/en/blog/ict-fibonacci-ote-golden-entry-deconstructed)
- joshyattridge `retracements()` gives the % retracement from the last swing top or bottom and the deepest retracement so far. Arrays are shifted by one row, but the swing inputs still contain look-ahead. — [joshyattridge smc.py](https://raw.githubusercontent.com/joshyattridge/smart-money-concepts/master/smartmoneyconcepts/smc.py)

**7. Killzones / sessions**
- LuxAlgo killzones (**New York local time**, America/New_York):
  - Asian: 20:00–00:00. The page's own intro gives about 20:00–22:00 instead.
  - London open: 02:00–05:00.
  - NY AM: 07:00–10:00 (index futures: 08:30–11:00).
  - London close: 10:00–12:00.
  - NY PM: 13:30–16:00.
  - Silver Bullet windows: 03:00–04:00, 10:00–11:00 and 14:00–15:00 NY.

  Boundaries "differ by 30 to 90 minutes across ICT sources and platforms". LuxAlgo recommends anchoring to NY time so the windows track US DST. — [LuxAlgo Killzones](https://www.luxalgo.com/library/concept/killzones/)
- Other sources give the Asian killzone as 20:00–22:00 EST (00:00–02:00 GMT). London 02:00–05:00 NY is consistent across sources. — [LiteFinance ICT killzones](https://www.litefinance.org/blog/for-beginners/trading-strategies/ict-killzones/); [TradingView killzone guide](https://www.tradingview.com/chart/GBPUSD/DwTiizkL-Master-Forex-Trading-with-ICT-Kill-Zones-2024-Guide)
- joshyattridge `sessions()` uses fixed **UTC** windows, both ends inclusive, with no DST handling:

  | Window | UTC |
  |---|---|
  | Sydney | 21:00–06:00 |
  | Tokyo | 00:00–09:00 |
  | London | 07:00–16:00 |
  | New York | 13:00–22:00 |
  | Asian kill zone | 00:00–04:00 |
  | London open kill zone | 06:00–09:00 |
  | New York kill zone | 11:00–14:00 |
  | London close kill zone | 14:00–16:00 (key is lowercase) |

  The timezone argument is converted by replacing "UTC" with "Etc/GMT", and POSIX `Etc/GMT+3` means UTC−3, so the sign may be inverted. — [joshyattridge smc.py](https://raw.githubusercontent.com/joshyattridge/smart-money-concepts/master/smartmoneyconcepts/smc.py)
- joshyattridge `previous_high_low(time_frame="1D")` returns the high and low of the last **completed** period plus a "broken" flag computed from a running max/min. It has **no look-ahead**. — [joshyattridge smc.py](https://raw.githubusercontent.com/joshyattridge/smart-money-concepts/master/smartmoneyconcepts/smc.py)

### Inferences
- **Recommended pinned definitions for a XAUUSD H1 backtest.** These are my engineering choices. The parameters are suggestions to test, not sourced optima.

  | Concept | Pinned definition |
  |---|---|
  | Swing / fractal | Bar `p` is a swing high if `high[p] > max(high[p-L..p-1])` and `high[p] >= max(high[p+1..p+R])` (strict on one side to break ties). Use L=R=5 for internal (as in LuxAlgo) and 10–20 for swing on H1. LuxAlgo's default of 50 on H1 is about 2 trading days per side, which is very slow. |
  | BOS / CHoCH | **Close** beyond the last confirmed unbroken swing level. CHoCH if the trend state was opposite, BOS otherwise. Each level is broken once (the LuxAlgo model). |
  | MSS | CHoCH where the break leg has displacement. Displacement = break candle body ≥ k×ATR(14), with k about 1.0–1.5, **or** an FVG created inside the break leg. The k value is my own choice, because LuxAlgo states no threshold exists. |
  | Order block | Last opposite-colour candle before the displacement leg that caused the BOS/MSS, i.e. the lowest-low candle in [swing, break] for bullish (as in LuxAlgo). Zone = full candle range or body (choose one). Valid on the first touch only. Invalid on a close beyond the far edge. |
  | FVG | Wick rule on 3 bars. Minimum size ≥ x×ATR (or the LuxAlgo auto threshold) to filter noise. Use CE (50%) and edge entries as variants. |
  | Equal highs/lows | Two confirmed pivots within 0.1×ATR(200), as in LuxAlgo. This is preferred over joshyattridge's global-range %, which leaks future range. |
  | Sweep | `high[t] > pool level` and `close[t] < pool level` on the same bar. A body close beyond the level is a break instead. |
- **Where the two libraries diverge most:**
  - "Mitigation" means *touched* in LuxAlgo but *broken through* in joshyattridge.
  - The OB candle is "lowest low in range" (LuxAlgo, with ATR filter) vs "lowest low in range, default i−1" (joshyattridge, no filter). Neither requires an opposite-colour candle, unlike the textbook "last down candle" definition.
  - joshyattridge BOS/CHoCH uses a 4-swing level pattern, while LuxAlgo uses trend-state flipping. They will label different events.

### Gaps
- No primary ICT transcript was retrieved. The ICT-attributed definitions (mitigation block, MSS, killzone edges) rest on secondary educators.
- "Refined OB" (narrowing an H1 OB using an LTF OB inside it, or using only the body / the last candle of a multi-candle block) has no precise sourced definition in my results.
- I did not find reliable published statistics on the hit rates of OBs, FVGs or OTE for XAUUSD.

---

## Q2. At what candle does each concept become confirmable in real time, and what creates repainting/hindsight bias?

### Takeaway
Swing pivots are the root of nearly all SMC look-ahead. A pivot with R right-hand bars is only knowable R bars after the extreme, and every derived object (HH/LL labels, BOS/CHoCH levels, OBs, EQH/EQL, dealing range, OTE) inherits that delay. Both reference implementations write events at the earlier, historical bar. LuxAlgo plots the pivot `len` bars back. joshyattridge stores swings, FVGs and BOS/CHoCH on earlier indices using `shift(-n)`. A naive backtest on their outputs therefore leaks future data unless each signal is re-timestamped to its confirmation bar.

### Cited Findings
- joshyattridge swings use `high.shift(-(swing_length//2)).rolling(swing_length).max()` (doubled length), so a swing at bar p is only valid once about `swing_length` future bars exist. The alternation cleanup also edits earlier swings retroactively, based on later ones. — [joshyattridge smc.py](https://raw.githubusercontent.com/joshyattridge/smart-money-concepts/master/smartmoneyconcepts/smc.py)
- joshyattridge FVG is stored at the middle candle (index i), but it needs `low[i+1]`, so it is knowable at the close of i+1. — [joshyattridge smc.py](https://raw.githubusercontent.com/joshyattridge/smart-money-concepts/master/smartmoneyconcepts/smc.py)
- joshyattridge BOS/CHoCH is stored at swing `s2`'s index, while the actual break is at `BrokenIndex`. Earlier signals are also deleted when a later break occurs, so the history of signals is revised after the fact. — [joshyattridge smc.py](https://raw.githubusercontent.com/joshyattridge/smart-money-concepts/master/smartmoneyconcepts/smc.py)
- joshyattridge OBs are created at the break candle `i`, but they reference swing points that are only confirmed later. The liquidity tolerance uses the whole-dataset high/low range. — [joshyattridge smc.py](https://raw.githubusercontent.com/joshyattridge/smart-money-concepts/master/smartmoneyconcepts/smc.py)
- joshyattridge `previous_high_low` has no look-ahead, and `sessions` has none either. — [joshyattridge smc.py](https://raw.githubusercontent.com/joshyattridge/smart-money-concepts/master/smartmoneyconcepts/smc.py)
- LuxAlgo pivots are evaluated `len` bars late (`high[len] > upper`). Breaks use `ta.crossover(close, level)`, which is known at the bar's close. EQH/EQL use `ta.pivothigh(3,3)` and are known 3 bars after the pivot. — [LuxAlgo SMC code copy](https://gist.github.com/deeppanara/93863bafe965047b9ac36cb01e7c397f)
- LuxAlgo has a "Historical" mode (default) and a "Present" mode. Its MTF FVG/levels option uses a higher timeframe. — [LuxAlgo library page](https://www.luxalgo.com/library/indicator/smart-money-concepts-smc/)
- Displacement is judged relative to recent bars, so it can only be judged after the candles close. An FVG is confirmed at the third candle's close. — [LuxAlgo Displacement](https://www.luxalgo.com/library/concept/displacement/) (this point is an inference drawn from the page's relative definition)
- Inducement and SMC labels are "easiest to assign in hindsight". A move above an old high "is indistinguishable from a grab at the touch", so one must wait for resolution, i.e. a close back inside or acceptance. — [LuxAlgo Inducement](https://www.luxalgo.com/library/concept/inducement/); [LuxAlgo BSL](https://www.luxalgo.com/library/concept/buy-side-liquidity/)

### Inferences
**Knowability table** (bar indices; t = the bar that has just closed):

| Concept | Knowable at close of | Repaint / hindsight source |
|---|---|---|
| Swing high at p (L left, R right) | p+R | Plotted at p; joshyattridge alternation cleanup revises earlier swings |
| HH/HL/LH/LL label | p+R of the new pivot | Same as swings |
| BOS/CHoCH (close-based) | Break bar b (close beyond level) | The level must have been confirmed (p+R ≤ b−1). Wick-based breaks can only be known intrabar. On H1 bars, use the high/low to detect a touch but only *act* after the close. |
| MSS (with displacement) | End of the displacement leg; with FVG, the 3rd candle's close | Deciding the "start" of the leg after the fact |
| Order block | Break/MSS bar b (OB candle chosen in [p, b]) | Charts show the box from the OB candle backwards; the trade is only possible after b |
| OB mitigation (touch) | Intrabar on the touch bar; a limit order fills when `low <= top` | On H1 OHLC, use conservative fill assumptions for SL and TP hit in the same bar |
| OB invalidation / breaker | Close beyond the far edge (close-based) | joshyattridge uses wick-based breaks by default |
| FVG on bars (c1,c2,c3) | c3 close | joshyattridge stores it at c2 |
| iFVG | Body close through the FVG | Some scripts also wait N bars for an opposing gap |
| BPR | Close of the second (opposing) FVG's c3 | — |
| EQH/EQL | 2nd pivot confirmed (p2+R) | Global-range tolerance (joshyattridge) |
| Sweep | Close of the sweep bar (close back inside) | Intrabar you cannot tell a sweep from a break |
| Dealing range / premium-discount / OTE | When both anchor swings are confirmed | The leg's extreme keeps updating while the leg runs, so the "fib" redraws until the opposite pivot confirms |
| Killzone / session | Clock (deterministic) | DST and broker server-time offsets |
| Previous day high/low | Day close | None |

- The practical rule for an event-driven backtest: compute every signal using only `bars[:t+1]`, and timestamp each object at its confirmation bar, not its anchor bar. Then test that results do not change when future bars are appended (the "truncation invariance" test).
- XAUUSD H1 specifics:
  - With R=5, structure is confirmed 5 hours late; with R=50 (the LuxAlgo default), it is about 2 trading days late. This late confirmation is a key reason SMC charts look far better in hindsight than in live trading.
  - Gold's Sunday open/Friday close and the daily maintenance break (~1 hour around 17:00 NY) create H1 gaps that can generate spurious "FVGs". Consider excluding FVGs that span a session gap.

### Gaps
- I did not retrieve the latest version of LuxAlgo's code, so defaults may have changed since the gist copy was made.
- No source quantified how much the swing-length confirmation lag degrades live SMC performance on gold.

---

## Q3. What are standard SL placement and TP targeting conventions for each?

### Takeaway
The conventions are consistent and mostly mechanical:
- **Stop:** beyond the structure that would invalidate the idea. That is the OB's far edge, the sweep wick, or the swing that created the MSS, plus a buffer.
- **Entry:** on a retracement to the OB/FVG edge, the MT/CE (50%), or OTE (62–79%).
- **Targets:** opposing liquidity, first internal and then external. A partial is often taken at about 1.5–2R, with runners to 3–5R.

### Cited Findings
- **Breaker (bearish):** stop 2–3 pips above the sweep high's extreme wick. Entry is a limit at the breaker's Mean Threshold (50% of the body), or at CE when it overlaps an FVG ("Unicorn" = breaker + FVG confluence). — [FXNX](https://fxnx.com/en/blog/breaker-block-vs-mitigation-block-vs-propulsion-block)
- **Propulsion (bullish):** stop 1–2 pips below the **parent** OB's low. A body close beyond the MT on the block's timeframe invalidates the setup, while wick probes are acceptable. — [FXNX](https://fxnx.com/en/blog/breaker-block-vs-mitigation-block-vs-propulsion-block)
- **Target ladder (FXNX):**
  - TP1 is the first opposing internal swing or liquidity pool, typically 1.5–2R, where 50% of the position is closed.
  - Move the stop to breakeven only after a new structure break in the trade direction.
  - TP2 is external HTF liquidity at 1:3–1:5. — [FXNX](https://fxnx.com/en/blog/breaker-block-vs-mitigation-block-vs-propulsion-block)
- **Liquidity trades:**
  - The target is the nearest untouched pool in the trade direction.
  - Stops go *beyond* the pool, not inside it. After a failed run (sweep), the stop goes beyond the sweep high.
  - Entries are staged on the retracement (OB, FVG or OTE) after the sweep → displacement → FVG sequence, not at the extreme. — [LuxAlgo BSL](https://www.luxalgo.com/library/concept/buy-side-liquidity/)
- **Inducement:** place stops beyond the inducement pocket, or wait until the IDM has been taken before entering. — [LuxAlgo Inducement](https://www.luxalgo.com/library/concept/inducement/)
- **OTE:** enter in the 62–79% band, with the stop beyond the 100% swing origin. Discount is for longs and premium for shorts, and structure must agree. — [LuxAlgo OTE](https://www.luxalgo.com/library/concept/optimal-trade-entry/); [Audacity Capital OTE](https://audacity.capital/trading-guides/optimal-trade-entry/)
- **Order blocks** are traded on the first return only. An OB that has been traded into is "mitigated". — [TradeZella](https://www.tradezella.com/learning-items/key-ict-concepts)
- **Timing:** sweeps and runs concentrate in the London and NY killzones. — [LuxAlgo BSL](https://www.luxalgo.com/library/concept/buy-side-liquidity/); [LuxAlgo Inducement](https://www.luxalgo.com/library/concept/inducement/)

### Inferences
**Codeable SL/TP defaults per setup** (my synthesis; tune on data):

| Setup | Entry | Stop | Targets |
|---|---|---|---|
| OB long | Limit at OB top (aggressive) or MT/50% (conservative) | OB low − buffer | TP1 = nearest internal swing high or EQH pool; TP2 = external swing high or previous day/week high |
| FVG long | Limit at FVG top or CE | Below FVG bottom, or below candle 1 low | Same as OB long |
| Breaker | Limit at MT | Beyond the sweep extreme + buffer | Same ladder as above |
| OTE | 62% / 70.5% / 79% ladder | Beyond the 100% swing origin | -27% / -62% fib extensions, or opposing liquidity |

- **Buffers for XAUUSD H1.** The "pips" from FX sources do not translate directly to gold. A volatility-scaled buffer is more robust: SL buffer ≈ 0.1–0.25×ATR(14, H1), plus spread. Gold H1 ATR is typically a few dollars to over $10 depending on the regime, and it has been large in 2025–2026. This is unsourced in my results and should be verified from data.
- **Same-bar SL/TP ambiguity on H1 OHLC.** Assume SL first, or use M1/M5 data to resolve the order.
- **Session filter for gold.** The London (02:00–05:00 NY) and NY AM (07:00–10:00 NY) killzones overlap with COMEX gold activity, which starts 08:20 NY. That COMEX time is from my background knowledge, not a source retrieved here.
- **UTC conversion.** Killzones should be computed in America/New_York and converted to UTC (UTC−5 in winter, UTC−4 during US DST), not hard-coded in UTC like joshyattridge's table. For example, London killzone 02:00–05:00 NY = 07:00–10:00 UTC in winter and 06:00–09:00 UTC in summer. joshyattridge's "London open kill zone 06:00–09:00 UTC" matches only the summer offset.

### Gaps
- I found no rigorous, sourced study of SL/TP conventions or expectancy for SMC setups on XAUUSD. All R:R figures are educator claims.
- I found no sourced SL buffer convention specific to gold (in $ or ATR terms).
- The ICT-original stop rules (e.g. "stop beyond the OB's 50%" vs "beyond the full OB") vary by mentorship year and could not be confirmed from primary material.
