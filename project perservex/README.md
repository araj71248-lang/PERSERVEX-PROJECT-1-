# Perservex Quant Strategy Lab 

A complete educational implementation of the Perservex brief: dual-SMA signals, next-observation open fills, a cash/share ledger, per-side transaction costs, buy-and-hold comparison, performance metrics and chronological 200/100 evaluation.

## Important data disclosure

The included `data/prices.csv` is the **synthetic practice dataset supplied for the Perservex exercise**. It is not actual market data and does not represent Tata Motors, BTC, ETH, SOL, any security, or current yields. Results generated from it are simulated method checks, not investment performance evidence. The dashboard also supports Yahoo Finance as a separate optional extension; label and document any such run separately.

## Official configuration

Read `strategy_config.json`: SMA 10/30, initial capital USD 10,000, 10 basis points transaction cost per side, long-or-cash, close(t) signal / open(t+1) fill, 200 training rows and 100 testing rows. For the synthetic daily calendar, annualisation uses 365 periods/year as specified by Perservex.

## Windows setup (Python 3.13 recommended)

Open Command Prompt in this project folder and run:

```cmd
py -3.13 -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If Windows says `py` cannot find Python 3.13, install Python 3.13 and enable the Python launcher. No virtual-environment activation is required; the commands above invoke its interpreter directly.

## Run the dashboard

```cmd
.venv\Scripts\python.exe -m streamlit run app.py
```

Choose **Perservex synthetic dataset** to reproduce the official exercise. Choose **Yahoo Finance** for an optional external market-data run; enter a Yahoo ticker such as `RELIANCE.NS` and a date range. Yahoo Finance availability, adjustments and symbols can change.

## Run tests

```cmd
.venv\Scripts\python.exe -m pytest -q
```

The tests verify the supplied 300-row input, next-observation open execution, cash non-negativity, trade closing, annualisation convention and holdout split.

## Rebuild the PDF, slides, charts and notebook

The report, presentation and charts are included. To regenerate the report and slides from the bundled synthetic dataset:

```cmd
.venv\Scripts\python.exe build_deliverables.py
```

The notebook `notebooks/Quant_Strategy_Backtest.ipynb` reproduces the core pipeline interactively.

## Project structure

- `app.py` — Streamlit research dashboard.
- `src/strategy.py` — SMA calculations and crossover state.
- `src/backtest.py` — next-open fills, ledger, metrics, benchmark and holdout evaluation.
- `src/data.py` — synthetic CSV and Yahoo Finance loaders.
- `data/prices.csv` — supplied synthetic practice input (raw input preserved).
- `strategy_config.json` — official exercise parameters.
- `notebooks/` — reproducible notebook.
- `tests/` — automated acceptance tests.
- `outputs/` — generated charts, ledger, trades and metrics.
- `docs/` — supplied Perservex brief, methodology, data guide, checks, source notes and report outline.

## Methodology notes

Signals are formed from completed close(t) data and filled at open(t+1). The final close signal has no next observation and expires unfilled. Buy/sell costs are charged on traded notional at 10 bps per side. Fractional shares are used for reproducibility; no negative cash is permitted. Holdings are marked at close. The benchmark enters at the first open and pays the same entry-side cost. The model does not include dividends/splits, market impact, order-book liquidity, taxes, exchange fees or broker-specific charges.

## Live URL

The Streamlit app runs locally by default. No public deployment URL is included or claimed. Deploy separately if a publicly accessible link is explicitly required by the portal.

## Disclaimer

For educational research only. Historical or synthetic backtests do not predict future results and this application does not place trades.
