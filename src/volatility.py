# volatility.py
import numpy as np
import pandas as pd
from arch import arch_model

def rolling_volatility(returns, window=252):
    """
    最简单：等权重滚动标准差
    :param returns: pd.Series 日收益率（小数）
    :param window: 窗口长度
    :return: pd.Series 日波动率
    """
    return returns.rolling(window=window).std()


def ewm_volatility(returns, span=252):
    """
    pandas 指数加权标准差，span 参数，默认 adjust=True
    注意：pandas `ewm.std` 是估计标准差，和 RiskMetrics 递归公式不是一回事
    不等同 RiskMetrics EWMA 递归公式，仅作基准参考
    """
    return returns.ewm(span=span).std()


def riskmetrics_ewma_vol(returns, alpha=0.06):
    """
    RiskMetrics 标准递归 EWMA（备用，FRM 教材公式）
    σ²_t = (1-α)σ²_{t-1} + α * r_{t-1}^2
    假设收益均值为 0
    :param returns: pd.Series 小数收益率
    :param alpha: 权重，RiskMetrics 常用 0.06
    :return: pd.Series 日波动率
    """
    r = returns.dropna()
    if len(r) < 2:
        raise ValueError("有效收益率样本太少")
    var = np.zeros_like(r, dtype=float)
    # 初值用样本方差更稳
    var[0] = r.var()
    for i in range(1, len(r)):
        var[i] = (1 - alpha) * var[i - 1] + alpha * r.iloc[i - 1] ** 2
    vol = pd.Series(np.sqrt(var), index=r.index)
    return vol


def garch11_volatility(returns):
    """
    GARCH(1,1) 拟合，返回条件波动率序列
    :param returns: pd.Series 收益率（小数）
    :return: cond_vol(小数波动率), fit_result
    :return: 拟合得到的条件波动率序列
    """
    # mean="Zero" 对应风险建模常用假设：均值为0
    r = returns.dropna()
    if len(r) < 30:
        raise ValueError("GARCH 拟合样本不足")
    # arch 库习惯百分比收益率
    am = arch_model(r * 100, vol="Garch", p=1, q=1, mean="Zero")
    res = am.fit(disp="off")
    # 转回小数尺度波动率
    cond_vol = res.conditional_volatility / 100
    return cond_vol, res
