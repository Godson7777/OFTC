# SMC / ICT Entry Models — Rule-Based Catalogue for XAUUSD H1

Source-quality note (applies to every section): no primary, written ICT rulebook was found. ICT teaches by video (2016–2017 mentorship, 2022 YouTube mentorship), and every written definition found is secondary: TradingView scripts and ideas, LuxAlgo's concept library, broker and education blogs, and MQL5 posts. Sources often disagree on details. Where they do, these notes say so. Rules marked "Coding spec" under Inferences are my own operationalisations of the cited material, not quotes.

Shared primitives that all models use (defined once):
- **FVG**: a three-candle imbalance between the wicks of candle 1 and candle 3. Bullish: low[c3] > high[c1]. — [TrendDiva/TradingView Unicorn guide](https://www.tradingview.com/chart/XAUUSD/zb6bDQzM-The-Unicorn-Model-Guide-to-ICT-s-Best-Standalone-setup); [TradeZella IFVG model](https://www.tradezella.com/strategies/ifvg-trading-model)
- **Consequent Encroachment (CE)** = the FVG's 50% midpoint. Entries can be at the proximal edge, at CE, or at the distal edge. — [QuantumAlgo 2022 guide](https://www.quantum-algo.com/blog/guides/ict-2022-model-complete-guide/); [TradingView ICT 2022 Model script](https://vn.tradingview.com/script/YejmvDrr/)
- **Displacement**: "a strong, one-directional move of large-bodied candles that leaves an inefficiency behind. Weak, overlapping candles do not qualify." No numeric threshold is given. — [QuantumAlgo](https://www.quantum-algo.com/blog/guides/ict-2022-model-complete-guide/)
- **Liquidity sweep**: price wicks past a swing high or low and rejects. "A close beyond it usually invalidates the setup." — [QuantumAlgo](https://www.quantum-algo.com/blog/guides/ict-2022-model-complete-guide/)
- **Order block (OB)**: the last opposite-colour candle before a strong move. Bullish OB = the last down-close candle before a rally. — [MQL5 SMC guide / TradingView OB education (search summary)](https://www.mql5.com/en/blogs/post/772364); [TradingView orderblocks education](https://www.tradingview.com/education/orderblocks)
- **Premium/discount**: a dealing range is split at 50%. Longs belong in discount (below 50%), shorts in premium. — [LuxAlgo OTE](https://www.luxalgo.com/library/concept/optimal-trade-entry.md); [Audacity OTE guide](https://audacity.capital/trading-guides/optimal-trade-entry/)
- **Killzones (New York time)**: London 02:00–05:00, NY AM 07:00–10:00, London Close 10:00–12:00, NY PM 13:30–16:00. — [QuantumAlgo](https://www.quantum-algo.com/blog/guides/ict-2022-model-complete-guide/)
- **Midnight open**: 00:00 New York time, the "True Open" and reference line for the day. — [FXNX XAUUSD AMD article](https://fxnx.com/en/blog/ict-amd-strategy-using-midnight-filter-trade-xauusd); [LuxAlgo Judas Swing](https://www.luxalgo.com/library/concept/judas-swing.md)

## Q1. What exact sequence of events defines each model, and in what order must they be confirmed?

### Takeaway
The models share one skeleton: [HTF bias / draw on liquidity] → [liquidity event: a sweep, or a failure to sweep] → [displacement that breaks structure (MSS/CHoCH/BOS) and leaves a PD array] → [retracement into that PD array (FVG / OB / breaker / iFVG / OTE)] → entry. The models differ mainly in (a) which PD array is the entry zone, (b) whether a sweep is required, and (c) time-window filters. Each step can be coded causally: confirm a swing only after its right-hand bars close, and confirm an FVG only after candle 3 closes.

### Cited Findings

**M1 — ICT 2022 Model / liquidity sweep + MSS reversal ("One Setup For Life"; close to the Market Maker Buy/Sell Model at small scale)**
- Sequence: Liquidity Raid → Market Structure Shift → Qualified Displacement → FVG → Retracement → Entry. — [TradingView ICT 2022 Model script](https://vn.tradingview.com/script/YejmvDrr/)
- Bullish version: sweep sell-side below a low, displace up, MSS up, enter the FVG, target buy-side liquidity above. — [QuantumAlgo](https://www.quantum-algo.com/blog/guides/ict-2022-model-complete-guide/)
- MSS = "after the sweep, price breaks the most recent opposing short-term structure point with intent." — [QuantumAlgo](https://www.quantum-algo.com/blog/guides/ict-2022-model-complete-guide/)
- Entry: a limit order in the displacement FVG at the proximal edge, CE (50%) or the distal edge (aggressive: better price, lower fill rate). — [QuantumAlgo](https://www.quantum-algo.com/blog/guides/ict-2022-model-complete-guide/); [TradingView ICT 2022 Model](https://vn.tradingview.com/script/YejmvDrr/)
- Context: works best with the HTF draw on liquidity. Avoid bullish setups in a clear HTF downtrend. Setups outside the killzones are lower probability. — [QuantumAlgo](https://www.quantum-algo.com/blog/guides/ict-2022-model-complete-guide/)

**M2 — BOS continuation + Order Block retest (classic SMC)**
- Sequence: a BOS or CHoCH confirms the move, then "wait for the price to return to the zone. Do not chase the move." — [search summary of SMC entry-model guides, e.g. entri.app](https://entri.app/explore/stock-market/smc-entry-models/)
- OB validity checklist: strong displacement afterwards, a break of key structure, a prior liquidity sweep, an FVG nearby, and HTF confluence. — [MQL5 SMC guide](https://www.mql5.com/en/blogs/post/772364); [TradingView orderblocks education](https://www.tradingview.com/education/orderblocks)
- Some coded implementations only create an OB "if accompanied by a Fair Value Gap." — [TradingView ICT Auto-Validated SMC script](https://id.tradingview.com/script/TMihShBr-ICT-Auto-Validated-SMC)
- Zone refinement (full candle, body only, or wick only) varies by trader and is discretionary. — [MQL5 SMC article](https://www.mql5.com/en/articles/16340)

**M3 — FVG retracement (trend continuation)**
- After a displacement leg that forms an FVG in the trend direction, wait for price to retrace into the gap. Enter at the proximal edge, CE or the distal edge. — [QuantumAlgo](https://www.quantum-algo.com/blog/guides/ict-2022-model-complete-guide/)
- A single clean FVG in the leg is preferred: "Multiple FVGs in the same leg reduce accuracy." — [TradeZella](https://www.tradezella.com/strategies/ifvg-trading-model)

**M4 — OTE (Optimal Trade Entry)**
- Zone: the 62%–79% retracement of an impulse leg, with 70.5% as the "sweet spot." Classic fib tools show 61.8/78.6, and the difference is negligible. Some ICT notes use 62–70.5. — [LuxAlgo OTE](https://www.luxalgo.com/library/concept/optimal-trade-entry.md); [Audacity OTE](https://audacity.capital/trading-guides/optimal-trade-entry/); [FXNX fib settings](https://fxnx.com/en/blog/ict-fibonacci-settings-ote-levels-pro-traders-use); [Scribd ICT notes](https://www.scribd.com/document/739283923/Inner-Circle-Trader-Notes)
- Draw the fib from swing low to swing high for longs, and from high to low for shorts. A long OTE must sit in discount (below the 50% of the dealing range). — [Audacity OTE](https://audacity.capital/trading-guides/optimal-trade-entry/)
- OTE is not a standalone signal. "The best OTE is the one that sits on the path to a clear liquidity target." It is usually combined with an OB or FVG and with structure confirmation. — [FXNX OTE time-price](https://fxnx.com/en/blog/ict-optimal-trade-entry-mastering-time-price-matrix)
- Coded example: an Asian-range indicator's NY continuation trade enters on an OTE retracement of the London impulse at 0.5, 0.618, 0.705 or 0.79, with the stop beyond 0.79 or 1.0. — [TradingView Asian Range Liquidity Sweep script](https://in.tradingview.com/script/1ZcOyqs5-Asian-Range-Liquidity-Sweep-Kill-Zone-Reversal/)

**M5 — Breaker block**
- Bullish sequence: (1) swing low, rally to a swing high, then a sell-off through the swing low that sweeps its stops. (2) Price reverses and drives back up through the swing high with displacement, which is a BOS. (3) The breaker is the down-close candle(s) inside the failed down-leg, measured high to low. Entry is on the retest from above, not on the break. "A clean trade back through the whole zone invalidates the idea." — [LuxAlgo Breaker Block](https://www.luxalgo.com/library/concept/breaker-block.md)
- In strict ICT the liquidity run is required. Without it, the pattern is a mitigation block. — [LuxAlgo Breaker Block](https://www.luxalgo.com/library/concept/breaker-block.md)

**M6 — Mitigation block**
- Bearish sequence: (1) a reference swing high. (2) The next swing fails to exceed it (a lower high, no sweep). (3) Price breaks structure beyond the opposite swing, ideally with displacement. The zone is the last up-close candle(s) that launched the failed swing. Enter on a retracement into the zone after rejection. Invalidation is acceptance through the far side. The first return is weighted more than later visits. — [LuxAlgo Mitigation Block](https://www.luxalgo.com/library/concept/mitigation-block.md)
- "Sweep means breaker, failure means mitigation block." — [LuxAlgo Mitigation Block](https://www.luxalgo.com/library/concept/mitigation-block.md); same distinction in the [TradingView "Breaker/Mitigation Blocks Explained" idea](https://www.tradingview.com/ideas/mitigation) and [FXNX](https://fxnx.com/en/blog/ict-mitigation-vs-breaker-block-entry-rules)

**M7 — Inversion FVG (iFVG)**
- Sequence (TradeZella IFVG model): HTF bias (1H/4H) and draw on liquidity → sweep of an obvious internal high or low → a clean FVG forms in the sweep move → price closes back through that FVG from the opposite side with displacement (the inversion) → enter on a return to the iFVG with a limit order, or at market on the close through it. Use the same timeframe for entry as for the inversion. — [TradeZella](https://www.tradezella.com/strategies/ifvg-trading-model)
- Definition conflict: some sources require a candle body close through the gap, others only that price "breaks through." — [TradingView IFVG ideas / scripts (search summary)](https://www.tradingview.com/ideas/invertedfvg)

**M8 — Unicorn (breaker + FVG overlap)**
- Sequence: MSS → locate the breaker from that move → check that an FVG from the same displacement overlaps the breaker → wait for a retrace into the overlap → wait for a reaction. — [TrendDiva/TradingView (XAUUSD example)](https://www.tradingview.com/chart/XAUUSD/zb6bDQzM-The-Unicorn-Model-Guide-to-ICT-s-Best-Standalone-setup)
- Implementation variants: the breaker must form first, after the sweep, and the FVG must appear during or after the retest ([TradingView unicorn scripts](https://www.tradingview.com/scripts/unicornmodel/)); the setup exists only if the breaker *body* range overlaps the FVG range ([Kodexius script](https://de.tradingview.com/script/LSZLk5vJ-ICT-Unicorn-Model-Kodexius)); some versions use an iFVG instead of a plain FVG ([TradingView breakers scripts](https://www.tradingview.com/scripts/breakers/)).
- LuxAlgo also says a breaker overlapping the FVG left by the breaking move is "a tighter, higher-interest area." — [LuxAlgo Breaker](https://www.luxalgo.com/library/concept/breaker-block.md)

**M9 — Turtle Soup (false breakout)**
- Original rules (Connors/Raschke, *Street Smarts* 1995, daily bars): today prints a new 20-day low, the prior 20-day low is at least 4 sessions old, place a buy stop back above the prior low, with the initial stop below the new extreme. The "Plus One" variant carries the entry stop to the next session. — [LuxAlgo Turtle Soup](https://www.luxalgo.com/library/concept/turtle-soup.md); [Audacity Turtle Soup](https://audacity.capital/trading-guides/turtle-soup-trading/)
- Sources disagree on the minimum age of the prior extreme (3–4 days vs. 4 sessions). — [Audacity](https://audacity.capital/trading-guides/turtle-soup-trading/) vs [LuxAlgo](https://www.luxalgo.com/library/concept/turtle-soup.md)
- ICT version: no fixed lookback. It uses any swing high or low with visible stops (prior-day, session or weekly highs and lows). After a raid that rejects, wait for a CHoCH or BOS in the fade direction. — [LuxAlgo Turtle Soup](https://www.luxalgo.com/library/concept/turtle-soup.md)

**M10 — Power of 3 / AMD + Judas swing**
- PO3 = Accumulation (quiet around the open) → Manipulation (the Judas swing: an early false push through a level on the side where stops rest) → Distribution (the real move). Bullish: the day's low forms early, below the open. Confirmation: rejection beyond the swept level, then a break back through short-term structure with displacement, often leaving an FVG. Enter on a retracement into the displacement leg (OTE or FVG). The page says the pattern is "an expectation, not a rule." — [LuxAlgo Judas Swing](https://www.luxalgo.com/library/concept/judas-swing.md)
- Anchor open: midnight NY is "the primary time anchor" ([LuxAlgo](https://www.luxalgo.com/library/concept/judas-swing.md)). Another source argues the intraday anchor should be the 09:30 RTH open (from search summary; [MQL5 PO3 guide](https://www.mql5.com/en/blogs/post/771729)). This is contested.
- XAUUSD application: with a bullish bias, buy only below the midnight open, and with a bearish bias, sell only above it. The Judas leg is "typically a sharp drop of roughly 40–60 pips" in the London Open that sweeps the Asian or prior-day low. Optional SMT confirmation against DXY. — [FXNX XAUUSD AMD](https://fxnx.com/en/blog/ict-amd-strategy-using-midnight-filter-trade-xauusd)
- One guide: if the Judas swing has not formed inside the London killzone, PO3 is invalid for that session (search summary). — [FXNX PO3 XAUUSD](https://fxnx.com/en/blog/ict-power-3-xauusd-master-midnight-pivot)

**M11 — Silver Bullet**
- Windows (NY time): 03:00–04:00, 10:00–11:00 and 14:00–15:00. Map the draw on liquidity before the window. Inside the window, wait for a sweep of a mapped pool or a clear structure shift. The FVG "must be created inside the window by displacement." Enter in the gap. If no valid gap forms, there is no trade. — [LuxAlgo Silver Bullet](https://www.luxalgo.com/library/concept/silver-bullet.md)
- In one trader's checklist, the MSS plus displacement need not occur inside the window, but the FVG must. — [Google Doc checklist](https://docs.google.com/document/d/1_yyB9d95aFZEC8CRjIz55W1FX0V7lfAEinaHgFKpOUM/export?format=pdf)
- The sweep and FVG directions must agree (SSL sweep → bullish FVG). — [TradingView Silver Bullet scripts](https://www.tradingview.com/scripts/silverbullet/)

**M12 — Order Block + FVG confluence ("OB with imbalance")**
- An FVG inside or overlapping an OB is treated as a stronger zone than either alone. Some scripts require the FVG for the OB to be valid at all. — [TradingView ICT Auto-Validated SMC](https://id.tradingview.com/script/TMihShBr-ICT-Auto-Validated-SMC); [MQL5 SMC guide](https://www.mql5.com/en/blogs/post/772364)

**M13 — Asian range sweep / London open reversal (and NY continuation)**
- A coded TradingView model: Asian range 20:00–00:00 NY. In the London KZ (02:00–05:00 NY), price raids the Asian high or low into an HTF POI (FVG/OB/breaker/iFVG on 15m/1h/4h), and the HTF structure must agree. The raid counts only after price trades back into an FVG. Confirmation by MSS+FVG, CISD, FVG tap or a hidden OB. Entry at the POI with a limit order, never at market. TP1 is the opposite side of the Asian range. NY continuation (07:00–10:00): if London broke the opposite side with displacement, enter on an OTE retracement of that impulse. Skip if the draw was already reached before NY. Skip high-impact US news days. — [TradingView Asian Range Liquidity Sweep KZ Reversal](https://in.tradingview.com/script/1ZcOyqs5-Asian-Range-Liquidity-Sweep-Kill-Zone-Reversal/)
- Range-quality filter (one source): skip if the Asian range was trending or larger than 40 pips (FX). One source suggests exiting if the reversal has not developed in the first hour after London opens. — [TradingView Big Ben / Asia-session ideas (search summary)](https://in.tradingview.com/chart/EURAUD/O8s3VFzb-EURAUD-15M-BIG-BEN-BREAKOUT-TRADING-STRATEGY)
- Gold-specific model: entry at the 50% of an M5 FVG, stop 10–15 pips beyond the sweep wick (search summary). — [TradingView Gold Reversal Entry Model](https://fr.tradingview.com/chart/XAUUSD/0jEMXLRq-GOLD-REVERSAL-ENTRY-MODEL)
- Opposite approach with real evidence (breakout, not reversal): an XAUUSD Asian-range (03:00–08:00 server) breakout EA traded Jan 2023–Sep 2026 on real ticks. PF 1.37–1.38, about 49% win rate, 715 trades, max DD 17–19% at 1% risk. 2026 out-of-sample PF 1.61 on 157 trades. Rules: SL at the opposite side of the range, capped at 0.6% of price; TP 2.5R; breakeven at 1.5R; skip ranges under 0.30% or over 1.60% of price; flat by 21:00. TP 5R did worse (PF 1.30). Tight stops inside the range failed. — [MQL5 London Breakout on Gold](https://www.mql5.com/en/blogs/post/777540)

**Other named models seen (lower priority)**
- **CISD (Change in State of Delivery)** appears as an alternative confirmation trigger to MSS in coded models. — [TradingView Asian Range script](https://in.tradingview.com/script/1ZcOyqs5-Asian-Range-Liquidity-Sweep-Kill-Zone-Reversal/)
- **SMT divergence** (gold vs DXY, or correlated markets) is used as an optional sweep confirmation. — [FXNX](https://fxnx.com/en/blog/ict-amd-strategy-using-midnight-filter-trade-xauusd); [TradeZella](https://www.tradezella.com/strategies/ifvg-trading-model)
- **Hidden order block** is listed as a confirmation type. — [TradingView Asian Range script](https://in.tradingview.com/script/1ZcOyqs5-Asian-Range-Liquidity-Sweep-Kill-Zone-Reversal/)

### Inferences

**Coding spec (my operationalisation for H1, no look-ahead).** Common building blocks:
- `swing_high[i]` is confirmed at bar i+k only (fractal with k bars each side, k=2 or 3 on H1). All structure logic uses swings known as of the current closed bar.
- `FVG_bull` is known at the close of bar c3. Store [high(c1), low(c3)] and CE. A bullish FVG is invalid once a bar closes below its distal edge, high(c1). A touch or wick through it is only "mitigated."
- `Displacement`: body ≥ X·ATR(14) (e.g. X=1.0–1.5) and body/range ≥ 0.6, or a leg that creates ≥1 FVG. This parameterises the undefined "large bodied."
- `Sweep_low`: low[t] < confirmed swing low L, and close[t] > L (wick-only), per QuantumAlgo's "close beyond usually invalidates." Optionally allow a sweep-and-close-back within N=1–2 bars.
- `MSS_bull`: close > the most recent confirmed swing high that formed after the swept swing / before the sweep, within M bars of the sweep (e.g. M ≤ 10–20 H1 bars).
- Entries are limit orders placed at bar close for the next bar onward. Fill if low[t+j] ≤ limit. Cancel after T bars (e.g. 10–24 H1 bars) or if the invalidation level breaks first. Same-bar ambiguity (SL and TP both touched): assume SL first (conservative).

| # | Model | Context filter | Ordered trigger | Entry | Notes |
|---|---|---|---|---|---|
| M1 | 2022 Model | HTF (H4/D1) bias aligned; optional killzone | sweep → displacement+MSS (with FVG) | limit at FVG proximal/CE | core reversal model |
| M2 | BOS + OB | trend (HH/HL) on H1/H4 | BOS close past a swing with displacement | limit at OB (last opposite candle before the BOS leg), body or full | optional "valid OB requires FVG" |
| M3 | FVG continuation | trend + BOS | new FVG in trend direction | limit at CE | prefer single FVG per leg |
| M4 | OTE | dealing range = last impulse leg that made a BOS | price retraces into 0.62–0.79 and level ≤ 0.5 (discount) | limit at 0.705 | require OB/FVG in zone for confluence |
| M5 | Breaker | — | swing L, swing H, sweep below L, close above H | limit at breaker (down-candles of the failed leg) top | invalid if close below breaker low |
| M6 | Mitigation | — | swing H1, lower high H2 (no sweep), close below last swing low | limit at the up-candles launching H2 | invalid if close above zone |
| M7 | iFVG | sweep present | bearish FVG forms in the sweep leg, then a close above its top | limit at the iFVG top (old FVG becomes support) or market at close | same-TF close required |
| M8 | Unicorn | sweep present | M5 conditions + bullish FVG from the BOS leg overlapping the breaker | limit at the overlap (or its midpoint) | strictest; few signals on H1 |
| M9 | Turtle Soup | prior extreme ≥4 bars old (H1 analogue: PDH/PDL, or N-bar high with N=20–50) | new N-bar low, then close back above prior low | stop/market entry at reclaim | optional CHoCH confirm (ICT variant) |
| M10 | PO3/Judas | daily bias; midnight NY open | London KZ trades below midnight open + sweep of Asian/PDL, then bull MSS | limit FVG/OTE of return leg, below midnight open | daily cycle |
| M11 | Silver Bullet | draw on liquidity mapped | FVG created inside 03–04 / 10–11 / 14–15 NY | limit in FVG | on H1 = "the 1 H1 candle" is the window (see Q3) |
| M12 | OB+FVG | as M2 | as M2 but require FVG overlapping/adjacent to the OB | limit at OB/FVG overlap | — |
| M13 | Asian sweep / London reversal | Asian range 20:00–00:00 NY, range-size filter | London KZ wick beyond Asian high/low, then MSS | limit at FVG/CE | TP1 = opposite Asian extreme |

- M1, M7, M8 and M13 are nested variants of the same "sweep → MSS → PD array" reversal. M2, M3, M4 and M12 are variants of "BOS → retrace into PD array" continuation. A backtest should share the detection code and vary only the entry-zone selector and filters, so the numbered models can be compared fairly.
- Order-of-confirmation rule for coding: liquidity event (t0) < displacement/MSS close (t1) < PD array fully formed (≤ t1, known at its third candle's close) < entry fill (t2 > t1). Any model whose entry zone is only known after t1 must not fill before that zone exists.

### Gaps
- No primary ICT text with exact numeric thresholds (displacement size, swing lookback, max bars between sweep and MSS) was found. All thresholds above are my parameters to be tuned or held fixed.
- The ICT "Market Maker Buy/Sell Model" (multi-stage HTF curve) was not covered by a fetched source. It is treated as a larger-scale M1 here.
- The exact ICT definitions of CISD and "hidden OB" were not researched.
- The innercircletrader.net 2022 strategy page returned empty content.

## Q2. What SL/TP conventions are standard for each?

### Takeaway
SL is almost always "beyond the structural invalidation": the sweep wick for reversal models, or the far side of the PD array (OB, breaker, FVG) for continuation models. TP is almost always "opposing liquidity" (swing high or low, PDH/PDL, session extreme, opposite range edge), with partials at internal liquidity. Fixed R:R (2–3R) appears as a coding convenience in indicators and backtests, not as an ICT rule. The one real gold backtest found favoured 2.5R over 5R.

### Cited Findings
- M1 (2022 model): SL just beyond the sweep wick. TP at the opposite liquidity pool (a swing high, old high, session high or premium array). Typical R:R 3–5:1 is claimed (marketing-style and unverified). — [QuantumAlgo](https://www.quantum-algo.com/blog/guides/ict-2022-model-complete-guide/)
- Some session variants put the SL beyond the swept session extreme (e.g. above the London high) and the TP at the opposite end of the swept range (search summary). — [CryptoCraft forum post](https://www.cryptocraft.com/thread/post/15284551)
- M2/M12 (OB): SL below the OB for longs, above for shorts. TP at the next liquidity pool, the opposite OB, or the FVG fill. — [MQL5 SMC guide (search summary)](https://www.mql5.com/en/blogs/post/772364)
- M5 (breaker): the far side of the breaker is the natural invalidation. No TP is specified by LuxAlgo. — [LuxAlgo Breaker](https://www.luxalgo.com/library/concept/breaker-block.md)
- M6 (mitigation): SL beyond the far side of the zone (tighter) or beyond the failed swing (wider, survives deeper probes). No TP specified. — [LuxAlgo Mitigation Block](https://www.luxalgo.com/library/concept/mitigation-block.md)
- M7 (iFVG): short SL just above the iFVG or the sweep-candle high. Long SL below the FVG or the sweep swing low. TP1 at internal liquidity (the recent high or low), final TP at a major swing or the next draw. Move to breakeven if TP1 is hit and no further displacement follows. — [TradeZella](https://www.tradezella.com/strategies/ifvg-trading-model)
- M8 (Unicorn): SL just beyond the breaker block. TP at the next high or low or a liquidity pool. — [TrendDiva/TradingView](https://www.tradingview.com/chart/XAUUSD/zb6bDQzM-The-Unicorn-Model-Guide-to-ICT-s-Best-Standalone-setup). Alternative: SL beyond the combined breaker + FVG extreme, 2:1 or 3:1 R:R suggested. — [TradingView unicorn scripts / LuxAlgo unicorn blog (search summary)](https://www.luxalgo.com/blog/ict-unicorn-model-strategy-how-to-use/)
- M9 (Turtle Soup): initial stop beyond the new extreme. The original rules have no defined target. General guidance is a first target toward the opposite side of the range, with an exit on a close back beyond the reclaimed level. ICT version: stop beyond the furthest point of the sweep, target the opposite liquidity. — [LuxAlgo Turtle Soup](https://www.luxalgo.com/library/concept/turtle-soup.md)
- M10 (Judas/PO3): stop beyond the swept extreme. Target the liquidity on the opposite side of the range, or standard-deviation projections of the manipulation leg. — [LuxAlgo Judas](https://www.luxalgo.com/library/concept/judas-swing.md). Gold example: open $2350, sweep to $2342, stop below $2342 (about $8 risk), target the PDH. — [FXNX](https://fxnx.com/en/blog/ict-amd-strategy-using-midnight-filter-trade-xauusd)
- M11 (Silver Bullet): stop beyond the manipulation swing, or in tighter variants beyond the far edge of the entry gap. Target the pre-mapped opposing liquidity, with partials at intermediate structure. Practitioners often close unresolved trades by session landmarks. — [LuxAlgo Silver Bullet](https://www.luxalgo.com/library/concept/silver-bullet.md)
- M4 (OTE, coded example): stop beyond 0.79 or 1.0 of the leg. — [TradingView Asian Range script](https://in.tradingview.com/script/1ZcOyqs5-Asian-Range-Liquidity-Sweep-Kill-Zone-Reversal/)
- M13: TP1 at the opposite side of the Asian range, TP2 at the next inducement swing. Setups where the reward does not justify the stop are tagged "NO TRADE." Break-even at a chosen R. — [TradingView Asian Range script](https://in.tradingview.com/script/1ZcOyqs5-Asian-Range-Liquidity-Sweep-Kill-Zone-Reversal/)
- Gold evidence on fixed R:R: TP 2.5R with BE at 1.5R gave PF ~1.38. Raising the TP to 5R cut PF to 1.30 and raised drawdown. Holding past the NY session added swap and gap risk without improvement. — [MQL5 London Breakout on Gold](https://www.mql5.com/en/blogs/post/777540)

### Inferences
- Coding spec for SL: `SL = structural_level ± buffer`, buffer = max(spread×2, 0.1–0.2×ATR(14,H1)). Reversal models (M1, M7, M8, M9, M10, M11, M13) use the sweep extreme. Continuation models (M2, M3, M4, M12) use the PD-array distal edge or the swing that the BOS leg started from (M4: 1.0 of the leg). M5 uses the breaker far side. M6 uses the zone far side (variant A) or the failed swing (variant B).
- Coding spec for TP, two parallel variants per model so they can be compared: (a) **liquidity TP**: the nearest confirmed opposing swing high or low beyond entry (or PDH/PDL, or the Asian extreme for M13), skipping the trade if the resulting R < 1.5–2; (b) **fixed-R TP** at 2R and 3R. Optional partial at internal liquidity plus breakeven, per TradeZella.
- Add a time stop (e.g. close at the NY session end, around 16:00–17:00 NY, or after N H1 bars). This is supported by the gold backtest finding on overnight holding and by Silver Bullet practice.
- Gold sizing caveat: SL distances in $ vary hugely with volatility regime. Using an ATR-based buffer and %-of-price caps (as in the MQL5 EA: SL ≤ 0.6% of price) is more robust than fixed pips.

### Gaps
- No source gave measured win rates or expectancy for any ICT model specifically (only the breakout EA, which is not an SMC model).
- Partial-profit conventions (what % to close at TP1) were not standardised in any source.

## Q3. Which models are meaningful on H1 vs only on lower timeframes (M1–M15)?

### Takeaway
Sources overwhelmingly treat H1/H4 as the **bias / structure / POI** timeframe and M1–M15 as the **execution** timeframe for the sweep→MSS→FVG entry models (2022 model, Silver Bullet, iFVG, Judas/PO3, Asian-range London reversal, Unicorn). On pure H1 OHLC, the structural models (BOS+OB, FVG continuation, OTE, breaker, mitigation, OB+FVG, Turtle Soup on PDH/PDL or N-bar extremes, and a coarse 2022-model reversal) are directly codeable. The time-window models degrade to a one-to-three-candle filter and lose most of their defining detail.

### Cited Findings
- 2022 model: entries most commonly on 1m–15m charts, with HTF bias on 1H/4H. — [QuantumAlgo](https://www.quantum-algo.com/blog/guides/ict-2022-model-complete-guide/)
- Unicorn: structure analysed on 1H or 4H, entries on 5M or 15M. — [TrendDiva/TradingView](https://www.tradingview.com/chart/XAUUSD/zb6bDQzM-The-Unicorn-Model-Guide-to-ICT-s-Best-Standalone-setup)
- iFVG: 1H/4H for bias and liquidity targets, 1–5M for entries. — [TradeZella](https://www.tradezella.com/strategies/ifvg-trading-model)
- XAUUSD AMD/midnight model: a daily framework with execution on 1m or 5m. — [FXNX](https://fxnx.com/en/blog/ict-amd-strategy-using-midnight-filter-trade-xauusd)
- Asian-range sweep model: scans 15m/1h/4h for POIs. The 4h origin zone is the strongest for NY continuation. — [TradingView Asian Range script](https://in.tradingview.com/script/1ZcOyqs5-Asian-Range-Liquidity-Sweep-Kill-Zone-Reversal/)
- Breaker and OB entries: "use lower-timeframe confirmation rather than a blind limit order" ([LuxAlgo Breaker](https://www.luxalgo.com/library/concept/breaker-block.md)); wait for an M5/M15 CHoCH at the zone ([SMC entry-models summary](https://entri.app/explore/stock-market/smc-entry-models/)).
- Silver Bullet: LuxAlgo specifies no timeframe or minimum range ([LuxAlgo](https://www.luxalgo.com/library/concept/silver-bullet.md)). Its one-hour window and "FVG formed inside the window" rule imply sub-hour charts.
- Original Turtle Soup is defined on **daily** bars (20-day extremes), so it is natively a higher-timeframe pattern. — [LuxAlgo Turtle Soup](https://www.luxalgo.com/library/concept/turtle-soup.md)
- A gold-specific H1 failure-breakout script exists on TradingView ("Gold H1 Breakout Failure"). Its rules were not reviewed. — [TradingView](https://www.tradingview.com/script/8Iv42BDE-Gold-H1-Breakout-Failure-V11-0)

### Inferences
H1 suitability rating for the XAUUSD H1 forward test (my assessment from the above):

| # | Model | H1 suitability | Reason / H1 adaptation |
|---|---|---|---|
| M1 | 2022 sweep+MSS+FVG | **Good** (as a swing-scale version) | Sweep of an H1 swing or PDH/PDL, then an H1 MSS close, then an H1 FVG. Fewer but larger setups. The killzone filter can be applied to the sweep bar. |
| M2 | BOS + OB retest | **Good** | Native structural model. |
| M3 | FVG continuation | **Good** | H1 FVGs on gold are frequent; require displacement + BOS to filter. |
| M4 | OTE | **Good** | Fib of the last H1 impulse; combine with M2/M3. |
| M5 | Breaker | **Good** | Needs 4 confirmed swings; signal frequency moderate. |
| M6 | Mitigation | **Good** | Same machinery as M5, with the no-sweep branch. |
| M7 | iFVG | **Moderate** | Works on H1 but the "sweep → FVG → inversion close" chain is rarer; source practice is M1–M5. |
| M8 | Unicorn | **Moderate/Low** | Overlap requirement + H1 granularity yields very few signals; small sample. |
| M9 | Turtle Soup | **Good** | Use PDH/PDL, prior-week H/L, or N-bar (20–50 H1) extremes with an age ≥ 4 bars filter. Closest to its original HTF definition. |
| M10 | PO3 / Judas | **Moderate** | Code as: H1 bars 00:00–05:00 NY trade beyond the midnight open + sweep the Asian low, then an H1 close back above the midnight open, then a long. Manipulation of "40–60 pips" on gold is only 1–3 H1 candles. |
| M11 | Silver Bullet | **Low** | The window equals one H1 candle; an FVG "inside the window" cannot form within one H1 bar. Only a crude proxy is possible (the H1 bar at 10:00 NY is candle 3 of an FVG aligned with the draw). Mainly an M1–M5 model. |
| M12 | OB + FVG | **Good** | M2 plus an FVG filter. |
| M13 | Asian sweep / London reversal | **Moderate** | The Asian range is 4–8 H1 bars, so it is measurable. The sweep happens in 02:00–05:00 NY (3 H1 bars). MSS confirmation on H1 often comes late, so expect worse R. The breakout opposite has documented gold evidence (PF ~1.37). |

- Time-zone handling: all windows are in New York time with DST. Gold H1 data from MT4/MT5 brokers is usually in server time (often GMT+2/+3, which tracks NY DST). A NY-time column must be derived before any session or midnight-open logic. (Inference; the MQL5 author also warns to check broker server time — [MQL5](https://www.mql5.com/en/blogs/post/777540).)
- H1 look-ahead hazards: (1) fractal swings need k future bars, so a swing at bar i is usable only from bar i+k; (2) FVGs exist only after candle 3 closes; (3) intrabar order of high and low is unknown on OHLC, so when an entry and SL (or TP and SL) are both inside one H1 bar, resolve conservatively or skip; (4) "killzone" filters must use bar open time, and an H1 bar labelled 02:00 covers 02:00–02:59.
- Suggested numbering for implementation: M1–M13 as above. Group A (H1-native, priority): M1, M2, M3, M4, M5, M6, M9, M12. Group B (H1 approximations, test with caution): M7, M8, M10, M13. Group C (LTF-only, proxy or skip): M11.

### Gaps
- No source reported performance of any SMC/ICT model specifically on XAUUSD H1. The only quantified gold result is an Asian-range breakout EA ([MQL5](https://www.mql5.com/en/blogs/post/777540)).
- No source specified gold-specific thresholds (e.g. minimum FVG size in $, minimum sweep depth) for H1. These must be set relative to ATR.
- How much signal is lost when M1–M15 execution models are collapsed to H1 is untested in the literature found.
