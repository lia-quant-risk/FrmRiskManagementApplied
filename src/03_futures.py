import numpy as np

# ---------------- 远期、期货、对冲、互换定价估值 ----------------
def forward_price(S0, K, r, T, u=0, d=0, y=0, l=0):
    """
    通用连续复利远期定价
    :param S0: 现货价格
    :param K: 交割价格
    :param r: 无风险连续复利利率
    :param T: 期限，单位：年
    :param u: 仓储成本率（连续）
    :param d: 红利/票息收益率（连续）
    :param y: 便利收益率（连续）
    :param l: 租赁利率（连续）
    :return: F0 远期理论价格, f 远期合约多头价值
    """
    F0 = S0 * np.exp((r + u - d - y - l) * T)
    f = (F0 - K) * np.exp(-r * T)
    return F0, f


def basis(S, F):
    """
    基差 = 现货价格 - 期货价格
    :param S: 现货价格
    :param F: 期货价格
    :return: basis 基差
    """
    return S - F


def hedge_ratio(rho, sigma_s, sigma_f, q_spot, q_future):
    """
    最优对冲比率 & 最优对冲份数
    :param rho: 现货与期货收益率相关系数
    :param sigma_s: 现货收益率波动率
    :param sigma_f: 期货收益率波动率
    :param q_spot: 现货头寸规模
    :param q_future: 单份期货合约规模
    :return: h_star 最优对冲比率, n_star 需要的期货合约数量
    """
    if np.isclose(sigma_f, 0):
        raise ValueError("期货波动率不能为 0")
    h_star = rho * sigma_s / sigma_f
    n_star = h_star * q_spot / q_future
    return h_star, n_star


def swap_val_receive_float(fixed_rate, float_rates, notional, r_list, t_list):
    """
    利率互换估值：多头 = 收浮动、付固定
    :param fixed_rate: 固定端利率
    :param float_rates: 浮动端各期利率数组
    :param notional: 名义本金
    :param r_list: 各期连续贴现利率数组
    :param t_list: 各现金流对应的时间（年）数组
    :return: swap_value 互换合约价值

    FRM 标准：浮动端等价于浮动债券，固定端是固定票息债券
    float_rates[0] 为下一期浮动利率；t_list 为现金流时间
    :return: swap_value 互换价值
    """
    df = np.exp(-np.array(r_list) * np.array(t_list))
    # 固定债券价值
    v_fixed = notional * np.sum(fixed_rate * df) + notional * df[-1]
    # 浮动债券：下一期票息 + 本金贴现
    v_float = notional * (1 + float_rates[0]) * df[0]
    swap_value = v_float - v_fixed
    return swap_value


def currency_swap_val_receive_fx(fixed_dom, fixed_fx,
                                  notional_fx, notional_dom,
                                  r_fx_list, r_dom_list, spot, t_list):
    """
    货币互换估值：多头 = 收外币固定利息、付本币固定利息
    :param fixed_dom: 本币固定利率
    :param fixed_fx: 外币固定利率
    :param notional_fx: 外币名义本金
    :param notional_dom: 本币名义本金
    :param r_fx_list: 外币贴现利率数组
    :param r_dom_list: 本币贴现利率数组
    :param spot: 即期汇率（1外币 = spot 本币）
    :param t_list: 各现金流时间（年）数组
    :return: swap_value 以本币计价的互换价值
    """
    df_fx = np.exp(-np.array(r_fx_list) * np.array(t_list))
    df_dom = np.exp(-np.array(r_dom_list) * np.array(t_list))

    v_fx = np.sum(fixed_fx * notional_fx * df_fx) + notional_fx * df_fx[-1]
    v_dom = np.sum(fixed_dom * notional_dom * df_dom) + notional_dom * df_dom[-1]

    swap_value = v_fx * spot - v_dom
    return swap_value
