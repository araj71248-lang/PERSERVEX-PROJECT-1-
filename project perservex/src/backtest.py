"""Cash/share-ledger backtester using close(t) signals and open(t+1) fills."""
from __future__ import annotations
import numpy as np
import pandas as pd


def _safe_float(x):
    return float(x) if pd.notna(x) and np.isfinite(x) else None


def _metrics(equity: pd.Series, returns: pd.Series, initial: float, periods: int,
             trades: pd.DataFrame, benchmark_return: float, cost_bps: float) -> dict:
    equity = equity.dropna(); returns = returns.dropna()
    if equity.empty: raise ValueError("No equity observations to evaluate.")
    final = float(equity.iloc[-1]); total = final / initial - 1
    n = len(returns); years = n / periods if periods else 0
    cagr = (final / initial) ** (1 / years) - 1 if years > 0 and final > 0 else np.nan
    std = returns.std(ddof=1) if n > 1 else np.nan
    sharpe = (returns.mean() / std * np.sqrt(periods)) if n > 1 and pd.notna(std) and std > 0 else np.nan
    peak = equity.cummax(); dd = equity / peak - 1
    wins = int((trades["Net Return"] > 0).sum()) if len(trades) else 0
    losses = int((trades["Net Return"] <= 0).sum()) if len(trades) else 0
    gp = trades.loc[trades["Net P&L"] > 0, "Net P&L"].sum() if len(trades) else 0.0
    gl = abs(trades.loc[trades["Net P&L"] < 0, "Net P&L"].sum()) if len(trades) else 0.0
    return {
        "Initial Capital": float(initial), "Final Equity": final,
        "Total Return": float(total), "CAGR": _safe_float(cagr),
        "Annualised Volatility": _safe_float(std * np.sqrt(periods) if pd.notna(std) else np.nan),
        "Sharpe Ratio": _safe_float(sharpe), "Maximum Drawdown": float(dd.min()),
        "Buy & Hold Return": float(benchmark_return), "Closed Trades": int(len(trades)),
        "Winning Trades": wins, "Losing Trades": losses,
        "Win Rate": _safe_float(wins / len(trades) if len(trades) else np.nan),
        "Profit Factor": _safe_float(gp / gl if gl > 0 else np.nan),
        "Transaction Cost (bps per side)": float(cost_bps), "Annualisation Periods": int(periods)
    }


