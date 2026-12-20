import numpy as np
from scipy.stats import norm
from scipy.optimize import fsolve
from scipy.interpolate import griddata


# ---------------- 期权定价、希腊字母、隐含波动率、波动率曲面 ----------------
def black_scholes_call(S, K, T, r, sigma):
    """
    Black-Scholes 股票期权定价 + 希腊字母
    :param S: 标的现价
    :param K: 行权价
    :param T: 到期时间（年）
    :param r: 连续复利无风险利率
    :param sigma: 年化波动率
    :return: call_price, put_price, delta, gamma, vega, theta, rho
    #vega、rho除以 100、theta除以 252 属于展示缩放约定
    """
    if T <= 0 or sigma <= 0:
        raise ValueError("T 和 sigma 必须大于 0")
    
    d1 = (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)

    call_price = S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    put_price = K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)

    delta = norm.cdf(d1)
    gamma = norm.pdf(d1) / (sigma * np.sqrt(T))
    vega = norm.pdf(d1) * np.sqrt(T) / 100
    theta = (-norm.pdf(d1) * sigma / (2 * np.sqrt(T))
             - r * K * np.exp(-r * T) * norm.cdf(d2)) / 252
    rho = K * T * np.exp(-r * T) * norm.cdf(d2) / 100

    return call_price, put_price, delta, gamma, vega, theta, rho


def iv_stock_call(S, K, r, T, market_price):
    """
    股票看涨期权隐含波动率（BS 模型）
    :param S: 标的现价
    :param K: 行权价
    :param r: 连续复利无风险利率
    :param T: 到期时间（年）
    :param market_price: 期权市场价格
    :return: 隐含波动率
    """
    def objective(sigma):
        return black_scholes_call(S, K, T, r, sigma)[0] - market_price
    iv = fsolve(objective, x0=0.2)[0]
    if iv < 0:
        raise RuntimeError("隐含波动率求解为负，市场价格异常")
    return iv


def black76(F, K, r, T, sigma, opt_type="call"):
    """
    Black76 期货期权定价
    :param F: 期货价格
    :param K: 行权价
    :param r: 连续复利无风险利率
    :param T: 到期时间（年）
    :param sigma: 期货年化波动率
    :param opt_type: "call" / "put"
    :return: 期权价格
    """
    if T <= 0 or sigma <= 0:
        raise ValueError("T 和 sigma 必须大于 0")
    
    d1 = (np.log(F / K) + 0.5 * sigma ** 2 * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    discount = np.exp(-r * T)

    if opt_type == "call":
        return discount * (F * norm.cdf(d1) - K * norm.cdf(d2))
    else:
        return discount * (K * norm.cdf(-d2) - F * norm.cdf(-d1))


def iv_black76(F, K, r, T, market_px, opt_type="call"):
    """
    期货期权隐含波动率（Black76）
    :param F: 期货价格
    :param K: 行权价
    :param r: 连续复利无风险利率
    :param T: 到期时间（年）
    :param market_px: 期权市场报价
    :param opt_type: "call" / "put"
    :return: 隐含波动率
    """
    def objective(sigma):
        return black76(F, K, r, T, sigma, opt_type) - market_px
    iv = fsolve(objective, x0=0.2)[0]
    return iv


def build_vol_surface(market_data):
    """
    由期权行情批量计算隐含波动率，构成波动率曲面原始点
    :param market_data: list，每条为 (F, K, r, T, px, opt_type)
    :return: t_arr, k_arr, iv_arr 到期时间、行权价、隐含波动率数组
    """
    t_list = []
    k_list = []
    iv_list = []
    for F, K, r, T, px, opt_type in market_data:
        iv = iv_black76(F, K, r, T, px, opt_type)
        t_list.append(T)
        k_list.append(K)
        iv_list.append(iv)
    return np.array(t_list), np.array(k_list), np.array(iv_list)


def query_vol_interp(t_points, k_points, iv_points, T_query, K_query):
    """
    对波动率曲面线性插值，查询指定 (T, K) 的隐含波动率
    :param t_points: 已计算点的到期时间数组
    :param k_points: 已计算点的行权价数组
    :param iv_points: 对应的隐含波动率数组
    :param T_query: 目标到期时间
    :param K_query: 目标行权价
    :return: 插值得到的隐含波动率
    """
    iv_interp = griddata((t_points, k_points), iv_points, (T_query, K_query), method="linear")
    if np.isnan(iv_interp):
        print("警告：查询点在数据范围之外，无法线性插值")
        
    return griddata((t_points, k_points), iv_points, (T_query, K_query), method="linear")
 