# indicators.py
import pandas as pd
import numpy as np

def calculate_metrics(df):
    """
    输入从 yfinance 下载的原始 DataFrame
    返回一个清洗干净并包含 EMA, Bollinger Bands, RSI 的 DataFrame
    """
    # 1. 数据清洗 (处理你之前遇到的多级表头问题)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    
    # 统一时间格式，去掉时区，确保列名不重复
    df.index = pd.to_datetime(df.index).tz_localize(None)
    df = df.loc[:, ~df.columns.duplicated()]

    # 2. 计算 EMA (20日)
    df['EMA_20'] = df['Close'].ewm(span=20, adjust=False).mean()

    # 3. 计算布林带 (Bollinger Bands)
    df['BB_Mid'] = df['Close'].rolling(window=20).mean()
    df['BB_Std'] = df['Close'].rolling(window=20).std()
    df['BB_Upper'] = df['BB_Mid'] + (2 * df['BB_Std'])
    df['BB_Lower'] = df['BB_Mid'] - (2 * df['BB_Std'])

    # 4. 计算 RSI (14日)
    delta = df['Close'].diff(1)
    gain = pd.Series(np.where(delta > 0, delta, 0), index=df.index)
    loss = pd.Series(np.where(delta < 0, -delta, 0), index=df.index)
    avg_gain = gain.ewm(alpha=1/14, min_periods=14, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1/14, min_periods=14, adjust=False).mean()
    rs = avg_gain / (avg_loss + 1e-10)
    df['RSI_14'] = 100 - (100 / (1 + rs))

    return df