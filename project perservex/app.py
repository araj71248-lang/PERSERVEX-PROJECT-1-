from __future__ import annotations
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from data import download_prices, load_synthetic_prices
from strategy import add_signals
from backtest import run_backtest, evaluate_train_test

ROOT=Path(__file__).parent
CONFIG=json.loads((ROOT/"strategy_config.json").read_text(encoding="utf-8"))
st.set_page_config(page_title="Perservex Quant Strategy Lab v2.0",page_icon="📈",layout="wide")
st.title("📈 Perservex Quant Strategy Lab")
st.caption("Version 2.0 | Dual SMA crossover | Research and educational backtesting")
with st.sidebar:
    st.header("Data source")
    source=st.radio("Choose input",["Perservex synthetic dataset","Yahoo Finance"],index=0)
    if source=="Yahoo Finance":
        ticker=st.text_input("Yahoo Finance ticker","RELIANCE.NS").strip().upper()
        start=st.date_input("Start date",value=pd.Timestamp("2018-01-01").date())
        end=st.date_input("End date",value=pd.Timestamp.today().date())
    st.header("Strategy settings")
    short=st.number_input("Short SMA window",1,200,int(CONFIG["short_window"]))
    long=st.number_input("Long SMA window",2,400,int(CONFIG["long_window"]))
    capital=st.number_input("Initial capital",min_value=100.0,value=float(CONFIG["initial_cash_usd"]),step=1000.0)
    cost=st.number_input("Transaction cost (bps per side)",0.0,500.0,float(CONFIG["cost_bps_each_side"]),1.0)
    periods=365 if source=="Perservex synthetic dataset" else 252
    st.caption(f"Annualisation: {periods} periods/year")
    run=st.button("Run full backtest",type="primary",use_container_width=True)
    split=st.button("Run 200 / 100 holdout evaluation",use_container_width=True)
if short>=long:
    st.error("Short SMA must be smaller than long SMA."); st.stop()

def get_data():
    if source=="Perservex synthetic dataset":
        return load_synthetic_prices(),"Perservex supplied synthetic practice data"
    if end<=start: raise ValueError("End date must be after start date")
    return download_prices(ticker,str(start),str(end+pd.Timedelta(days=1))),f"Yahoo Finance adjusted daily data: {ticker}"

