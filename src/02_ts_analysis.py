# src/indicator_calc/ts_analysis.py
"""
FRM 时序分析模块
适用场景：价格、收益率、模型残差的平稳性、自相关、异方差诊断
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.diagnostic import acorr_ljungbox, het_arch
from statsmodels.tsa.stattools import adfuller, acf
from scipy.stats import jarque_bera
import matplotlib.pyplot as plt


def adf_test(series: pd.Series, autolag: str = "AIC") -> dict:
    """
    ADF 单位根检验
    调用时机：
    原始价格序列 → 判断是否平稳；
    协整分析时对回归残差检验；
    时序建模前判断是否需要差分
    返回：统计量、p值、滞后阶数、有效样本、临界值、信息准则
    """
    series = series.dropna()
    if len(series) < 20:
        raise ValueError("ADF 检验样本过少，建议不少于 20 个观测")
    res = adfuller(series, autolag=autolag, result_object=False)
    adf_stat, p_val, usedlag, nobs, critical_vals, icbest = res
    return {
        "adf_stat": adf_stat,
        "p_value": p_val,
        "usedlag": usedlag,
        "nobs": nobs,
        "critical_values": critical_vals,
        "icbest": icbest
    }


def calc_acf(series: pd.Series, nlags: int = 20) -> np.ndarray:
    """
    自相关系数 ACF
    调用时机：时序建模前看序列自相关；残差诊断看信息是否被提取干净
    """
    series = series.dropna()
    if len(series) <= nlags:
        raise ValueError("序列长度必须大于 nlags")
    return acf(series, nlags=nlags)


def residual_diagnose(res: pd.Series, lags: list = [5, 10, 20]) -> None:
    """
    模型残差全套诊断：
    1. Ljung‑Box：残差自相关检验
    2. ARCH LM：检验ARCH效应（波动率聚集）
    3. Jarque‑Bera：残差正态性
    4. ADF：仅协整场景解读
    5. 绘图：残差时序、ACF、QQ图
    调用时机：OLS / ARIMA 等模型拟合完成后，检验模型假设是否成立
    res:residual残差
    """
    min_req = max(lags) + 5
    if len(res) < min_req:
        print(f"样本量 {len(res)}，小于最低要求 {min_req}，终止诊断\n")
        return
    
    print("===== 1. Ljung-Box 残差自相关检验 =====")
    lb_df = acorr_ljungbox(res, lags=lags, return_df=True)
    print(lb_df, "\n")

    print("===== 2. ARCH 效应检验（波动率聚集） =====")
    lm_stat, lm_pval, f_stat, f_pval = het_arch(res ** 2)
    print(f"LM stat: {lm_stat:.4f}, LM p-value: {lm_pval:.4f}")
    print(f"F  stat: {f_stat:.4f}, F p-value: {f_pval:.4f}\n")

    print("===== 3. Jarque‑Bera 残差正态性检验 =====")
    jb_stat, jb_p = jarque_bera(res)
    print(f"JB stat: {jb_stat:.4f}, p-value: {jb_p:.4f}\n")

    print("===== 4. ADF 单位根检验（协整场景才解释） =====")
    adf_out = adf_test(res)
    print(f"ADF stat: {adf_out['adf_stat']:.4f}, p-value: {adf_out['p_value']:.4f}\n")

    print("===== 5. 绘图：残差时序、ACF、QQ图 =====")
    fig, axes = plt.subplots(3, 1, figsize=(10, 9))
    axes[0].plot(res)
    axes[0].set_title("Residual Time Series")

    sm.graphics.tsa.plot_acf(res, lags=20, ax=axes[1])
    axes[1].set_title("ACF of Residual")

    sm.qqplot(res, line="45", ax=axes[2])
    axes[2].set_title("QQ Plot of Residual")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    # 模块自测示例
    np.random.seed(42)
    test_series = pd.Series(np.random.normal(0, 1, 200))

    print("-------- ADF 检验 --------")
    adf_result = adf_test(test_series)
    print(f"ADF stat: {adf_result['adf_stat']:.4f}, p: {adf_result['p_value']:.4f}")
    print(f"1% 临界值: {adf_result['critical_values']['1%']:.4f}")
    print(f"5% 临界值: {adf_result['critical_values']['5%']:.4f}")
    print(f"10% 临界值: {adf_result['critical_values']['10%']:.4f}")

    acf_vals = calc_acf(test_series, nlags=5)
    print(f"\n前 5 阶 ACF：{np.round(acf_vals, 4)}")

    # 构造简单 OLS 用来演示残差诊断
    x_test = pd.Series(np.random.normal(0, 1, 200))
    y_test = pd.Series(np.random.normal(0, 1, 200))
    X_test = sm.add_constant(x_test)
    fit = sm.OLS(y_test, X_test).fit()
    residual_diagnose(fit.resid)
