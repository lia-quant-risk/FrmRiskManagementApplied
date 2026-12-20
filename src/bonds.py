import numpy as np
from scipy.optimize import newton


# ---------------- 债券定价、YTM、久期、凸度、DV01 ----------------
def scipy_bond_ytm(cf, market_price, y_guess=0.03, tol=1e-6, maxiter=1000):
    """
    调用 scipy 内置牛顿法求解 YTM
    :param cf: 现金流数组
    :param market_price: 债券市价
    :param y_guess: 收益率初始猜测
    :param tol: 收敛精度
    :param maxiter: 最大迭代次数
    :return: ytm
    """
    cf = np.asarray(cf)
    if market_price <= 0 or np.all(cf <= 0):
        raise ValueError("市价、现金流输入不合理")
    
    def price_func(y):
        t_arr = np.arange(1, len(cf) + 1)
        df = (1 + y) ** t_arr
        return np.sum(cf / df) - market_price

    ytm = newton(price_func, x0=y_guess, tol=tol, maxiter=maxiter)
    return ytm


def bond_metrics(face, coupon, n, y, dy):
    """
    债券指标（YTM 固定，贴现使用同一个收益率）
    :param face: 面值
    :param coupon: 每期票息
    :param n: 付息期数
    :param y: 到期收益率 YTM
    :param dy: 收益率扰动幅度，用于泰勒近似
    :return: price, mac_dur, mod_dur, dv01, convexity, delta_p, p_approx
    """
    # 现金流：前 n-1 期票息，最后一期票息+本金
    cf = np.array([coupon] * (n - 1) + [coupon + face])
    t_arr = np.arange(1, n + 1)
    df = (1 + y) ** t_arr

    price = np.sum(cf / df)
    mac_dur = np.sum(cf * t_arr / df) / price
    mod_dur = mac_dur / (1 + y)
    dv01 = -mod_dur * price * 0.0001
    convexity = np.sum(cf * t_arr * (t_arr + 1) / df) / price / (1 + y) ** 2

    # 泰勒二阶近似价格变动
    delta_p = -mod_dur * price * dy + 0.5 * convexity * price * (dy ** 2)
    p_approx = price + delta_p

    return price, mac_dur, mod_dur, dv01, convexity, delta_p, p_approx


def effective_duration_convexity(cf, spot_rates, dy):
    """
    有效久期、有效凸度：基于即期利率曲线平行平移
    :param cf: 现金流数组，cf[t] 对应 t+1 期现金流
    :param spot_rates: 即期利率数组，与现金流时间一一对应
    :param dy: 曲线平移幅度（如 0.005 = 50bp）
    :return: p0, eff_dur, eff_conv, p_approx
    """
    cf = np.asarray(cf)
    spot_rates = np.asarray(spot_rates)
    if len(cf) != len(spot_rates):
        raise ValueError("现金流长度与即期利率长度不一致")
    
    t_arr = np.arange(1, len(cf) + 1)

    # 原始价格
    df0 = (1 + spot_rates) ** t_arr
    p0 = np.sum(cf / df0)

    # 曲线下移、上移
    spot_down = spot_rates - dy#允许负利率，但业务里按需增加拦截
    spot_up = spot_rates + dy
    df_down = (1 + spot_down) ** t_arr
    df_up = (1 + spot_up) ** t_arr

    p_minus = np.sum(cf / df_down)
    p_plus = np.sum(cf / df_up)

    eff_dur = (p_minus - p_plus) / (2 * dy * p0)
    eff_conv = (p_minus + p_plus - 2 * p0) / (dy ** 2 * p0)

    ret = -eff_dur * dy + 0.5 * eff_conv * dy ** 2
    p_approx = p0 * (1 + ret)

    return p0, eff_dur, eff_conv, p_approx
