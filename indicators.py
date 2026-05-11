import pandas as pd
import yfinance as yf
import numpy as np

# 1. 获取并清洗数据
df = yf.download("NVDA", start="2023-01-01")
if isinstance(df.columns, pd.MultiIndex):
    df.columns = df.columns.get_level_values(0)
df.index = pd.to_datetime(df.index).tz_localize(None)

# 确保数据按时间正序排列（过去的在上面，现在的在下面）
df.sort_index(inplace=True) 

print("原始数据前3行：")
print(df[['Close']].head(3))



# --- 1. EMA (指数移动平均线) ---
# span=20 表示 20日跨度，adjust=False 是量化界的标准计算方式
df['EMA_20'] = df['Close'].ewm(span=20, adjust=False).mean()

print("\n加入 EMA 后的数据：")
print(df[['Close', 'EMA_20']].tail())



# --- 2. 布林带 (Bollinger Bands) ---
window = 20
multiplier = 2

# 计算中轨 (20日均线)
df['BB_Mid'] = df['Close'].rolling(window=window).mean()

# 计算 20日标准差 (反映波动率)
df['BB_Std'] = df['Close'].rolling(window=window).std()

# 计算上下轨 (Pandas 支持直接对整列进行数学运算)
df['BB_Upper'] = df['BB_Mid'] + (multiplier * df['BB_Std'])
df['BB_Lower'] = df['BB_Mid'] - (multiplier * df['BB_Std'])

print("\n加入 布林带 后的数据：")
print(df[['Close', 'BB_Lower', 'BB_Mid', 'BB_Upper']].tail())



rsi_window = 14

delta = df['Close'].diff(1)
gain = pd.Series(np.where(delta>0,delta,0),index = df.index)

loss = pd.Series(np.where(delta<0,-delta,0),index = df.index)

avg_gain = gain.ewm(alpha=1/rsi_window,min_periods=rsi_window,adjust=False).mean()
avg_loss = loss.ewm(alpha=1/rsi_window,min_periods=rsi_window,adjust=False).mean()

rs = avg_gain/(avg_loss+1e-10)
df['RSI_14'] = 100-(100/(1+rs))

print("\n 加入RSI后的数据")
print(df[["Close",'RSI_14']].tail())