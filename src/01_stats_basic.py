# src/indicator_calc/stats_basic.py
"""
FRM一级 基础统计与检验模块
适用场景：拿到收益率、因子序列之后，先做分布、相关性、回归、协方差诊断
"""
import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm


def describe_stats(df: pd.DataFrame) -> pd.DataFrame:
    """
    描述性统计：均值、标准差、分位数、极值、偏度、峰度
    调用时机：新拿到收益表/因子表，第一步摸底分布
    """
    return df.describe().T.join(df.agg(["skew", "kurt"]))


def normality_test(series: pd.Series):
    """
    正态性检验：Jarque-Bera、KS检验
    调用时机：准备用正态假设计算VaR、模型假设正态分布前核验
    """
    series = series.dropna()
    mu, std = series.mean(), series.std(ddof=1)
    jb_stat, jb_p = stats.jarque_bera(series)
    ks_stat, ks_p = stats.kstest(series, "norm", args=(mu, std))
    return {"jb_stat": jb_stat, "jb_p": jb_p, "ks_stat": ks_stat, "ks_p": ks_p}

def ttest_one_sample(series: pd.Series, mu: float = 0):
    """
    单样本t检验：检验序列均值是否等于mu
    调用时机：检验超额收益是否显著不为0
    """
    t_stat, p_val = stats.ttest_1samp(series, mu)
    return {"t_stat": t_stat, "p_value": p_val}


def ttest_two_sample(s1: pd.Series, s2: pd.Series):
    """
    独立双样本t检验：两组均值是否存在显著差异
    调用时机：对比两个策略、两个资产收益均值是否有区别（或者对比投资组合和指数）
    """
    t_stat, p_val = stats.ttest_ind(s1, s2)
    return {"t_stat": t_stat, "p_value": p_val}


def calc_correlation(s1: pd.Series, s2: pd.Series):
    """
    Pearson线性相关、Spearman秩相关
    调用时机：评估资产分散性、因子之间相关性
    """
    pearson_r, p_pear = stats.pearsonr(s1, s2)
    spearman_r, p_spear = stats.spearmanr(s1, s2)
    return {"pearson": pearson_r, "p_pearson": p_pear, "spearman": spearman_r, "p_spearman": p_spear}


def calc_cov_matrix(df: pd.DataFrame, ddof: int = 1) -> pd.DataFrame:
    """
    协方差矩阵
    :param ddof: 1=样本协方差（投资组合常用），0=总体协方差
    调用时机：马科维茨组合优化、组合波动率计算、风险敞口计算
    """
    return df.cov(ddof=ddof)


def ols_regression(y: pd.Series, x: pd.Series):
    """
    一元OLS回归，自动增加常数项截距
    调用时机：CAPM回归、因子收益回归、对冲回归？？？
    """
    X = sm.add_constant(x)
    model = sm.OLS(y, X).fit()
    return model


if __name__ == "__main__":
    # 示例测试，单独运行这个文件时使用
    np.random.seed(42)
    test_data = pd.DataFrame({
        "asset1": np.random.normal(0, 0.01, 1000),
        "asset2": np.random.normal(0, 0.012, 1000)
    })
    print("=====描述统计=====")
    print(describe_stats(test_data))
    print("=====协方差矩阵=====")
    print(calc_cov_matrix(test_data))
