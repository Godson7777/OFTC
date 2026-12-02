# Evidence, critiques, and forward-testing methodology for Smart Money Concepts (SMC) / ICT trading

Research date: 2026-12-02. Source quality overall: **no peer-reviewed or arXiv study testing SMC/ICT concepts (FVG, order blocks, liquidity sweeps) was found.** What exists is self-published TradingView scripts, broker/vendor blog backtests, an open-source Python indicator library, and opinion pieces. The statistical methodology sources (Harvey & Liu) are academic but not SMC-specific.

## Q1. Are there quantitative, reproducible studies of SMC/ICT concepts (FVG, order blocks, liquidity sweeps), and what did they find?

### Takeaway
The most rigorous test found is a self-published TradingView script, dated around August 2026. It compares FVGs against size-matched "placebo" zones and finds **no detectable edge**: the pooled effect is about 0 percentage points of hit rate. The only source reporting a positive edge is a broker's backtest, which publishes no code, dates or data source, contains internal inconsistencies, and comes from a firm with a commercial interest. Nothing found is both independent and fully reproducible.

### Cited Findings
**Placebo-controlled FVG study (algolego, TradingView open-source script, about Aug 2026; the sample ends 2026-08-01)**
- Design: an FVG is a 3-bar pattern and becomes active only on the bar after the pattern closes. Every confirmed zone stays in the sample, including zones that fail at once. Entry is at the close of the bar where price first returns to the zone, not at the zone edge. Stop and target are symmetric. Trades that are still open after a time limit are excluded as unresolved. A bar that touches both exits is counted as a loss and reported separately. Placebo zones of the same height, direction and distance from price are anchored at bars with no FVG and scored by identical rules. The method was also validated on a random walk. — [TradingView: FVG Statistics with Placebo Control](https://de.tradingview.com/script/Kbq3WncE-Fair-Value-Gap-FVG-Statistics-with-Placebo-Control/)
- Results: 14 measurements across crypto, FX and index futures, on 5m, 30m and 1H, over two non-overlapping periods. None was statistically significant. The largest was 1.49 standard errors, below the roughly 1.9 SE expected as the maximum of 14 null draws. Per-measurement differences were under about 1 percentage point. The pooled real-minus-placebo estimate was **-0.04 percentage points (95% CI about -1.2 to +1.1)**. — [same](https://de.tradingview.com/script/Kbq3WncE-Fair-Value-Gap-FVG-Statistics-with-Placebo-Control/)
- Key methodological point: raw hit rates of 49.5% (crypto) and 51.4% (FX) on 30m charts look like differences between markets, but the placebo spread is 2.7 points, so the variation comes from the baseline. A 54% hit rate gives p ≈ 0.003 against an assumed 50% baseline but is not significant against the observed placebo baseline. The author estimates **about 1,000 resolved zones** are needed for a usefully narrow confidence interval. The test models no spread, commission or slippage. — [same](https://de.tradingview.com/script/Kbq3WncE-Fair-Value-Gap-FVG-Statistics-with-Placebo-Control/)
- The author also says a common flaw in quoted order block statistics is that the zone is counted before it could have been known. — [same, via search summary](https://de.tradingview.com/script/Kbq3WncE-Fair-Value-Gap-FVG-Statistics-with-Placebo-Control/)

**Broker backtest (FXNX, "Do Smart Money Concepts Work? The Backtest Evidence", Isabella Torres, Aug 23, 2026)**
- The test is described as a mechanical Python test of 1,000 setups or trades (both terms are used) on EUR/USD, GBP/USD and USD/JPY over a "multi-year period", with no dates given. Setups are identified with a 15m BOS and OB, a 50% OB limit entry, and a stop 1 pip beyond the swing. — [FXNX](https://fxnx.com/en/blog/smart-money-concepts-work-backtest-evidence)
- Reported results:
  - Discretionary SMC win-rate claims of about 70–80% fall to **about 41% when the same rules are coded**.
  - Raw mechanical win rate is 38–45%.
  - FVG mitigation within 48h is 64.8%.
  - Standalone OB bounce rate is 43.1% (56.9% failure).
  - Liquidity sweep follow-through is 58.2%.
  - Blind limit entry: 42.3% win rate at 1:3.0. Sweep-confirmed entry: 58.7% at 1:2.4.
  - Expectancy is **-0.22R outside killzones** and +0.64R inside London/NY killzones. — [FXNX](https://fxnx.com/en/blog/smart-money-concepts-work-backtest-evidence)
- Problems with the FXNX test:
  - Code, data source, exact period and per-pair sample sizes are not disclosed.
  - The figures are internally inconsistent: 4.1 vs 4.2 pips, a realized R:R of 1:3.39 vs 1:2.8, and a headline improvement of "+12–18%" against stated figures of 41.2% → 58.4%.
  - The publisher is a CFD broker. — [FXNX](https://fxnx.com/en/blog/smart-money-concepts-work-backtest-evidence)
- The FXNX FVG figures conflict with the placebo study. "Mitigation" (price returning to the gap) is not the same as a profitable reaction, and a high revisit rate can be a base-rate artifact. — [FXNX](https://fxnx.com/en/blog/smart-money-concepts-work-backtest-evidence); [placebo study](https://de.tradingview.com/script/Kbq3WncE-Fair-Value-Gap-FVG-Statistics-with-Placebo-Control/)

**Other items**
- Ayrat Murtazin, GuruFinance/beehiiv, Oct 13, 2025, using `smartmoneyconcepts` 0.0.26. The test uses AAPL daily data, 192 bars (Jan–Oct 2025), long-only. A swing-5 strategy is claimed to make about 9× the FVG strategy and 35× buy-and-hold. There is no win rate, trade count, Sharpe or costs. Signals are shifted by only 1 bar even though swing_length=5 means confirmation arrives 5 bars late, so the "look-ahead bias avoided" claim is doubtful. The article has affiliate links. — [beehiiv](https://ayratmurtazin.beehiiv.com/p/the-smc-edge-with-eodhd-why-swings-win-over-fvg)
- Open-source tooling: `joshyattridge/smart-money-concepts` (PyPI `smartmoneyconcepts`) provides `swing_highs_lows(ohlc, swing_length=50)`, documented as a "lookback/lookahead window", and `ob(ohlc, swing_highs_lows, close_mitigation=False)`, which depends on those swings. No GitHub issue about look-ahead in this library was found by search. — [GitHub repo](https://github.com/joshyattridge/smart-money-concepts); [docs](https://docsearch.algolia.com/mcp/docs/repo/joshyattridge/smart-money-concepts)
- A third-party SMC dashboard detects swings with `rolling(window_size, center=True)`, a centered window that reads future candles by construction. — [HuggingFace indicators.py](https://huggingface.co/spaces/Invicto69/Algo_Trading_Dashboard/blob/main/indicators.py)
- A TradingView author who built a Smart Money Essentials backtester says such a simple strategy isn't expected to produce very reliable results by itself. — [TradingView SME Backtesting](https://in.tradingview.com/script/TVbloLqg-SME-Backtesting-TFO)
- Forextester (vendor blog) advises freezing the final rule version before opening the validation period. If rules are revised after seeing those results, the period becomes development data. — [Forextester](https://forextester.com/blog/ict-smc-backtesting-one-repeatable-setup/)

### Inferences
- When SMC rules are made mechanical, the reported win rates sit around 38–48%. That is consistent with no edge or a small edge, and costs decide which.
- The cleanest test (placebo-controlled, look-ahead-aware) finds FVGs are no better than arbitrary zones of the same size. Any FVG/OB edge claimed from a raw hit rate against a 50% baseline should be distrusted.
- Results using the `smartmoneyconcepts` swings or OBs without an explicit `swing_length`-bar delay probably contain look-ahead.

### Gaps
- No peer-reviewed, SSRN or arXiv paper testing ICT/SMC constructs was found. QuantConnect-specific SMC studies were not located within the search budget.
- No independent, code-published backtest of SMC on **XAUUSD specifically** was found.
- The results tables of the placebo study did not render, so only the in-text figures are verified.

## Q2. Main critiques of SMC/ICT, and the specific mechanisms of hindsight bias in tutorials

### Takeaway
Critics, mostly blogs, plus one candid indicator vendor, argue three things:
- SMC renames older ideas: supply/demand, Wyckoff springs and upthrusts, Dalton/Steidlmayer auction theory, gaps.
- The "smart money" story is unfalsifiable.
- Tutorials are built from hindsight. Many candidate zones exist, the "valid" one is chosen after price reacts, and swings and structure are only knowable bars later.

### Cited Findings
- Seller of an order block indicator (Diego Arribas Lopez, MQL5 blog, Aug 6, 2026): "When you mark twenty zones on a chart, price will always react at one of them in hindsight." The hype era trained traders to mark every pullback as a block. Even his own definition is vague: "displacement" is only "larger and faster than surrounding candles", "if you have to squint" it doesn't count, zone boundaries are a judgment call, an FVG is only "ideally" present, and the entry method is the trader's choice. The post presents no backtest. — [MQL5 blog](https://www.mql5.com/en/blogs/post/773687)
- Hindsight is called the single biggest pitfall, because it lets you "filter out all the noise and only see the signal that worked". The "smart money" story is called an unfalsifiable narrative. — [eathealthy365 (low-authority blog)](https://eathealthy365.com/pitfalls-of-the-icts-trading-system/)
- "A substantial part of the industry" considers ICT's central theory unfalsifiable and his core concepts rebranded from earlier work. — [Complete Traders Edge](https://completetradersedge.com/michael-j-huddleston-ict-inner-circle-trader/)
- The rebranding argument: ICT's "Turtle Soup" closely mirrors Wyckoff's failed breakouts, and most concepts come from Wyckoff, Dalton and Steidlmayer. — [Kyle Janas blog: Emperor's New Indicators](https://kyle-janas.squarespace.com/options-trading-blog/truth-about-ict-smart-money-concepts-rebranded-principles); [Kyle Janas: ICT vs Wyckoff](https://kyle-janas.squarespace.com/options-trading-blog/ict-trading-vs-wyckoff-what-they-dont-tell-you-about-market-structure)
- The ICT side claims originality. — [video summary](https://videohighlight.com/v/JmcjMJQPFxs)
- On the Wyckoff parent framework: it is "sufficiently flexible that almost any price action can be rationalized post-hoc", and peer-reviewed literature on it is "remarkably sparse". — [evidencefinance (Wyckoff evidence review)](https://evidencefinance.neocities.org/wyckoff)
- Counting a zone before it could be known is described as a common flaw in quoted OB statistics. — [TradingView placebo study](https://de.tradingview.com/script/Kbq3WncE-Fair-Value-Gap-FVG-Statistics-with-Placebo-Control/)
- Discretionary SMC claims of 70–80% win rate drop to about 41% when coded. This gap is consistent with selective hindsight in manual review. — [FXNX](https://fxnx.com/en/blog/smart-money-concepts-work-backtest-evidence)
- Mechanical sources of look-ahead in SMC code:
  - Swing detection with a lookahead window, as in `smartmoneyconcepts` swing_highs_lows. — [smc docs](https://docsearch.algolia.com/mcp/docs/repo/joshyattridge/smart-money-concepts)
  - Centered rolling windows. — [HF indicators.py](https://huggingface.co/spaces/Invicto69/Algo_Trading_Dashboard/blob/main/indicators.py)
  - In TradingView: `request.security(..., lookahead=barmerge.lookahead_on)` returning higher-timeframe values before they are known, and `calc_on_order_fills=true` exposing the current bar's high and low. The fix is to use only closed-bar values such as `high[1]`. — [TradingView support](https://www.tradingview.com/support/solutions/43000614705-strategy-produces-unrealistically-good-results-by-peeking-into-the-future)

### Inferences (hindsight mechanisms, synthesized)
1. **Repainting or late-confirmed swing points.** A fractal or pivot with N bars on each side is only confirmed N bars after the extreme. Structure labels that depend on it (BOS/CHoCH, the OB origin as "last opposite candle before the swing break", and liquidity at the swing high or low) are therefore drawn on charts at bars where they were not yet knowable.
2. **Choosing after the fact which zone "counts".** Charts typically contain many overlapping OBs, FVGs, breakers and mitigation blocks. The tutorial highlights the one price reacted to, and the others are dropped. This is survivorship by selection, the "twenty zones" problem.
3. **Ambiguous definitions.** Displacement, a "significant" high, an "internal vs external" range, the zone boundary (wick vs body, 50% vs proximal), and HTF vs LTF are unquantified. A failed setup can always be reclassified ("it wasn't a valid OB", "it was inducement"). That makes the framework unfalsifiable in practice.
4. **Narrative flexibility.** "Smart money" can explain both continuation and reversal after the fact.
5. **Higher-timeframe leakage.** HTF bias or HTF candle values taken before the HTF candle closes.

### Gaps
- No academic paper critiquing ICT/SMC specifically was found. The critiques come from blogs and practitioners of varying credibility. Well-known critic channels and podcasts were not reviewed within budget.

## Q3. How to forward-test correctly; sample size and significance; how misleading is one month of H1; XAUUSD costs

### Takeaway
A valid forward test or replay processes bars strictly one at a time and acts only on closed candles. Each swing is delayed by its confirmation length, rules are frozen before the test period, ambiguous same-bar SL/TP hits are resolved conservatively (or with lower-timeframe data), and realistic gold spread and commission are deducted. Significance needs hundreds of trades, and more if many variants were tried. One month of H1 data cannot distinguish an SMC edge from noise.

### Cited Findings
**Bar-by-bar, closed-candle rules and look-ahead**
- Use only previous-bar or closed values (`high[1]` and similar). Keep `request.security` lookahead off. Avoid `calc_on_order_fills` for logic that depends on intrabar prices. — [TradingView support](https://www.tradingview.com/support/solutions/43000614705-strategy-produces-unrealistically-good-results-by-peeking-into-the-future)
- Activate a zone only on the bar after its pattern closes. Enter at the close of the touch bar rather than an idealized fill at the zone edge. Keep all confirmed zones, including immediate failures, in the sample. Validate the pipeline on a random walk, where the expected edge is zero. — [TradingView placebo study](https://de.tradingview.com/script/Kbq3WncE-Fair-Value-Gap-FVG-Statistics-with-Placebo-Control/)
- Freeze the rules before the validation period. — [Forextester](https://forextester.com/blog/ict-smc-backtesting-one-repeatable-setup/)

**Same-bar SL/TP ambiguity**
- TradingView's default broker emulator assumes O→H→L→C when the high is closer to the open, and O→L→H→C otherwise. It also assumes no intrabar gaps. Bar Magnifier (`use_bar_magnifier=true`, Premium plan) uses lower-timeframe data instead. — [TradingView Bar Magnifier](https://www.tradingview.com:443/support/solutions/43000669285-what-s-bar-magnifier-backtesting-mode/); [TradingView blog](https://www.tradingview.com/blog/en/accurate-backtesting-with-bar-magnifier-31746); [Broker emulator](https://cn.tradingview.com/support/solutions/43000786181/)
- A community script resolves ambiguity by walking lower-timeframe bars in time order, and notes that OHLC alone cannot tell which level was hit first. — [TradingView: Intrabar Ambiguity](https://ru.tradingview.com/script/QXyp6oKQ-Intrabar-Ambiguity-Which-Hit-First-Stop-or-Target/)
- The placebo study counts a bar that hits both levels as a loss (conservative) and reports these bars separately. It labels exit evaluation on the entry bar as a known bias. — [placebo study](https://de.tradingview.com/script/Kbq3WncE-Fair-Value-Gap-FVG-Statistics-with-Placebo-Control/)

**Sample size and significance**
- t ≈ Sharpe × √(years). A Sharpe of 0.92 over 10 years gives t = 2.91. With 200 strategies tried, the Bonferroni threshold is p < 0.05/200, so t ≥ 3.66. The adjusted Sharpe becomes 0.08, a **91% haircut**. — Harvey & Liu, "Evaluating Trading Strategies", *Journal of Portfolio Management* 2014, 40(5):108–118 (pre-2020 but the standard reference) — [PDF](https://people.duke.edu/~charvey/Research/Published_Papers/P116_Evaluating_trading_strategies.pdf)
- There is no fixed trade count. Small edges need thousands of trades, while large edges may show in a few hundred. A worked example with a mean of $25 and SD of $275 per trade needs about 500 trades for t ≈ 2. — [Elite Trader thread](https://www.elitetrader.com/et/threads/minimum-number-of-trades-required-for-backtesting-results-to-be-trusted.356588/page-2); [dev.to](https://dev.to/propfirmkey/statistical-edge-how-to-know-if-your-strategy-actually-works-3957)
- About 1,000 resolved zones are needed to say much about FVG hit-rate differences of about 1 percentage point. — [placebo study](https://de.tradingview.com/script/Kbq3WncE-Fair-Value-Gap-FVG-Statistics-with-Placebo-Control/)
- At a 35% win rate over 200 trades, the probability of 8 consecutive losses is above 94%, of 12 is above 68%, and of 15 is above 35%. — [FXNX](https://fxnx.com/en/blog/smart-money-concepts-work-backtest-evidence)
- Execution friction example (FX): a 3-pip stop becomes about 4.2 pips of real risk after spread and slippage, cutting a 1:5 setup to about 1:2.8. — [FXNX](https://fxnx.com/en/blog/smart-money-concepts-work-backtest-evidence)

**XAUUSD retail costs**
| Broker | Spread | Commission | Source |
|---|---|---|---|
| Pepperstone Razor | from 0.08 | USD 3.50 per lot per side (USD 7 round trip) | [Pepperstone](https://pepperstone.com/en/go/trade-gold-on-razor) |
| IC Markets Raw | from 0.05 | USD 3.50 per standard lot (MT4/5) | [IC Markets](https://icmarkets.com.au/en/trade-gold) |
| IC Markets Standard | from 0.15 | none | [IC Markets](https://icmarkets.com.au/en/trade-gold) |
| Exness | "from 0.3 pips" (advertised) | not stated | [Finance Magnates, Sep 24, 2026](https://www.financemagnates.com/forex/best-brokers-to-trade-gold-in-2026-xauusd-brokers-compared/) |

- Third-party figures conflict. One 2026 comparison gives IC Markets an average of 0.63 with USD 7 round-trip commission, while other figures differ widely. These are affiliate or marketing sources. — [compareforexbrokers](https://www.compareforexbrokers.com/trading-platforms/gold/); [muddyrivernews 2026 list](https://muddyrivernews.com/product-placement/7-best-gold-xauusd-brokers-2026-spreads-execution/20260921153306/)
- Gold spreads widen when liquidity falls and on major news. Slippage matters most around announcements. Holding past the daily cut-off incurs swaps. — [Finance Magnates](https://www.financemagnates.com/forex/best-brokers-to-trade-gold-in-2026-xauusd-brokers-compared/)

### Inferences
- **Fractal confirmation delay.** A swing defined with N bars on each side is usable only at the close of bar t+N. On H1 with N=5, structure labels, OB origins and liquidity levels lag by 5 hours. Any replay must apply this shift, not a 1-bar shift. The Murtazin example shows the 1-bar mistake.
- **One month of H1 is far too little.** One month is about 22 trading days, roughly 22–23 H1 bars per day, so about 480–500 bars. A selective SMC setup may trigger about 5–30 times. With n=20 trades and a true 50% win rate, the 95% CI for the win rate is about ±22 percentage points (1.96·√(0.25/20)), so 30% and 70% are both plausible. One month also covers a single volatility and trend regime. A t ≥ 2 on expectancy usually needs hundreds of trades, and t ≥ 3+ if many rule variants were tried (Harvey & Liu). These numbers are my own arithmetic from the cited formulas.
- **Cost conversion for gold (verify contract specs).** These quotes are usually in price units (USD per oz), where 0.08 = 8 cents, and 1 lot = 100 oz, so USD 7 round trip ≈ USD 0.07/oz. All-in raw-account cost ≈ 0.10–0.20 USD/oz in normal conditions, plus slippage and much wider spreads around news, rollover and thin hours. Against a typical H1 SMC stop of about $3–10 on gold, that is roughly 1–5% of risk per trade. That is small relative to the risk but not negligible for small edges. The "pips" labeling on broker pages is ambiguous.
- **Recommended protocol (synthesis):**
  - Pre-register the rules: exact numeric definitions of swing N, displacement threshold, OB boundary, FVG minimum size, and which zone is chosen when several qualify (for example, the most recent unmitigated zone).
  - Replay strictly bar by bar on closed candles, with HTF values taken only from closed HTF candles.
  - Log every qualifying setup, not just the ones taken.
  - Resolve same-bar SL/TP with M1/tick data, or count the trade as a loss.
  - Deduct spread, commission and slippage, and record expectancy in R with confidence intervals.
  - Compare against a placebo or random-entry baseline using the same SL/TP geometry.
  - Treat one month as a pipeline and debugging check, not as evidence.

### Gaps
- No official average (as opposed to "from") XAUUSD spread figures were found for Pepperstone or IC Markets. Broker pages quote only minimums.
- No XAUUSD-specific slippage statistics were found.
- Sample-size guidance from a peer-reviewed post-2020 source specific to win-rate testing was not located. The figures rely on Harvey & Liu (2014) plus practitioner sources and standard binomial arithmetic.
