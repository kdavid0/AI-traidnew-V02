# Bitcoin 1-Minute Buy/Sell Simulator

A **research-only**, long-only BTC/USD backtest starting with $1,000. The classifier decides BUY or SELL every completed one-minute candle. BUY targets all-in Bitcoin, SELL targets all-in USD cash. A repeated decision while already in the target position produces HOLD rather than a redundant trade. Orders are simulated at the next minute's opening price, with adjustable fee/slippage. No live orders are placed.

## Deploy to GitHub + Streamlit
Extract the ZIP and upload these files into your repository root: `app.py`, `data.py`, `simulator.py`, `requirements.txt`, `README.md`. Replace existing files of the same names. Streamlit entrypoint stays `app.py`. Old `engine.py`, `tracker.py`, and `bitcoin_data.py` can remain but are unused.

This app fetches public Alpaca crypto 1-minute historical bars; it does not need Alpaca paper API keys. Leave any existing Streamlit secrets private.

## Method and limitations
- Feature engineering uses past/current completed candle only (returns, volume, volatility, moving-average gaps).
- Target: whether the next one-minute close is higher than the current close.
- First 70% of recent bars used to train; last 30% held out for simulation; no shuffling.
- Prediction at minute t executes at the OPEN of minute t+1. No look-ahead price used for the trade decision.
- 100% long or 100% cash, no shorts, no leverage, no fractional lot constraints. Ending balance includes estimated liquidation fee/slippage if BTC remains.
- Cost defaults: 10 bps fee + 5 bps slippage **per side**, illustrative only, not Alpaca's actual fee schedule.
- Comparison to buy-and-hold BTC over test period; no taxes, market impact, order-book spread or funding costs.
- Dashboard refreshes each minute but recomputes a **historical** simulation, not a durable live trading account. Do not interpret it as live paper-trading P&L.
- Model retrains on a moving window and may overfit. Accuracy alone does not imply profitability. No profitability guarantees.
