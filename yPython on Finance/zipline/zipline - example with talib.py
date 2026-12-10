"""
y, zipline - example with talib.py, 2018.7.21
https://datascienceschool.net/view-notebook/d0959d5ebc2a4c2396a1d23bcea46a2c/
https://github.com/quantopian/zipline/blob/master/zipline/examples/dual_ema_talib.py
http://www.zipline.io/beginner-tutorial.html
http://www.zipline.io/bundles.html#ingesting-data-from-csv-files
https://www.youtube.com/watch?v=ZEULPvS_eeI
"""

import numpy as np
from talib import EMA
import zipline as zl
from zipline.api import order, record, symbol
from zipline.algorithm import TradingAlgorithm


def initialize(context):
    context.asset = symbol('AAPL')

    # To keep track of whether we invested in the stock or not
    context.invested = False


def handle_data(context, data):
    trailing_window = data.history(context.asset, 'price', 40, '1d')
    if trailing_window.isnull().values.any():
        return

    short_ema = EMA(trailing_window.values, timeperiod=20)
    long_ema = EMA(trailing_window.values, timeperiod=40)

    buy = False
    sell = False

    if (short_ema[-1] > long_ema[-1]) and not context.invested:
        order(context.asset, 100)
        context.invested = True
        buy = True

    elif (short_ema[-1] < long_ema[-1]) and context.invested:
        order(context.asset, -100)
        context.invested = False
        sell = True

    record(AAPL=data.current(context.asset, "price"),
           short_ema=short_ema[-1],
           long_ema=long_ema[-1],
           buy=buy,
           sell=sell)


algo = TradingAlgorithm(initialize=initialize, handle_data=handle_data)


# https://www.youtube.com/watch?v=ZEULPvS_eeI
import pandas as pd
import xarray as xr
import datetime as dt
import pytz

tickers = ['AAPL']

dfs = []
for ticker in tickers:
    df = pd.read_csv(r"..\fix_yahoo_finance (finance)\{}.csv".format(ticker.lower()),
                     index_col=0, parse_dates=['Date']).sort_index()
    df = df.rename(columns={
        'Open': 'open',
        'High': 'high',
        'Low': 'low',
        'Close': 'close',
        'Volume': 'volume',
        'Adj Close': 'price',
    })
    print(df.head(2))
    print(df.tail(2))
    dfs.append(xr.DataArray(df))

panel = xr.concat(dfs, dim=tickers)
panel = panel.to_pandas()
print(panel)

perf = zl.run_algorithm(start=dt.datetime(2017, 1, 1, 0, 0, 0, 0, pytz.utc),
                        end=dt.datetime(2017, 12, 29, 0, 0, 0, 0, pytz.utc),
                        initialize=initialize,
                        capital_base=100000,
                        handle_data=handle_data,
                        data=panel,
                        )
print(perf.head())

import matplotlib.pyplot as plt
from matplotlib import style

style.use('ggplot')

perf.portfolio_value.plot()
plt.show()


