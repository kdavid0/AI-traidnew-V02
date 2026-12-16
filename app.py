import streamlit as st
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh
from data import fetch_btc
from simulator import simulate

st.set_page_config(page_title='Bitcoin 1-Minute Trading Simulator',page_icon='₿',layout='wide')
st.title('₿ Bitcoin: Buy or Sell Every Minute')
st.caption('Hypothetical $1,000 long-only paper simulation. Decisions every completed minute, no real orders.')
with st.sidebar:
    initial=st.number_input('Starting deposit (USD)',min_value=100.,max_value=1000000.,value=1000.,step=100.)
    days=st.slider('Recent history (days)',3,12,8)
    cutoff=st.slider('BUY probability threshold (%)',40,70,50)/100
    fee=st.number_input('Estimated fee per side (basis points)',0.,100.,10.,1.)
    slip=st.number_input('Estimated slippage per side (basis points)',0.,100.,5.,1.)
    auto=st.toggle('Refresh every 60 seconds',value=True)
    st.button('Refresh now')
if auto: st_autorefresh(interval=60000,key='minute_refresh')
try:
    raw=fetch_btc(days)
    metrics,log,test=simulate(raw,initial,fee,slip,cutoff)
except Exception as e:
    st.error(f'Unable to run simulation: {e}')
    st.stop()
st.warning('This is a historical OUT-OF-SAMPLE simulation, not live paper execution. The model trains on the first 70% of recent bars, then decides on the last 30%. No trades are sent to Alpaca.')
a,b,c,d=st.columns(4)
a.metric('Starting cash',f'${metrics["initial"]:,.2f}')
b.metric('Ending liquidation value',f'${metrics["ending"]:,.2f}',f'{metrics["return_pct"]:+.2%}')
c.metric('Buy-and-hold benchmark',f'${metrics["buy_hold_end"]:,.2f}',f'{metrics["buy_hold_pct"]:+.2%}')
d.metric('Executed transactions',metrics['trades'])
st.info(f'Latest completed bar: **{metrics["latest_bar"]}** UTC · Model decision: **{metrics["latest_decision"]}** · P(next minute up): **{metrics["latest_probability"]:.1%}**. Decisions are not necessarily executed when already holding the target position.')
fig=go.Figure()
fig.add_trace(go.Scatter(x=log.execution_time,y=log.equity,mode='lines',name='Model equity (marked to market)'))
fig.update_layout(title='Simulated account value',xaxis_title='UTC',yaxis_title='USD',height=380)
st.plotly_chart(fig,use_container_width=True)
a,b,c=st.columns(3)
a.metric('Out-of-sample direction accuracy',f'{metrics["accuracy"]:.1%}')
b.metric('ROC AUC',f'{metrics["auc"]:.3f}' if metrics['auc'] is not None else 'N/A')
c.metric('Maximum drawdown',f'{metrics["max_drawdown"]:.2%}')
st.caption(f'Test window: {metrics["test_start"]} to {metrics["test_end"]}. A BUY decision targets 100% BTC; SELL targets 100% cash. Repeated same-side decisions do not generate redundant transactions. Orders are modeled at the NEXT minute open, with estimated fees and slippage. Gaps are skipped. No leverage or shorting.')
st.subheader('Minute-by-minute decisions')
st.dataframe(log.sort_values('decision_time',ascending=False),use_container_width=True)
st.download_button('Download minute decisions CSV',log.to_csv(index=False),file_name='bitcoin_minute_decisions.csv',mime='text/csv')
st.caption('Retraining every refresh makes the displayed simulation change as the rolling history changes. Results are not a persistent forward-trading record. Real exchange spreads, liquidity and execution latency can make results worse.')