if run or split:
    try:
        with st.spinner("Loading data and running the cash/share-ledger simulation..."):
            raw,source_label=get_data()
            signalled=add_signals(raw,int(short),int(long))
            if split:
                if len(signalled)!=300:
                    st.error(f"The official holdout split requires exactly 300 observations; this dataset has {len(signalled)}. Use the supplied Perservex dataset or select 300 Yahoo rows.")
                else:
                    ev=evaluate_train_test(signalled,200,100,float(capital),float(cost),periods)
                    st.success(f"Holdout evaluation completed: 200 training observations and 100 testing observations. Source: {source_label}")
                    a,b=st.columns(2)
                    for col,title,key in [(a,"Training", "train_metrics"),(b,"Out-of-sample test","test_metrics")]:
                        col.subheader(title)
                        for k in ["Total Return","CAGR","Sharpe Ratio","Maximum Drawdown","Buy & Hold Return","Closed Trades","Win Rate"]:
                            v=ev[key][k]; col.metric(k,"N/A" if v is None else (f"{v:.2%}" if isinstance(v,float) and abs(v)<10 and k not in ["Sharpe Ratio"] else (f"{v:.2f}" if isinstance(v,float) else str(v))))
                    st.subheader("Full sample equity with train/test boundary")
                    fig,ax=plt.subplots(figsize=(11,4)); ax.plot(ev["full_result"].index,ev["full_result"]["Equity"],label="Strategy"); ax.plot(ev["full_result"].index,ev["full_result"]["BuyHold Equity"],label="Buy & hold"); ax.axvline(ev["full_result"].index[200],ls="--",label="Test begins"); ax.legend(); ax.grid(alpha=.25); st.pyplot(fig); plt.close(fig)
                    st.dataframe(pd.DataFrame({"Training":ev["train_metrics"],"Test":ev["test_metrics"]}),use_container_width=True)
                    st.download_button("Download holdout metrics CSV",pd.DataFrame({"Training":ev["train_metrics"],"Test":ev["test_metrics"]}).to_csv().encode(),"holdout_metrics.csv","text/csv")
            else:
                result,metrics,trades=run_backtest(signalled,float(capital),float(cost),periods)
                st.success(f"Backtest completed: {len(result)} observations | {source_label}")
                st.info("Synthetic dataset: all prices and resulting performance are simulated practice inputs, not actual security prices or investment evidence." if source.startswith("Perservex") else "Yahoo Finance adjusted historical observations. Vendor data can be revised; record retrieval date and ticker in your report.")
                cards=st.columns(4)
                for col,(label,key,pct) in zip(cards,[("Total return","Total Return",True),("CAGR","CAGR",True),("Sharpe ratio","Sharpe Ratio",False),("Maximum drawdown","Maximum Drawdown",True)]):
                    val=metrics[key]; col.metric(label,"N/A" if val is None else (f"{val:.2%}" if pct else f"{val:.2f}"))
                st.subheader("Equity curve")
                fig,ax=plt.subplots(figsize=(11,4)); ax.plot(result.index,result["Equity"],label="Strategy"); ax.plot(result.index,result["BuyHold Equity"],label="Buy & hold"); ax.set_ylabel("Portfolio value"); ax.legend(); ax.grid(alpha=.25); st.pyplot(fig); plt.close(fig)
                st.subheader("Drawdown")
                fig,ax=plt.subplots(figsize=(11,3)); ax.fill_between(result.index,result["Drawdown"]*100,0); ax.set_ylabel("Drawdown (%)"); ax.grid(alpha=.25); st.pyplot(fig); plt.close(fig)
                st.subheader("Price and moving averages")
                fig,ax=plt.subplots(figsize=(11,4)); ax.plot(signalled.index,signalled["Close"],label="Close",alpha=.7); ax.plot(signalled.index,signalled["SMA_Short"],label=f"SMA {short}"); ax.plot(signalled.index,signalled["SMA_Long"],label=f"SMA {long}"); ax.scatter(signalled.index[signalled.Signal==1],signalled.loc[signalled.Signal==1,"Close"],marker="^",label="Golden cross"); ax.scatter(signalled.index[signalled.Signal==-1],signalled.loc[signalled.Signal==-1,"Close"],marker="v",label="Death cross"); ax.legend(); ax.grid(alpha=.25); st.pyplot(fig); plt.close(fig)
                st.subheader("Performance metrics"); st.dataframe(pd.DataFrame([metrics]).T.rename(columns={0:"Value"}),use_container_width=True)
                st.subheader("Cash / share ledger"); st.dataframe(result,use_container_width=True)
                st.subheader("Closed trades"); st.dataframe(trades,use_container_width=True)
                st.download_button("Download backtest ledger CSV",result.to_csv().encode(),"backtest_ledger.csv","text/csv")
                st.download_button("Download trade log CSV",trades.to_csv(index=False).encode(),"trade_log.csv","text/csv")
    except Exception as exc: st.exception(exc)
else:
    st.markdown("### Strategy rules\n- Golden cross: SMA short moves above SMA long; a long entry is queued.\n- Death cross: SMA short moves below SMA long; an exit is queued.\n- Signal is observed at close *t* and filled at open *t+1*.\n- Position is long or cash; fractional shares are used for reproducibility.\n- Fees are charged on each buy/sell notional; no negative cash is permitted.")
    st.info("Default settings match Perservex's supplied configuration: SMA 10/30, $10,000 starting capital, 10 bps per side, and 200/100 train-test split.")
st.divider(); st.caption("Educational research only. Synthetic practice data are not market observations. Yahoo Finance data are historical and not forecasts. This application does not place trades.")
