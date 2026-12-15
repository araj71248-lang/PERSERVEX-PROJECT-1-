# Definitions and limitations

Synthetic daily calendar includes weekends: use 365 periods/year, not 252. OHLC values are internally bounded but not a market microstructure model; no dividends/splits. Signal at close t executes open t+1. Unfilled final signal expires. Mark holdings at close; costs apply per side and cash cannot go negative. Use the same dates/cost convention for benchmark. Constant returns mean Sharpe undefined.
