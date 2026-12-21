import numpy as np
import pandas as pd
from scipy.stats import norm, chi2


# ---------------- 风险计量模块：VaR、ES、回测 ----------------

def var_es_historical(returns, conf_level=0.95):
    """
    历史模拟法 VaR、ES
    :param returns: 收益率序列，小数
    :param conf_level: 置信水平，默认 0.95
    :return: var, es
    """
    loss = -np.array(returns)
    loss = loss[~np.isnan(loss)]
    if len(loss) < 2:
        raise ValueError("有效样本不足")
    sorted_loss = np.sort(loss)
    p_tail = 1 - conf_level
    idx = int(len(sorted_loss) * p_tail)
    var = sorted_loss[idx]
    es = np.mean(sorted_loss[sorted_loss > var])
    return var, es


def var_es_param_normal(mean_r, std_r, conf_level=0.95):
    """
    参数法（正态解析）VaR、ES，FRM 标准
    :param mean_r: 日收益均值
    :param std_r: 日收益标准差
    :param conf_level: 置信水平
    :return: var, es
    """
    if std_r <= 0:
        raise ValueError("标准差必须大于 0")
    z = norm.ppf(1 - conf_level)
    var = -(mean_r + z * std_r)
    es = -mean_r + std_r * norm.pdf(z) / (1 - conf_level)
    return var, es

def rolling_hist_var_es(returns, window=252, conf_level=0.95):
    """
    滚动窗口历史模拟法 VaR & ES
    适用场景：时间序列逐期风险监控，每期只用最近 window 个历史收益率
    原理：每个窗口内把收益率转为损失，排序取分位数得到 VaR，尾部平均得到 ES
    :param returns: 收益率序列，pd.Series，小数形式
    :param window: 滚动窗口长度，默认 252 交易日
    :param conf_level: 置信水平，如 0.95
    :return: var_roll, es_roll 两个序列，位置不足窗口长度处为 NaN
    """
    p_tail = 1 - conf_level

    def calc_var(arr):
        loss = -arr
        loss_sort = np.sort(loss)
        idx = int(len(loss_sort) * p_tail)
        return loss_sort[idx]

    def calc_es(arr):
        loss = -arr
        loss_sort = np.sort(loss)
        idx = int(len(loss_sort) * p_tail)
        var = loss_sort[idx]
        tail = loss_sort[loss_sort >= var]
        return np.mean(tail)

    var_roll = returns.rolling(window=window).apply(calc_var, raw=True)
    es_roll = returns.rolling(window=window).apply(calc_es, raw=True)
    return var_roll, es_roll


def mc_normal_var_es(mean_r, std_r, n_sim=100000, conf_level=0.95, seed=42):
    """
    蒙特卡洛正态假设 VaR / ES
    适用场景：和解析参数法对照，模拟收益分布再取尾部风险
    假设：日收益率服从正态分布
    :param mean_r: 日收益率均值
    :param std_r: 日收益率标准差
    :param n_sim: 模拟路径数量
    :param conf_level: 置信水平
    :param seed: 随机种子固定，结果可复现
    :return: var, es
    """
    if std_r <= 0:
        raise ValueError("标准差必须大于 0")
    np.random.seed(seed)
    # 生成模拟收益率
    sim_ret = np.random.normal(loc=mean_r, scale=std_r, size=n_sim)
    loss = -sim_ret
    loss_sort = np.sort(loss)
    p_tail = 1 - conf_level
    idx = int(n_sim * p_tail)
    var = loss_sort[idx]
    tail = loss_sort[loss_sort >= var]
    es = np.mean(tail)
    return var, es


def kupiec_test(loss_series, var_series, p_tail=0.05):
    """
    Kupiec POF 比例失败检验，VaR 回测（FRM）
    原假设 H0：突破概率等于理论尾部概率 p_tail，模型正确
    突破定义：实际损失 > VaR
    :param loss_series: 损失序列，-收益率
    :param var_series: 对应每期 VaR 序列
    :param p_tail: 理论尾部概率，95%置信则为 0.05
    :return: dict: total_obs, n_viol, viol_rate, lr_stat, p_value, conclusion
    """
    # 对齐，剔除 NaN

    df = pd.DataFrame({"loss": loss_series, "var": var_series}).dropna()
    loss = df["loss"]
    var_seq = df["var"]


    T = len(loss)
    if T == 0:
        raise ValueError("没有有效的观测数据")
    # 标记突破
    violation = loss > var_seq
    N = np.sum(violation)
    p_obs = N / T
    # 似然比 LR 统计量
    if N == 0:
        lr = -2 * (T * np.log(1 - p_tail))
    elif N == T:
        lr = -2 * (N * np.log(p_tail))
    else:
        lr = -2 * (
            N * np.log(p_tail / p_obs)
            + (T - N) * np.log((1 - p_tail) / (1 - p_obs))
        )
    # 自由度 1 的卡方分布求 p 值
    p_val = 1 - chi2.cdf(lr, df=1)

    if p_val > 0.05:
        conclusion = "回测通过：不能拒绝原假设，突破数量和预期无显著差异"
    else:
        conclusion = "回测拒绝：突破数量显著偏离理论值，VaR 模型有偏差"

    out = {
        "total_obs": T,
        "n_viol": N,
        "viol_rate": p_obs,
        "lr_stat": lr,
        "p_value": p_val,
        "conclusion": conclusion
    }
    return out