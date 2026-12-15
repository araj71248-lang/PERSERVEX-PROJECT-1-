import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import pandas as pd
import numpy as np
from strategy import add_signals
from backtest import run_backtest,evaluate_train_test
from data import load_synthetic_prices


def test_supplied_dataset_schema_and_rows():
    df=load_synthetic_prices()
    assert len(df)==300
    assert {'Open','High','Low','Close','Volume'}.issubset(df.columns)


def test_next_observation_open_execution_and_ledger():
    idx=pd.date_range('2024-01-01',periods=4,freq='D')
    df=pd.DataFrame({'Open':[10.,11.,12.,13.],'Close':[10.,11.,12.,13.],
                     'Target':[1,0,0,0]},index=idx)
    result,metrics,trades=run_backtest(df,1000,10,365)
    assert result.iloc[0]['Action']=='HOLD'  # first close signal cannot fill same bar
    assert result.iloc[1]['Action']=='BUY'   # prior close signal fills next open
    assert result.iloc[2]['Action']=='SELL'
    assert (result['Cash']>=-1e-8).all()
    assert len(trades)==1
    assert metrics['Annualisation Periods']==365


def test_strategy_and_holdout():
    df=load_synthetic_prices()
    sig=add_signals(df,10,30)
    assert {'SMA_Short','SMA_Long','Signal','Target'}.issubset(sig.columns)
    out,metrics,trades=run_backtest(sig,10000,10,365)
    assert len(out)==300 and metrics['Initial Capital']==10000
    ev=evaluate_train_test(sig,200,100,10000,10,365)
    assert len(ev['full_result'])==300
    assert ev['train_rows']==200 and ev['test_rows']==100


def test_rejects_invalid_parameters():
    idx=pd.date_range('2024-01-01',periods=3)
    df=pd.DataFrame({'Open':[1,2,3],'Close':[1,2,3],'Target':[0,1,1]},index=idx)
    try: run_backtest(df,0)
    except ValueError: pass
    else: raise AssertionError('Expected invalid capital to fail')
