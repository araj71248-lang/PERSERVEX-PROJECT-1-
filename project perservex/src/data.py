"""Load Perservex's supplied synthetic CSV or download Yahoo Finance OHLCV."""
from __future__ import annotations
from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def load_synthetic_prices(path: str | Path | None = None) -> pd.DataFrame:
    path = Path(path) if path else PROJECT_ROOT / "data" / "prices.csv"
    if not path.exists():
        raise FileNotFoundError(f"Synthetic dataset not found: {path}")
    df = pd.read_csv(path, parse_dates=["date"])
    required = {"date", "open", "high", "low", "close", "volume"}
    if not required.issubset({c.lower() for c in df.columns}):
        raise ValueError("Synthetic CSV must contain date, open, high, low, close, volume")
    df.columns = [c.capitalize() for c in df.columns]
    df = df.rename(columns={"Date": "Date", "Open": "Open", "High": "High", "Low": "Low", "Close": "Close", "Volume": "Volume"})
    df = df.set_index("Date").sort_index()
    return validate_ohlc(df)


def download_prices(ticker: str, start: str, end: str | None = None) -> pd.DataFrame:
    """Download auto-adjusted Yahoo Finance daily OHLCV data."""
    try:
        import yfinance as yf
    except ImportError as exc:
        raise RuntimeError("Install dependencies with: python -m pip install -r requirements.txt") from exc
    data = yf.download(ticker, start=start, end=end, auto_adjust=True, progress=False, group_by="column")
    if data.empty: raise ValueError(f"No data returned for {ticker}. Check ticker, dates and internet connection.")
    if isinstance(data.columns, pd.MultiIndex): data.columns = data.columns.get_level_values(0)
    data.index = pd.to_datetime(data.index)
    data.index.name = "Date"
    return validate_ohlc(data.sort_index())


def validate_ohlc(data: pd.DataFrame) -> pd.DataFrame:
    df=data.copy()
    # Normalise common title/lowercase variants.
    df.columns=[str(c).capitalize() for c in df.columns]
    required={"Open","Close"}
    if not required.issubset(df.columns): raise ValueError("Price data must contain Open and Close columns")
    for c in ["Open","High","Low","Close","Volume"]:
        if c in df: df[c]=pd.to_numeric(df[c],errors="coerce")
    df=df.dropna(subset=["Open","Close"])
    if (df[["Open","Close"]] <= 0).any().any(): raise ValueError("Open and Close prices must be positive")
    return df
