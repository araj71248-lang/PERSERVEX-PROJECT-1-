# Developing and Backtesting a Quantitative Trading Strategy
## Perservex Minor Project — Version 2.0

**Course:** Stock Market & Crypto Trading  
**Strategy:** Long-only dual simple moving-average crossover  
**Implementation:** Python, Pandas, NumPy, Matplotlib, Streamlit  
**Data source:** Perservex supplied synthetic practice dataset (`data/prices.csv`)  
**Observation count:** 300 daily observations (2024-01-01 to 2024-10-26)  
**Report generated:** 2026-12-13

> **Critical data disclosure:** The bundled dataset is synthetic practice data generated for this project. It is not actual Tata Motors, cryptocurrency, security, exchange or current-yield data. All performance figures in this report are simulated model outputs on synthetic inputs and must not be interpreted as historical investment performance or evidence of a tradable edge.

## 1. Question, scope and hypothesis

The project tests whether a transparent dual-SMA trend-following rule can identify sustained upward price movements. The hypothesis is that a short SMA crossing above a long SMA may capture positive trends, while the reverse crossover exits the position. A long-only strategy is compared with buy-and-hold. This is a method demonstration, not a claim of profitability.

## 2. Data and source quality

The supplied CSV contains 300 rows with date, open, high, low, close and volume fields. The input guide explicitly identifies all bundled numeric data as synthetic. The synthetic calendar includes weekends; accordingly, the supplied methodology specifies 365 periods per year for annualisation. The OHLC data are bounded but do not represent an exchange order book or market microstructure model; dividends and splits are not modelled.

Yahoo Finance is also supported as an optional real-data extension in the dashboard. Any Yahoo run must be reported separately with ticker, observation dates, retrieval date, adjustment convention and data-source limitations. No Yahoo market data are used in the results below.

## 3. Method, formulas and assumptions

**Configuration:** short SMA = 10; long SMA = 30; initial capital = $10,000.00; transaction cost = 10 basis points per side (0.10%); position = long or cash; training rows = 200; testing rows = 100.

For close price C(t), SMA(n,t) = (1/n) × sum of the latest n closes. A golden cross occurs when SMA(short) moves above SMA(long); a death cross occurs when it moves below. The signal is known only after close t and is executed at open t+1. The last signal has no subsequent observation and therefore remains unfilled.

The simulator uses a cash-and-share ledger. Entry uses available cash including the buy-side cost; exit deducts sell-side cost from proceeds. Fractional shares are used to avoid adding an undocumented lot-size constraint. Cash is not allowed to become negative. Holdings are marked to the close. Buy-and-hold enters at the first available open and pays the same one-side transaction-cost assumption.

Daily portfolio return = Equity(t) / Equity(t−1) − 1. Total return = final equity / initial capital − 1. CAGR uses 365 annualisation periods. Sharpe = mean daily return / sample standard deviation of daily returns × sqrt(365), with zero risk-free rate. Maximum drawdown = minimum(Equity / running peak − 1). Win rate uses completed closed trades only; an open position at the end is not counted as a completed trade.

## 4. Results and student-generated charts

The full-sample result is a synthetic demonstration: final equity **$12,264.55**, total return **22.65%**, CAGR **28.19%**, Sharpe **1.124**, maximum drawdown **-15.95%**, and buy-and-hold return **55.81%**. There were 4 closed trades; win rate was 50.00%.

### Chronological train/test evaluation

The first 200 rows are the training segment and the final 100 rows are the holdout segment. The moving-average state is calculated chronologically; the test period uses the signal available from the preceding training close for its first next-open decision. No parameter search was performed on the holdout segment.

| Metric | Training | Out-of-sample test |
|---|---:|---:|
| Total return | 20.80% | 1.53% |
| CAGR | 41.18% | 5.68% |
| Sharpe ratio | 1.456 | 0.357 |
| Maximum drawdown | -10.43% | -7.94% |
| Buy-and-hold return | 54.64% | 0.76% |
| Closed trades | 3 | 1 |
| Win rate | 66.67% | 0.00% |

![Equity curve](../outputs/equity_curve.png)

![Drawdown](../outputs/drawdown.png)

![Signals](../outputs/signals.png)

## 5. Sensitivities, alternative explanations and risks

This run uses the required 10/30 windows and supplied cost assumption; it does not establish that these parameters are optimal. The strategy is exposed to lagging signals and whipsaws in sideways markets. Results may change with other parameter pairs, data sources, execution assumptions, transaction costs or market regimes. The synthetic input is smooth and deterministic, so it cannot reproduce real gaps, liquidity, market impact, corporate actions, exchange calendars or trading halts. A real-data extension should include sensitivity analysis, data-quality checks, dated source records and realistic local fees.

The test segment is short and synthetic; its statistics are not reliable estimates of future performance. Sharpe ratio can be undefined when returns are constant; the implementation returns N/A in that case.

## 6. Conclusion within evidence limits

The project demonstrates an end-to-end quantitative workflow: signal definition, next-observation execution, position sizing, transaction-cost accounting, cash/share tracking, benchmark comparison and chronological holdout evaluation. On this synthetic sample, the model's out-of-sample results differ from its training results; therefore the training performance should not be treated as proof of robustness. No investment recommendation or profitability claim is supported by this synthetic exercise.

## 7. Reproducibility and source register

Run from the project directory using the commands in `README.md`. The exact supplied assumptions are preserved in `strategy_config.json`; the untouched input is `data/prices.csv`. Generated ledgers and metrics are in `outputs/`. The official source pack is retained in `docs/`. The supplied source register is a template; because this demonstration uses supplied synthetic inputs, it does not claim external market-data evidence.