def run_backtest(data: pd.DataFrame, initial_capital: float = 10_000.0,
                 cost_bps_each_side: float = 10.0, periods_per_year: int = 365,
                 start_flat: bool = True) -> tuple[pd.DataFrame, dict, pd.DataFrame]:
    """Simulate all-in long/cash positions.

    Target[t-1] is known after close t-1 and executed at Open[t]. Shares are
    fractional to avoid introducing an undocumented lot-size assumption. Each
    buy or sell pays cost_bps_each_side on traded notional. Holdings are marked
    at Close[t]. The final close signal has no following bar and is not filled.
    """
    if initial_capital <= 0: raise ValueError("initial_capital must be positive")
    if cost_bps_each_side < 0: raise ValueError("Transaction costs cannot be negative")
    if periods_per_year <= 0: raise ValueError("periods_per_year must be positive")
    required = {"Open", "Close", "Target"}
    if not required.issubset(data.columns): raise ValueError(f"Data must include {sorted(required)}")
    df = data.copy().sort_index()
    df["Open"] = pd.to_numeric(df["Open"], errors="coerce")
    df["Close"] = pd.to_numeric(df["Close"], errors="coerce")
    df["Target"] = pd.to_numeric(df["Target"], errors="coerce").fillna(0).clip(0, 1)
    df = df.dropna(subset=["Open", "Close"])
    if len(df) < 2: raise ValueError("At least two valid OHLC observations are required")
    if (df[["Open", "Close"]] <= 0).any().any(): raise ValueError("Prices must be positive")
    rate = cost_bps_each_side / 10_000.0
    cash = float(initial_capital); shares = 0.0
    rows=[]; trades=[]; active_trade=None
    prev_target = 0.0 if start_flat else float(df["Target"].iloc[0])
    # At row i, target from row i-1 is the signal known at the previous close.
    for i, (dt, row) in enumerate(df.iterrows()):
        desired = float(df["Target"].iloc[i-1]) if i > 0 else prev_target
        open_px=float(row["Open"]); close_px=float(row["Close"])
        equity_at_open=cash + shares*open_px
        current_value=shares*open_px
        current_weight=current_value/equity_at_open if equity_at_open > 0 else 0.0
        action="HOLD"
        if desired > 0.5 and shares <= 1e-12:
            # Spend cash including fee; never allow a negative cash balance.
            new_shares = cash / (open_px * (1 + rate))
            notional = new_shares * open_px
            fee = notional * rate
            cash -= notional + fee; shares += new_shares
            action="BUY"
            active_trade={"Entry Date":dt,"Entry Price":open_px,"Entry Notional":notional+fee,
                          "Entry Fee":fee,"Shares":new_shares}
        elif desired <= 0.5 and shares > 1e-12:
            notional=shares*open_px; fee=notional*rate
            proceeds=notional-fee; cash += proceeds
            action="SELL"
            if active_trade:
                pnl=proceeds-active_trade["Entry Notional"]
                trades.append({"Entry Date":active_trade["Entry Date"],"Exit Date":dt,
                    "Entry Price":active_trade["Entry Price"],"Exit Price":open_px,
                    "Shares":active_trade["Shares"],"Entry Fee":active_trade["Entry Fee"],
                    "Exit Fee":fee,"Net P&L":pnl,"Net Return":pnl/active_trade["Entry Notional"]})
                active_trade=None
            shares=0.0
        close_equity=cash+shares*close_px
        rows.append({"Date":dt,"Open":open_px,"Close":close_px,"Signal Target":float(row["Target"]),
                     "Executed Target":desired,"Action":action,"Cash":cash,"Shares":shares,
                     "Position Value":shares*close_px,"Equity":close_equity,
                     "Strategy Return":np.nan,"Transaction Cost Rate":rate})
    out=pd.DataFrame(rows).set_index("Date")
    out["Strategy Return"] = out["Equity"].pct_change().fillna(out["Equity"].iloc[0]/initial_capital-1)
    out["Peak"] = out["Equity"].cummax()
    out["Drawdown"] = out["Equity"]/out["Peak"]-1
    # Buy-and-hold enters at first available open, with the same one-side cost.
    bh_cash=float(initial_capital); first_open=float(out["Open"].iloc[0])
    bh_shares=bh_cash/(first_open*(1+rate)); bh_cash -= bh_shares*first_open*(1+rate)
    bh_equity=bh_cash+bh_shares*out["Close"]
    out["BuyHold Equity"] = bh_equity
    out["BuyHold Return"] = out["BuyHold Equity"].pct_change().fillna(out["BuyHold Equity"].iloc[0]/initial_capital-1)
    out["BuyHold Peak"] = out["BuyHold Equity"].cummax()
    out["BuyHold Drawdown"] = out["BuyHold Equity"]/out["BuyHold Peak"]-1
    trade_df=pd.DataFrame(trades,columns=["Entry Date","Exit Date","Entry Price","Exit Price","Shares","Entry Fee","Exit Fee","Net P&L","Net Return"])
    # Open position at end remains unrealised and is intentionally not counted as a closed trade.
    metrics=_metrics(out["Equity"],out["Strategy Return"],initial_capital,periods_per_year,
                     trade_df,out["BuyHold Equity"].iloc[-1]/initial_capital-1,cost_bps_each_side)
    out.attrs["open_position_at_end"] = bool(shares > 1e-12)
    return out, metrics, trade_df


def evaluate_train_test(signalled: pd.DataFrame, train_rows: int = 200, test_rows: int = 100,
                        initial_capital: float = 10_000.0, cost_bps_each_side: float = 10.0,
                        periods_per_year: int = 365) -> dict:
    """Chronological split. Signals use full history; test begins with training-derived prior-close signal."""
    if len(signalled) != train_rows + test_rows:
        raise ValueError(f"Expected {train_rows + test_rows} rows; received {len(signalled)}")
    full, full_metrics, full_trades = run_backtest(signalled, initial_capital, cost_bps_each_side, periods_per_year)
    train = full.iloc[:train_rows]
    test = full.iloc[train_rows:]
    # Segment returns are measured from the segment's first close-equity observation.
    def segment_metrics(seg, starting_equity, benchmark_start):
        # Include the prior close (or initial capital) as the denominator so the
        # first holdout observation captures its overnight/open-to-close change.
        raw_equity = pd.concat([pd.Series([starting_equity]), seg["Equity"].reset_index(drop=True)], ignore_index=True)
        eq = raw_equity / starting_equity * initial_capital
        rets = eq.pct_change().dropna()
        tr = full_trades[(full_trades["Exit Date"] >= seg.index[0]) & (full_trades["Exit Date"] <= seg.index[-1])].copy()
        bh_final = float(seg["BuyHold Equity"].iloc[-1])
        bh_ret = bh_final / benchmark_start - 1
        return _metrics(eq, rets, initial_capital, periods_per_year, tr, bh_ret, cost_bps_each_side)
    train_start=float(initial_capital); test_start=float(full["Equity"].iloc[train_rows-1])
    train_bh_start=float(initial_capital); test_bh_start=float(full["BuyHold Equity"].iloc[train_rows-1])
    return {"full_result":full,"full_metrics":full_metrics,"trades":full_trades,
            "train_metrics":segment_metrics(train,train_start,train_bh_start),
            "test_metrics":segment_metrics(test,test_start,test_bh_start),
            "train_rows":train_rows,"test_rows":test_rows}
