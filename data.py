from datetime import datetime, timedelta, timezone
import requests
import pandas as pd

@__import__('streamlit').cache_data(ttl=60,show_spinner=False)
def fetch_btc(days=8):
    end=datetime.now(timezone.utc).replace(second=0,microsecond=0)-timedelta(minutes=2)
    start=end-timedelta(days=days)
    params={'symbols':'BTC/USD','timeframe':'1Min','start':start.isoformat(),
            'end':end.isoformat(),'limit':10000,'sort':'asc'}
    records=[]
    with requests.Session() as session:
        for _ in range(30):
            r=session.get('https://data.alpaca.markets/v1beta3/crypto/us/bars',params=params,timeout=25)
            if not r.ok: raise RuntimeError(f'Alpaca data error HTTP {r.status_code}: {r.text[:150]}')
            response=r.json(); records.extend(response.get('bars',{}).get('BTC/USD',[]))
            token=response.get('next_page_token')
            if not token: break
            params['page_token']=token
        else: raise RuntimeError('Too many data pages')
    if not records: raise RuntimeError('No Bitcoin data received')
    d=pd.DataFrame(records)
    d.index=pd.DatetimeIndex(pd.to_datetime(d['t'],utc=True))
    d=d.rename(columns={'o':'open','h':'high','l':'low','c':'close','v':'volume'})
    return d[['open','high','low','close','volume']].astype(float).sort_index().loc[lambda x:~x.index.duplicated()]
