import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

from indicators import calculate_metrics

st.set_page_config(page_title='量化策略平台v1.0',layout='wide')
st.title('量化分析')

ticker = st.sidebar.text_input('股票代码',"NVDA")
start_date = st.sidebar.date_input("开始时间",pd.to_datetime('2025-01-01'))


@st.cache_data
def get_data_and_calc(symbol,start):
    raw_df = yf.download(symbol,start=start)
    if raw_df.empty:
        return None

    processed = calculate_metrics(raw_df)
    return processed

df = get_data_and_calc(ticker, start_date)
if df is not None:
    st.subheader(f"📈 {ticker} 主图指标 (EMA & Bollinger)")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.index, y=df['Close'], name='收盘价'))
    fig.add_trace(go.Scatter(x=df.index, y=df['EMA_20'], name='EMA_20', line=dict(dash='dot')))
    fig.add_trace(go.Scatter(x=df.index, y=df['BB_Upper'], name='布林上轨', line=dict(color='rgba(255,255,255,0.3)')))
    fig.add_trace(go.Scatter(x=df.index, y=df['BB_Lower'], name='布林下轨', line=dict(color='rgba(255,255,255,0.3)'), fill='tonexty'))
    fig.update_layout(template="plotly_dark", height=500)
    st.plotly_chart(fig, use_container_width=True)
    
    st.subheader("🌙 RSI 强弱指标")
    st.line_chart(df['RSI_14'])
else:
    st.error("获取数据失败，请检查网络或代码。")